-- Aceita o prefixo exato impresso por make pico, sem o sufixo _1 a _5.
WITH esperadas AS (
    SELECT :'lote' || '_' || indice AS run_id
    FROM generate_series(1, 5) AS indice
)
SELECT e.run_id, d.state, count(t.task_id) AS tasks,
       count(*) FILTER (WHERE t.state = 'success') AS concluidas
FROM esperadas e
LEFT JOIN dag_run d ON d.run_id = e.run_id AND d.dag_id = 'captura_marketplace'
LEFT JOIN task_instance t ON t.run_id = d.run_id AND t.dag_id = d.dag_id
GROUP BY e.run_id, d.state
ORDER BY e.run_id;
