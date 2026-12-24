-- Run from the repository root with psql
SET search_path = cib;
\copy clients FROM 'data/clean/clients.csv' WITH (FORMAT csv, HEADER true)
\copy accounts FROM 'data/clean/accounts.csv' WITH (FORMAT csv, HEADER true)
\copy transactions FROM 'data/clean/transactions.csv' WITH (FORMAT csv, HEADER true)
\copy revenue FROM 'data/clean/revenue.csv' WITH (FORMAT csv, HEADER true)
\copy service_costs FROM 'data/clean/service_costs.csv' WITH (FORMAT csv, HEADER true)
ANALYZE;
