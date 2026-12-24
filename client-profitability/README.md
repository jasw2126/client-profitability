# Corporate Client Profitability & Intelligent Segmentation System

Which corporate banking clients make money, which lose it, and what should relationship teams do next?
An end-to-end analytics project on **synthetic data** (1,200 clients, about 220K transactions, 24 months).

## Architecture
```mermaid
flowchart LR
  A[Python data generator] --> B[Cleaning and EDA] --> C[(PostgreSQL)]
  B --> D[Profitability, RFM, K-Means] --> E[Excel report]
  D --> F[Streamlit dashboard]
```

## Key results
- Top 20% of clients generate about 86% of profit; 33% of clients are unprofitable.
- Five segments, stable under resampling (ARI 0.98) with moderate separation (silhouette 0.40).
- Details: [insights](docs/insights.md), [validation](docs/validation.md).

![Dashboard](reports/figures/dashboard_overview.png)

![Segments](reports/figures/segments_pca.png)

## Run it
Needs Python 3.10+ and PostgreSQL 14+.
```bash
pip install -r requirements.txt
DB=client_profitability ./run_all.sh
streamlit run app/dashboard.py
```
The dashboard reads the CSVs in `data/dashboard/`, so it runs without PostgreSQL.
On Windows use Git Bash with `psql` on PATH, and set `PGUSER` and `PGPASSWORD`.

## Definitions
| Term | Rule |
|---|---|
| Profit | 12-month revenue minus 12-month service cost |
| Unprofitable | Profit below 0 |
| High Value | Profit percentile 80 or higher |
| Low Value | Profit from 0 up to $2,500 |
| Mid Value | All others |
| RFM | Recency: days since last completed transaction. Frequency: completed transactions (12M). Monetary: revenue (12M). Each scored 1 to 5 |

## Data model
`clients` 1-N `accounts` 1-N `transactions`; `clients` 1-N `revenue` and `service_costs` (monthly).
Raw data contains deliberate duplicates, sign errors, missing values and casing issues; fixes are logged in `reports/data_quality_log.csv`.
Transaction fees are reconciled between the transaction and revenue tables.

## Structure
`src/` pipeline, `sql/` schema, load, views and analysis, `app/` Streamlit dashboard, `reports/` outputs, `docs/` write-ups.

## Limitations
Synthetic data; no credit losses, capital or tax; not a churn prediction model. Not affiliated with or endorsed by Citi.
