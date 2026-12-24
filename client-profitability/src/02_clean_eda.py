"""Clean raw data, log every fix, validate integrity and run EDA."""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import *

C,A,T,R,S = (pd.read_csv(RAW/f"{n}.csv") for n in "clients accounts transactions revenue service_costs".split())
log = []
def note(issue, n, action): log.append((issue, int(n), action))

note("Duplicate transaction IDs", T.transaction_id.duplicated().sum(), "Removed")
T = T.drop_duplicates("transaction_id")
neg = T.amount_usd < 0
note("Negative amounts (sign error)", neg.sum(), "Converted to absolute value")
T.loc[neg,"amount_usd"] = T.loc[neg,"amount_usd"].abs()
note("Missing channel", T.channel.isna().sum(), "Filled 'Unknown'")
T["channel"] = T.channel.fillna("Unknown")
note("Missing industry", C.industry.isna().sum(), "Filled 'Unknown'")
fixed = C.industry.fillna("Unknown").str.strip().str.title()
note("Inconsistent industry casing", (C.industry.notna() & (C.industry != fixed)).sum(), "Title-cased")
C["industry"] = fixed
note("Missing credit rating", C.credit_rating.isna().sum(), "Filled 'NR' (not rated)")
C["credit_rating"] = C.credit_rating.fillna("NR")

# Integrity checks
assert C.client_id.is_unique and A.account_id.is_unique and T.transaction_id.is_unique
assert A.client_id.isin(C.client_id).all() and T.account_id.isin(A.account_id).all()
assert (T.amount_usd > 0).all() and (R.revenue_usd >= 0).all() and (S.cost_usd >= 0).all()
fees_t = T.fee_usd.sum(); fees_r = R.loc[R.revenue_type=="Transaction Fees","revenue_usd"].sum()
assert abs(fees_t-fees_r) < 1.0, "Fee revenue does not reconcile with transactions"

for n, df in dict(clients=C, accounts=A, transactions=T, revenue=R, service_costs=S).items():
    df.to_csv(CLEAN/f"{n}.csv", index=False)
pd.DataFrame(log, columns=["issue","rows_affected","action"]).to_csv(REPORTS/"data_quality_log.csv", index=False)
T.describe().round(2).to_csv(REPORTS/"eda_transaction_stats.csv")

def save(name, title):
    plt.title(title); plt.tight_layout(); plt.savefig(FIGS/name, dpi=110); plt.close()
for df, col in ((R,"revenue_month"),(S,"cost_month")): df[col] = pd.to_datetime(df[col])
m = pd.DataFrame({"Revenue":R.groupby("revenue_month").revenue_usd.sum(), "Service cost":S.groupby("cost_month").cost_usd.sum()})/1e6
m.plot(figsize=(9,4)); plt.ylabel("USD million"); save("monthly_revenue_cost.png","Monthly revenue vs service cost")
plt.figure(figsize=(8,4)); plt.hist(np.log10(T.amount_usd), bins=60); plt.xlabel("log10(amount USD)"); save("txn_amounts.png","Transaction amount distribution")
(R.groupby("revenue_type").revenue_usd.sum()/1e6).sort_values().plot.barh(figsize=(8,3.5)); plt.xlabel("USD million"); save("revenue_mix.png","Revenue mix")
(T.groupby("txn_type").size()/1e3).sort_values().plot.barh(figsize=(8,3.5)); plt.xlabel("Thousand transactions"); save("txn_types.png","Transaction volume by type")
print(pd.DataFrame(log, columns=["issue","rows","action"]).to_string(index=False))
