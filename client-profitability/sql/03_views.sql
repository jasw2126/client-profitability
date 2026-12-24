SET search_path = cib;
-- Aggregate each fact separately BEFORE joining, to avoid row fan-out (double counting)
CREATE VIEW v_client_profitability AS
WITH rev AS (SELECT client_id, SUM(revenue_usd) revenue FROM revenue
             WHERE revenue_month >= DATE '2025-12-01' GROUP BY 1),
cost AS (SELECT client_id, SUM(cost_usd) cost FROM service_costs
         WHERE cost_month >= DATE '2025-12-01' GROUP BY 1),
txn AS (SELECT a.client_id, COUNT(*) txn_count, SUM(t.amount_usd) txn_volume
        FROM transactions t JOIN accounts a USING (account_id)
        WHERE t.status='Completed' AND t.txn_date >= DATE '2025-12-01' GROUP BY 1)
SELECT c.client_id, c.industry, c.region, c.company_size,
       r.revenue, k.cost, r.revenue - k.cost AS profit,
       ROUND((r.revenue - k.cost) / NULLIF(r.revenue,0), 4) AS margin,
       COALESCE(t.txn_count,0) AS txn_count, COALESCE(t.txn_volume,0) AS txn_volume
FROM clients c JOIN rev r USING (client_id) JOIN cost k USING (client_id)
LEFT JOIN txn t USING (client_id);

CREATE VIEW v_client_value AS
WITH ranked AS (SELECT *, PERCENT_RANK() OVER (ORDER BY profit) AS profit_pct FROM v_client_profitability)
SELECT *, CASE WHEN profit < 0 THEN 'Unprofitable'
               WHEN profit_pct >= 0.80 THEN 'High Value'
               WHEN profit < 2500 THEN 'Low Value'
               ELSE 'Mid Value' END AS value_tier
FROM ranked;
