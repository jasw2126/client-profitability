#!/usr/bin/env bash
# Usage: DB=client_profitability ./run_all.sh   (PostgreSQL must be running)
set -euo pipefail
cd "$(dirname "$0")"
DB=${DB:-client_profitability}
python src/01_generate_data.py
python src/02_clean_eda.py
createdb "$DB" 2>/dev/null || true
for f in sql/0*.sql; do psql -v ON_ERROR_STOP=1 -d "$DB" -q -f "$f" > "reports/$(basename "$f" .sql).txt"; done
mv reports/04_analysis.txt reports/sql_results.txt
rm reports/0[123]_*.txt
python src/03_segmentation.py
python src/04_excel_report.py
