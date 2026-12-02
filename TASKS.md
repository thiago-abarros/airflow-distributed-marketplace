# Roteiro da Atividade 02

Use dois terminais na pasta do clone ou dentro do mesmo Dev Container. Para o ensaio com cinco workers, reserve memória para cinco processos Celery e suas tasks além dos serviços do Airflow. Se Docker indicar falta de memória ou saída 137, libere recursos antes de coletar as evidências.

| Etapa | Procedimento | O que conferir e registrar |
|---|---|---|
| 1. Ambiente | Abra o Dev Container. Execute `uv run --locked python --version`, `make check` e `make test`. | Python 3.12, lockfile válido, lint e testes aprovados. |
| 2. Serviços separados | Execute `make infra`, `make status`, depois `make core` e `make status` novamente. | Capture as duas saídas. PostgreSQL e Redis devem estar saudáveis. A segunda inclui API, scheduler, processador e Flower. |
| 3. Três workers fixos | Execute `make up`, depois `make airflow`. Entre nas duas interfaces. | No Flower, três workers **Online**. No Airflow, DAG ativa e próxima execução às 06h de Brasília (09h UTC). |
| 4. Captura paralela | Execute `make trigger`. Na UI, abra a run, depois **Graph**. Abra o XCom de uma captura. Execute `make resultados` e `make smoke-captura`. | Três capturas independentes convergem para `resumir`. Observe horários de início/fim, três recursos no banco e apenas contagens/referências curtas nos retornos. |
| 5. Remoção | Quando a run terminar, execute `make destroy-workers` e `make status`. | Nenhum contêiner worker listado. Os serviços da etapa 2 permanecem ativos. O Flower pode exibir workers antigos como offline. |
| 6. Cinco, depois dois | Execute `make scale WORKERS=5`, aguarde cinco workers online no Flower e capture a tela. Execute `make scale WORKERS=2` e repita a captura. | Cinco e depois dois ativos. Compare `make status` antes e depois para verificar que os serviços centrais continuaram em execução. |
| 7. Escala automática | Execute `make scale WORKERS=1`. No terminal A, execute `make auto`. No B, rode `make pico`. | Registre as cinco IDs. No A, capture linhas com demanda, aumento do alvo e número observado de workers. Confira os workers ativos no Flower. |
| 8. Fim do pico | Execute o comando `make verificar-pico LOTE=...` impresso pelo disparo. Repita até concluir. Aguarde o monitor registrar a redução e mais uma amostra em repouso. | Cinco runs em `success`, quatro tasks concluídas em cada run. Registre o Graph verde, os resultados em SQL e as linhas mostrando a volta a um worker. |
| 9. Relatório | Use o modelo em `docs/RELATORIO.md`, insira as imagens, revise a versão em PDF. Encerre o monitor com Ctrl+C e a pilha com `make down`. | PDF abre com as telas da UI e saída dos terminais legíveis e correspondentes à mesma sequência de testes. |

## Por que o número de workers muda

A cada cinco segundos, o monitor conta as tasks da DAG em `scheduled`, `queued` ou `running` no banco de metadados e lê quantos contêineres worker estão rodando. Cada worker tem concorrência 1 e prefetch 1. Quando a demanda supera a capacidade atual, o monitor solicita uma réplica por task até o teto de cinco. Ele mantém a capacidade enquanto existir trabalho. Após 30 segundos seguidos com demanda zero, reduz para um worker. Execute uma única instância de `make auto` e encerre-a antes de voltar ao modo manual.

Ao reduzir, o Compose envia SIGTERM ao processo Celery, que deixa de aceitar trabalho e aguarda a task em execução. O prazo de encerramento é de dez minutos, acima do timeout de quatro minutos de cada captura. A janela de ociosidade evita reduções entre duas amostras curtas. Se a consulta ao banco ou ao Docker falhar, o monitor encerra com erro e preserva o último tamanho solicitado. [Encerramento de workers Celery](https://docs.celeryq.dev/en/stable/userguide/workers.html#worker-shutdown)

Contar apenas mensagens no Redis deixaria de fora as tasks reservadas e em andamento. O autoscaler interno do Celery ajustaria processos dentro de um worker. Kubernetes com KEDA também poderia ajustar réplicas, com o custo de manter um cluster para este laboratório. O controlador do projeto usa Compose para ajustar diretamente a unidade medida no enunciado. [CeleryExecutor no Airflow](https://airflow.apache.org/docs/apache-airflow-providers-celery/stable/celery_executor.html)
