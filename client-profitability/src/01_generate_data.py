"""Generate synthetic corporate banking data (no real client information)."""
import numpy as np, pandas as pd
from config import *

rng = np.random.default_rng(SEED)
months = pd.date_range(START, periods=MONTHS, freq="MS")

# Hidden behaviour archetypes: used only to create realistic patterns and sanity-check clustering.
# share, txns/month, median amount, median balance, fee bps, RM cost, support cost, activity drift
ARCH = {
 "strategic":     (.12, 30, 120000, 8e6,   2.5, 2500,  700, 1.00),
 "core":          (.38, 10,  40000, 1.5e6, 4.0,  600,  250, 1.00),
 "transactional": (.20, 28,   6000, 2e5,   3.0,  250,  300, 1.00),
 "high_touch":    (.15,  4,  30000, 4e5,   4.0,  600,  350, 1.00),
 "declining":     (.15,  9,  35000, 9e5,   4.0,  600,  250, 0.10),
}
names = list(ARCH)
arch = rng.choice(names, N_CLIENTS, p=[ARCH[a][0] for a in names])
IND = ["Manufacturing","Technology","Energy","Healthcare","Retail","Logistics","Pharma","Automotive"]
GEO = {"India":"Asia Pacific","Singapore":"Asia Pacific","Japan":"Asia Pacific","United States":"North America",
       "United Kingdom":"EMEA","Germany":"EMEA","UAE":"EMEA","Brazil":"Latin America"}
country = rng.choice(list(GEO), N_CLIENTS)
size_map = {"strategic":"Large","core":"Mid","transactional":"Small","high_touch":"Mid","declining":"Mid"}

clients, accounts, txns, revenue, costs, truth = [], [], [], [], [], []
acc_no = txn_no = 0
for i in range(N_CLIENTS):
    cid, a = f"C{i+1:05d}", arch[i]
    _, rate, amt, bal, bps, rm, support, drift = ARCH[a]
    scale = rng.lognormal(0, .5)                       # client-level size variation
    clients.append([cid, f"Client {i+1:05d} Ltd", rng.choice(IND), country[i], GEO[country[i]],
                    size_map[a] if rng.random() > .1 else rng.choice(["Small","Mid","Large"]),
                    (pd.Timestamp("2015-01-01") + pd.Timedelta(days=int(rng.integers(0, 3500)))).date(),
                    f"RM{rng.integers(1,41):02d}", rng.choice(["AA","A","BBB","BB","B"], p=[.1,.25,.35,.2,.1])])
    truth.append([cid, a])
    n_acc = int(rng.integers(2,5) if a == "strategic" else rng.integers(1,3))
    accs, balances = [], []
    for k in range(n_acc):
        acc_no += 1
        aid = f"A{acc_no:06d}"
        b = bal*scale*rng.lognormal(0,.35)/n_acc
        accs.append(aid); balances.append(b)
        accounts.append([aid, cid, rng.choice(["Current","Cash Management","Trade","Escrow"], p=[.45,.3,.2,.05]),
                         rng.choice(["USD","EUR","GBP","INR","SGD"]), "2020-01-01", "Active", round(b,2)])
    stop = MONTHS
    if a == "declining" and rng.random() < .35: stop = int(rng.integers(16, 23))   # goes quiet
    for m, month in enumerate(months):
        if m >= stop: factor = 0
        elif a == "declining": factor = 1 - (1-drift)*max(m-10, 0)/13
        else: factor = 1.0
        n = rng.poisson(rate*factor*min(scale,2)/2)    # halved to keep files light
        fee_total = 0.0
        if n:
            amounts = np.round(rng.lognormal(np.log(amt*scale), .8, n), 2)
            types = rng.choice(["Domestic Payment","Cross-Border Payment","FX","Collection","Trade Finance"], n, p=[.4,.22,.13,.2,.05])
            status = rng.choice(["Completed","Failed","Reversed"], n, p=[.96,.03,.01])
            chan = rng.choice(["API","Online Portal","SWIFT","Branch"], n, p=[.4,.35,.2,.05])
            days = rng.integers(0, month.days_in_month, n)
            who = rng.integers(0, n_acc, n)
            fees = np.round(np.where(status=="Completed", amounts*bps/1e4 + 5, 0), 2)
            fee_total = fees.sum()
            for j in range(n):
                txn_no += 1
                txns.append((f"T{txn_no:08d}", accs[who[j]], (month + pd.Timedelta(days=int(days[j]))).date(),
                             types[j], amounts[j], chan[j], status[j], fees[j]))
        bal_now = sum(balances)*(.4+.6*factor)
        lines = {"Transaction Fees": fee_total,
                 "Net Interest Income": bal_now*.011/12*rng.lognormal(0,.1),
                 "Account Service Fees": 250*n_acc,
                 "FX and Advisory": (amt*scale*.02 if a=="strategic" else amt*scale*.004)*factor*rng.lognormal(0,.4)}
        for t, v in lines.items():
            revenue.append((cid, month.date(), t, round(float(v),2)))
        cl = {"Transaction Processing": n*(8 if a=="transactional" else 7),
              "Relationship Management": rm*rng.lognormal(0,.25),
              "Compliance and KYC": (350 if a=="strategic" else 180 if a=="high_touch" else 70)*rng.lognormal(0,.3),
              "Client Support": support*rng.lognormal(0,.35)}
        for t, v in cl.items():
            costs.append((cid, month.date(), t, round(float(v),2)))

C = pd.DataFrame(clients, columns="client_id client_name industry country region company_size onboarding_date relationship_manager credit_rating".split())
A = pd.DataFrame(accounts, columns="account_id client_id account_type currency open_date status avg_balance_usd".split())
T = pd.DataFrame(txns, columns="transaction_id account_id txn_date txn_type amount_usd channel status fee_usd".split())
R = pd.DataFrame(revenue, columns="client_id revenue_month revenue_type revenue_usd".split())
S = pd.DataFrame(costs, columns="client_id cost_month cost_type cost_usd".split())

# Inject realistic data-quality problems for the cleaning step
def pick(df, frac): return rng.choice(df.index, int(len(df)*frac), replace=False)
C.loc[pick(C,.02),"industry"] = None
ix = pick(C,.05); C.loc[ix,"industry"] = C.loc[ix,"industry"].str.upper()
C.loc[pick(C,.03),"credit_rating"] = None
T.loc[pick(T,.01),"channel"] = None
ix = pick(T,.001); T.loc[ix,"amount_usd"] *= -1
T = pd.concat([T, T.loc[pick(T,.004)]], ignore_index=True).sample(frac=1, random_state=SEED)

for name, df in dict(clients=C, accounts=A, transactions=T, revenue=R, service_costs=S).items():
    df.to_csv(RAW/f"{name}.csv", index=False)
    print(f"{name:14s}{len(df):>9,}")
pd.DataFrame(truth, columns=["client_id","archetype"]).to_csv(RAW/"_synthetic_truth.csv", index=False)
