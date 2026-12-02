from datetime import timedelta

import pendulum
from airflow.sdk import Param, dag, get_current_context, task
from marketplace.captura import RECURSOS


@dag(
    dag_id="captura_marketplace",
    schedule="0 6 * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="America/Sao_Paulo"),
    catchup=False,
    max_active_runs=8,
    max_active_tasks=24,
    params={"espera": Param(0, type="integer", minimum=0, maximum=120)},
)
def pipeline():
    @task(
        retries=2,
        retry_delay=timedelta(seconds=10),
        retry_exponential_backoff=True,
        execution_timeout=timedelta(minutes=4),
    )
    def capturar(recurso: str) -> dict:
        import time
        from contextlib import closing

        import requests
        from airflow.providers.postgres.hooks.postgres import PostgresHook
        from marketplace.captura import normalizar, salvar

        ctx = get_current_context()
        resposta = requests.get(f"https://fakestoreapi.com/{recurso}", timeout=(5, 25))
        resposta.raise_for_status()
        registros = normalizar(recurso, resposta.json())
        time.sleep(ctx["params"]["espera"])
        with closing(
            PostgresHook(postgres_conn_id="marketplace_postgres").get_conn()
        ) as conn:
            with conn.transaction():
                salvar(conn, ctx["run_id"], recurso, registros)
        return {"recurso": recurso, "quantidade": len(registros)}

    @task
    def resumir(lotes: list[dict]) -> dict:
        return {lote["recurso"]: lote["quantidade"] for lote in lotes}

    resumir(
        [
            capturar.override(task_id=f"capturar_{recurso}")(recurso)
            for recurso in RECURSOS
        ]
    )


pipeline()
