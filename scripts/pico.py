"""Submete cinco execuções concorrentes pela API pública do Airflow."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

API = "http://localhost:8080"


def main():
    senha = json.loads(
        Path(
            os.environ["AIRFLOW__CORE__SIMPLE_AUTH_MANAGER_PASSWORDS_FILE"]
        ).read_text()
    )["admin"]
    resposta = requests.post(
        f"{API}/auth/token", json={"username": "admin", "password": senha}, timeout=15
    )
    resposta.raise_for_status()
    headers = {"Authorization": f"Bearer {resposta.json()['access_token']}"}
    lote = datetime.now(timezone.utc).strftime("pico_%Y%m%dT%H%M%S%fZ")

    def disparar(indice):
        run_id = f"{lote}_{indice}"
        resposta = requests.post(
            f"{API}/api/v2/dags/captura_marketplace/dagRuns",
            json={"dag_run_id": run_id, "logical_date": None, "conf": {"espera": 20}},
            headers=headers,
            timeout=30,
        )
        resposta.raise_for_status()
        return run_id

    with ThreadPoolExecutor(max_workers=5) as pool:
        for run_id in pool.map(disparar, range(1, 6)):
            print(run_id)
    print(f"make verificar-pico LOTE={lote}")


if __name__ == "__main__":
    main()
