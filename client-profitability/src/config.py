from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, DASH = ROOT/"data/raw", ROOT/"data/clean", ROOT/"data/dashboard"
REPORTS, FIGS = ROOT/"reports", ROOT/"reports/figures"
for p in (RAW, CLEAN, DASH, FIGS): p.mkdir(parents=True, exist_ok=True)
SEED = 42
N_CLIENTS = 1200
MONTHS = 24
START, AS_OF = "2024-12-01", "2026-11-30"
