# Airflow distribuído para o marketplace

A DAG `captura_marketplace` captura usuários, produtos e carrinhos da FakeStore em paralelo. Cada captura roda em um worker Celery e grava seu lote no PostgreSQL. A quarta task reúne as três contagens. O laboratório permite observar o que acontece com a fila quando cinco execuções chegam juntas.

## Primeiro acesso

Requer Docker com Compose v2. No terminal da máquina, os comandos usam GNU Make e Python 3. No VS Code, a extensão **Dev Containers** prepara ambos dentro do contêiner.

```sh
git clone https://github.com/thiago-abarros/airflow-distributed-marketplace.git
cd airflow-distributed-marketplace
```

No VS Code, abra a pasta e execute **Dev Containers: Reopen in Container**. O editor prepara a imagem, o PostgreSQL e o ambiente de desenvolvimento. No terminal integrado ou no terminal da máquina, execute os passos abaixo.

```sh
make up
make airflow
make trigger
make resultados
```

`make up` inicia três workers. `make airflow` mostra o usuário, a senha gerada e os links locais. A primeira leitura da DAG pelo processador pode levar alguns segundos. Aguarde a DAG aparecer antes do primeiro disparo e a run ficar verde antes de consultar o banco. As portas padrão são [Airflow](http://localhost:8082) e [Flower](http://localhost:5556). Para alterá-las, defina `AIRFLOW_PORT` e `FLOWER_PORT` em um arquivo local `.env`.

## Ambiente e operação

| Comando | Resultado |
|---|---|
| `make check` e `make test` | Conferem o lockfile, executam Ruff e testam o grafo, a política de escala e o contrato. |
| `make smoke-captura` | Busca os três recursos reais, grava cada lote duas vezes, confere as contagens e desfaz a transação de teste. |
| `make infra` e `make core` | Sobem Redis/PostgreSQL e depois API, scheduler, processador de DAGs e Flower. |
| `make status` e `make logs` | Mostram serviços e acompanham as mensagens de scheduler e workers. Os timestamps do Airflow usam UTC. |
| `make destroy-workers` | Encerra e remove os contêineres dos workers do projeto. |
| `make scale WORKERS=5` | Define o número de réplicas do serviço worker. Aceita 1 a 5. |
| `make auto` | Monitora demanda no terminal atual e ajusta as réplicas automaticamente. |
| `make pico` | Cria cinco runs concorrentes com 20 segundos de espera por captura e imprime o comando para conferir o lote. |
| `make verificar-pico LOTE=...` | Mostra o estado e a quantidade de tasks bem-sucedidas em cada uma das cinco runs. |
| `make down` | Encerra o ambiente preservando os volumes. No Dev Container, mantém o terminal disponível. |

O Python 3.12, as imagens de execução e desenvolvimento e as ferramentas usam o mesmo `uv.lock`. A imagem de desenvolvimento inclui Make, Ruff, pytest e psql. O VS Code usa o interpretador de `/opt/venv` e inclui SQLTools com o driver PostgreSQL. Para explorar os dados dentro do Dev Container, use `psql "$AIRFLOW_CONN_MARKETPLACE_POSTGRES"`.

## Pipeline e armazenamento

| Serviço | Responsabilidade |
|---|---|
| API, scheduler e dag-processor | Atender a UI, agendar e carregar a DAG. |
| Redis | Distribuir os comandos Celery aos workers. |
| Worker Celery | Executar uma task por vez. Três contêineres oferecem três slots. |
| PostgreSQL | Guardar estados da orquestração e resultados do Celery em `airflow`, e os dados da API em `marketplace`. |
| Flower | Mostrar workers ativos, tarefas e eventos do Celery. |

Cada linha de `marketplace.public.captura` representa um ID da fonte, em um recurso e uma execução. Produtos e carrinhos preservam o objeto JSON. Em usuários, guardamos ID, nome de usuário e nome para identificar o cliente e relacionar seus carrinhos. Cada captura substitui seu lote em uma transação. O retorno via XCom contém somente o nome do recurso e sua contagem. A DAG tem data inicial fixa, `catchup=False` e agenda diária às 06h em `America/Sao_Paulo`, horário escolhido para o laboratório.

## Como fazer e documentar a atividade

Siga o [roteiro por requisito](TASKS.md) para reproduzir a escala fixa, manual e automática. Preencha o [modelo de relatório](docs/RELATORIO.md) com os resultados e as capturas de tela da sua execução.
