CREATE USER marketplace WITH PASSWORD 'marketplace_dev';
CREATE DATABASE marketplace OWNER marketplace;
\connect marketplace
SET ROLE marketplace;
CREATE TABLE captura (
    run_id text NOT NULL,
    recurso text NOT NULL CHECK (recurso IN ('users', 'products', 'carts')),
    id bigint NOT NULL,
    dados jsonb NOT NULL,
    PRIMARY KEY (run_id, recurso, id)
);
