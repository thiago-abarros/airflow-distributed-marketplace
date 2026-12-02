"""Contrato dos três recursos e persistência de um lote por execução."""

from collections.abc import Sequence

from psycopg.types.json import Jsonb

RECURSOS = ("users", "products", "carts")


def normalizar(recurso: str, dados: object) -> list[dict]:
    if recurso not in RECURSOS or not isinstance(dados, list):
        raise ValueError("Recurso ou resposta de catálogo inválido")
    registros = []
    ids = set()
    for item in dados:
        if (
            not isinstance(item, dict)
            or type(item.get("id")) is not int
            or item["id"] in ids
        ):
            raise ValueError(f"ID inválido ou repetido em {recurso}")
        ids.add(item["id"])
        if recurso == "users":
            # Campos usados para identificar o cliente e relacionar suas vendas.
            item = {
                campo: item[campo]
                for campo in ("id", "username", "name")
                if campo in item
            }
        registros.append(item)
    return registros


def salvar(conn, run_id: str, recurso: str, registros: Sequence[dict]) -> None:
    with conn.cursor() as cursor:
        cursor.execute(
            "DELETE FROM captura WHERE run_id = %s AND recurso = %s", (run_id, recurso)
        )
        cursor.executemany(
            "INSERT INTO captura (run_id, recurso, id, dados) VALUES (%s, %s, %s, %s)",
            [(run_id, recurso, item["id"], Jsonb(item)) for item in registros],
        )
