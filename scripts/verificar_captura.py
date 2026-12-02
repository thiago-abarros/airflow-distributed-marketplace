"""Confere os contratos reais e reprocessa um lote em uma transação descartável."""

import os
from uuid import uuid4

import psycopg
import requests
from marketplace.captura import RECURSOS, normalizar, salvar


def main():
    run_id = f"smoke_{uuid4()}"
    with psycopg.connect(os.environ["AIRFLOW_CONN_MARKETPLACE_POSTGRES"]) as conn:
        with conn.transaction(force_rollback=True):
            for recurso in RECURSOS:
                resposta = requests.get(
                    f"https://fakestoreapi.com/{recurso}", timeout=(5, 25)
                )
                resposta.raise_for_status()
                registros = normalizar(recurso, resposta.json())
                for _ in range(2):
                    salvar(conn, run_id, recurso, registros)
                total = conn.execute(
                    "SELECT count(*) FROM captura WHERE run_id = %s AND recurso = %s",
                    (run_id, recurso),
                ).fetchone()[0]
                if total != len(registros) or total == 0:
                    raise ValueError(f"Contagem inesperada em {recurso}: {total}")
                print(f"{recurso}: {total} registros após dois carregamentos")


if __name__ == "__main__":
    main()
