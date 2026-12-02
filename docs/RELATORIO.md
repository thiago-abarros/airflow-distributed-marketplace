# Relatório de execução — Airflow distribuído

Modelo para preencher após executar o [roteiro](../TASKS.md). Registre data, commit (`git rev-parse --short HEAD`), versão do Docker Compose e recursos disponíveis. Use a mesma identificação de lote nas seções do pico.

| Etapa | Evidência a inserir | Resultado observado |
|---|---|---|
| Infraestrutura e serviços Airflow | Saídas de `make status` após cada etapa de subida. | |
| Três workers e primeira captura | Flower com três online, Graph do Airflow, contagens no PostgreSQL. | |
| Remoção dos workers | Terminal com os serviços restantes. | |
| Escala manual | Flower e terminal com cinco e depois dois workers. | |
| Crescimento automático | IDs do pico, logs com demanda e mudança de capacidade, Flower durante o pico. | |
| Redução e conclusão | Retorno a um worker, cinco runs com quatro tasks em sucesso, Graph e contagens. | |

Insira as capturas abaixo de cada resultado com uma legenda que identifique serviço, horário e execução. Use as saídas de `make status` e `make verificar-pico` nas imagens do terminal. A senha mostrada por `make airflow` é de uso local e deve ficar fora das imagens.

Descreva a métrica observada, os limites de escala e como o encerramento preserva trabalho em andamento. Registre a quantidade máxima que você observou e o tempo até a volta ao mínimo. Compare a abordagem com ao menos uma alternativa do roteiro.

Para exportar, abra a versão preenchida e renderizada em um navegador e use **Imprimir → Salvar como PDF**. Confira se todas as figuras aparecem e se os nomes dos workers, estados das tasks e horários permanecem legíveis.
