import pytest
from capacidade import decidir
from captura_marketplace import pipeline
from marketplace.captura import normalizar


def test_topologia_paralela():
    dag = pipeline()
    recursos = {"capturar_users", "capturar_products", "capturar_carts"}
    assert dag.get_task("resumir").upstream_task_ids == recursos
    assert all(not dag.get_task(task_id).upstream_task_ids for task_id in recursos)
    assert dag.timezone.name == "America/Sao_Paulo"
    assert not dag.catchup
    assert dag.max_active_runs >= 5


@pytest.mark.parametrize(
    "atuais,demanda,tempo,alvo",
    [
        (1, 15, 0, 5),
        (1, 3, 0, 3),
        (5, 1, 0, 5),
        (5, 0, 29, 5),
        (5, 0, 30, 1),
        (0, 0, 0, 1),
    ],
)
def test_escala(atuais, demanda, tempo, alvo):
    assert decidir(atuais, demanda, tempo) == alvo


def test_contrato():
    usuario = {"id": 1, "username": "ana", "name": {"firstname": "Ana"}}
    assert normalizar("users", [{**usuario, "password": "amostra"}]) == [usuario]
    assert normalizar("products", [{"id": 1, "price": 9}]) == [{"id": 1, "price": 9}]
    with pytest.raises(ValueError):
        normalizar("carts", [{"id": 1}, {"id": 1}])
