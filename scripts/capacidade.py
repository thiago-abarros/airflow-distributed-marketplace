"""Controla réplicas do serviço worker do projeto Compose atual."""

import argparse
import json
import subprocess
import time
from datetime import datetime, timezone

INTERVALO = 5
OCIOSIDADE = 30
MINIMO = 1
MAXIMO = 5
DEMANDA = """
    SELECT count(*) FROM task_instance
    WHERE dag_id = 'captura_marketplace'
      AND state IN ('scheduled', 'queued', 'running')
"""


def compose(*args):
    return subprocess.check_output(
        ["sh", "scripts/compose.sh", *args], text=True
    ).strip()


def ajustar(total):
    compose("up", "-d", "--no-deps", "--scale", f"worker={total}", "worker")


def decidir(atuais, demanda, segundos_ociosos):
    if demanda > atuais:
        return min(MAXIMO, demanda)
    if demanda == 0 and segundos_ociosos >= OCIOSIDADE:
        return MINIMO
    return max(MINIMO, min(MAXIMO, atuais))


def monitorar():
    ultima_demanda = time.monotonic()
    while True:
        demanda = int(
            compose(
                "exec",
                "-T",
                "postgres",
                "psql",
                "-U",
                "airflow",
                "-d",
                "airflow",
                "-At",
                "-v",
                "ON_ERROR_STOP=1",
                "-c",
                DEMANDA,
            )
        )
        atuais = len(compose("ps", "--status", "running", "-q", "worker").splitlines())
        agora = time.monotonic()
        if demanda:
            ultima_demanda = agora
        alvo = decidir(atuais, demanda, agora - ultima_demanda)
        print(
            json.dumps(
                {
                    "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "demanda": demanda,
                    "workers": atuais,
                    "alvo": alvo,
                }
            ),
            flush=True,
        )
        if alvo != atuais:
            ajustar(alvo)
        time.sleep(INTERVALO)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("workers", nargs="?", type=int, choices=range(1, 6))
    args = parser.parse_args()
    try:
        if args.workers is None:
            monitorar()
        else:
            ajustar(args.workers)
    except KeyboardInterrupt:
        pass
