C := sh scripts/compose.sh
BASE := api scheduler dag-processor flower
DAG := captura_marketplace
WORKERS ?= 3
.DEFAULT_GOAL := help

.PHONY: help build infra core up destroy-workers scale auto pico trigger airflow status logs resultados check test down

help:
	@printf '%s\n' 'make up                  Inicia a pilha com três workers' \
	 'make infra / make core   Sobe primeiro os bancos e depois os serviços Airflow e Flower' \
	 'make scale WORKERS=5     Ajusta somente os workers (1 a 5)' \
	 'make destroy-workers     Para e remove apenas os containers worker' \
	 'make auto                Acompanha a demanda e ajusta os workers, Ctrl+C encerra o monitor' \
	 'make pico / make trigger Dispara cinco runs concorrentes ou uma execução simples' \
	 'make airflow             Mostra os endereços e as credenciais locais' \
	 'make smoke-captura        Valida API real e transação no PostgreSQL' \
	 'make status / make logs  Exibe serviços ou acompanha seus logs' \
	 'make resultados          Conta as linhas por execução e recurso' \
	 'make check / make test   Confere lockfile, Ruff e testes' \
	 'make down                Encerra a pilha preservando os volumes'

build:
	$(C) build init

infra:
	$(C) up -d --wait postgres redis

core: build infra
	$(C) up -d --wait $(BASE)

up: core
	$(C) up -d --no-deps --scale worker=3 worker

destroy-workers:
	$(C) stop worker
	$(C) rm -f worker

scale:
	python3 scripts/capacidade.py $(WORKERS)

auto:
	python3 -u scripts/capacidade.py

pico:
	$(C) exec -T api python - < scripts/pico.py

trigger:
	$(C) exec -T scheduler airflow dags trigger $(DAG)

status:
	$(C) ps -a

airflow:
	@address=$$($(C) port api 8080) && $(C) exec -T api python - "$$address" $(DAG) < scripts/acesso_airflow.py
	@address=$$($(C) port flower 5555) && printf 'Flower   http://localhost:%s\n' "$${address##*:}"

logs:
	$(C) logs -f --tail 30 scheduler worker

resultados:
	$(C) exec -T postgres psql -U marketplace -d marketplace -c 'SELECT run_id, recurso, count(*) AS registros FROM captura GROUP BY run_id, recurso ORDER BY run_id DESC, recurso'

ifeq ($(MARKET_DEV_CONTAINER),1)
check:
	uv lock --check
	uv run --locked ruff check .
test:
	uv run --locked pytest -q
down:
	$(C) stop worker $(BASE) postgres redis
else
check test:
	$(C) --profile dev build dev
	$(C) --profile dev run --no-deps --rm -T dev make $@
down:
	$(C) --profile dev down
endif

.PHONY: smoke-captura
smoke-captura: infra build
	$(C) run --no-deps --rm -T -e PYTHONPATH=/workspace/dags init python - < scripts/verificar_captura.py

.PHONY: verificar-pico
verificar-pico:
	@test -n "$(LOTE)" || { echo 'Use make verificar-pico LOTE=pico_... (prefixo informado por make pico)'; exit 1; }
	$(C) exec -T postgres psql -X -U airflow -d airflow -v ON_ERROR_STOP=1 -v lote="$(LOTE)" < scripts/verificar_pico.sql
