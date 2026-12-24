SET search_path = cib;
\echo '--- Q1 Portfolio by value tier (last 12 months)'
SELECT value_tier, COUNT(*) clients, ROUND(SUM(revenue)/1e6,2) revenue_musd,
       ROUND(SUM(cost)/1e6,2) cost_musd, ROUND(SUM(profit)/1e6,2) profit_musd
FROM v_client_value GROUP BY 1 ORDER BY profit_musd DESC;

\echo '--- Q2 Profit concentration by decile'
WITH d AS (SELECT profit, NTILE(10) OVER (ORDER BY profit DESC) decile FROM v_client_profitability)
SELECT decile, ROUND(SUM(profit)/1e6,2) profit_musd,
       ROUND(100*SUM(SUM(profit)) OVER (ORDER BY decile)/SUM(SUM(profit)) OVER (),1) cumulative_pct
FROM d GROUP BY decile ORDER BY decile;

\echo '--- Q3 Industry ranking by margin'
SELECT industry, COUNT(*) clients, ROUND(SUM(profit)/1e6,2) profit_musd,
       ROUND(100*SUM(profit)/SUM(revenue),1) margin_pct,
       RANK() OVER (ORDER BY SUM(profit)/SUM(revenue) DESC) margin_rank
FROM v_client_profitability GROUP BY industry ORDER BY margin_rank;

\echo '--- Q4 Monthly revenue, MoM growth and 3-month average'
WITH m AS (SELECT revenue_month, SUM(revenue_usd) rev FROM revenue GROUP BY 1)
SELECT revenue_month, ROUND(rev/1e6,2) revenue_musd,
       ROUND(100*(rev/LAG(rev) OVER w - 1),2) mom_pct,
       ROUND(AVG(rev) OVER (w ROWS 2 PRECEDING)/1e6,2) rolling_3m_musd
FROM m WINDOW w AS (ORDER BY revenue_month) ORDER BY revenue_month DESC LIMIT 12;

\echo '--- Q5 Retention watchlist: revenue down 30%+ (latest 6 months vs previous 6)'
WITH x AS (SELECT client_id,
  SUM(revenue_usd) FILTER (WHERE revenue_month >= DATE '2026-06-01') recent,
  SUM(revenue_usd) FILTER (WHERE revenue_month >= DATE '2025-12-01' AND revenue_month < DATE '2026-06-01') prior
  FROM revenue GROUP BY 1)
SELECT x.client_id, c.relationship_manager, ROUND(prior) prior_6m, ROUND(recent) recent_6m,
       ROUND(100*(recent/NULLIF(prior,0)-1),1) change_pct
FROM x JOIN clients c USING (client_id)
WHERE recent < 0.7*prior ORDER BY prior-recent DESC LIMIT 15;

\echo '--- Q6 Cost-to-serve drivers for unprofitable clients'
SELECT s.cost_type, ROUND(SUM(s.cost_usd)/1e6,2) cost_musd,
       ROUND(100*SUM(s.cost_usd)/SUM(SUM(s.cost_usd)) OVER (),1) share_pct
FROM service_costs s JOIN v_client_value v USING (client_id)
WHERE v.value_tier='Unprofitable' AND s.cost_month >= DATE '2025-12-01'
GROUP BY 1 ORDER BY 2 DESC;

\echo '--- Q7 Failed or reversed payments by channel'
SELECT channel, COUNT(*) txns, ROUND(100.0*AVG((status<>'Completed')::int),2) exception_pct
FROM transactions GROUP BY 1 ORDER BY exception_pct DESC;

\echo '--- Q8 Top 3 clients by profit in each region'
SELECT region, client_id, ROUND(profit) profit, rn
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY region ORDER BY profit DESC) rn
      FROM v_client_profitability) z WHERE rn<=3 ORDER BY region, rn;
