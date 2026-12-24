"""Profitability, value tiers, RFM, K-Means, validation and dashboard tables."""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score, adjusted_rand_score
from config import *

C,A,T,R,S = (pd.read_csv(CLEAN/f"{n}.csv") for n in "clients accounts transactions revenue service_costs".split())
T["txn_date"] = pd.to_datetime(T.txn_date)
R["revenue_month"] = pd.to_datetime(R.revenue_month); S["cost_month"] = pd.to_datetime(S.cost_month)
L12 = pd.Timestamp("2025-12-01"); L6 = pd.Timestamp("2026-06-01")

T = T.merge(A[["account_id","client_id"]], on="account_id")
done = T[T.status=="Completed"]; done12 = done[done.txn_date>=L12]
r12 = R[R.revenue_month>=L12]; s12 = S[S.cost_month>=L12]
f = C.set_index("client_id")
f["revenue"] = r12.groupby("client_id").revenue_usd.sum()
f["cost"] = s12.groupby("client_id").cost_usd.sum()
f["profit"] = f.revenue - f.cost
f["margin"] = f.profit / f.revenue.replace(0, np.nan)
f["txn_count"] = done12.groupby("client_id").size()
f["txn_volume"] = done12.groupby("client_id").amount_usd.sum()
f["avg_balance"] = A.groupby("client_id").avg_balance_usd.sum()
f[["txn_count","txn_volume"]] = f[["txn_count","txn_volume"]].fillna(0)

# Value tiers (same rule as SQL view v_client_value)
pct = (f.profit.rank(method="min")-1)/(len(f)-1)
f["value_tier"] = np.select([f.profit<0, pct>=.8, f.profit<2500], ["Unprofitable","High Value","Low Value"], "Mid Value")

# RFM
last = done.groupby("client_id").txn_date.max()
f["recency_days"] = (pd.Timestamp(AS_OF) - last.reindex(f.index)).dt.days.fillna(730)
def score(s, asc=True): return pd.qcut(s.rank(method="first", ascending=asc), 5, labels=[1,2,3,4,5]).astype(int)
f["R"] = score(f.recency_days, asc=False); f["F"] = score(f.txn_count); f["M"] = score(f.revenue)
f["rfm_code"] = f.R.astype(str)+f.F.astype(str)+f.M.astype(str)
f["rfm_segment"] = np.select(
    [(f.R>=4)&(f.F>=4)&(f.M>=4), (f.R<=2)&((f.F>=3)|(f.M>=3)), (f.F>=4)&(f.M<=2), (f.R<=2)&(f.F<=2)],
    ["Champions","At Risk","Frequent Low Revenue","Dormant"], "Steady")

prior = R[(R.revenue_month>=L12)&(R.revenue_month<L6)].groupby("client_id").revenue_usd.sum()
recent = R[R.revenue_month>=L6].groupby("client_id").revenue_usd.sum()
f["revenue_trend"] = (recent/prior - 1).fillna(0)

# K-Means features: log for skew, clipping for extreme ratios
X = pd.DataFrame({
    "log_recency": np.log1p(f.recency_days), "log_frequency": np.log1p(f.txn_count),
    "log_monetary": np.log1p(f.revenue), "margin": f.margin.clip(-2,1),
    "log_balance": np.log1p(f.avg_balance), "revenue_trend": f.revenue_trend.clip(-1,1)}, index=f.index)
Z = StandardScaler().fit_transform(X)

rows = []
for k in range(2,9):
    km = KMeans(k, n_init=20, random_state=SEED).fit(Z)
    rows.append((k, km.inertia_, silhouette_score(Z,km.labels_), davies_bouldin_score(Z,km.labels_), calinski_harabasz_score(Z,km.labels_)))
ev = pd.DataFrame(rows, columns=["k","inertia","silhouette","davies_bouldin","calinski_harabasz"])
ev.to_csv(REPORTS/"kmeans_k_selection.csv", index=False)
# k=2 is too coarse to drive actions, so choose the best silhouette for k between 3 and 6
K = int(ev[ev.k.between(3,6)].set_index("k").silhouette.idxmax())
km = KMeans(K, n_init=50, random_state=SEED).fit(Z); f["cluster"] = km.labels_

# Validation
rng = np.random.default_rng(SEED); ari = []
for _ in range(30):
    idx = rng.choice(len(Z), int(.8*len(Z)), replace=False)
    m = KMeans(K, n_init=10, random_state=int(rng.integers(1e9))).fit(Z[idx])
    ari.append(adjusted_rand_score(km.labels_, m.predict(Z)))
hier = adjusted_rand_score(km.labels_, AgglomerativeClustering(K).fit_predict(Z))
truth = pd.read_csv(RAW/"_synthetic_truth.csv").set_index("client_id").archetype.reindex(f.index)
val = pd.Series({"chosen_k":K, "silhouette":silhouette_score(Z,km.labels_),
    "davies_bouldin":davies_bouldin_score(Z,km.labels_), "stability_ARI_mean":np.mean(ari),
    "stability_ARI_min":np.min(ari), "hierarchical_agreement_ARI":hier,
    "synthetic_archetype_ARI":adjusted_rand_score(truth, km.labels_)})
val.round(3).to_csv(REPORTS/"validation_metrics.csv", header=["value"])

# Cluster profiles and business names derived from each cluster's medians
prof = f.groupby("cluster").agg(clients=("profit","size"), revenue=("revenue","median"), profit=("profit","median"),
    margin=("margin","median"), txns=("txn_count","median"), recency=("recency_days","median"),
    balance=("avg_balance","median"), trend=("revenue_trend","median"), total_profit=("profit","sum"))
names = {}
top = prof.revenue.idxmax()
for c, p in prof.iterrows():
    if c == top: n = "Strategic Relationships"
    elif p.trend < -.2: n = "Declining / At Risk"
    elif p.profit < 0: n = "High-Volume Thin Margin" if p.txns > prof.txns.median() else "High Cost-to-Serve"
    elif p.txns > prof.txns.median(): n = "Active Transactors"
    else: n = "Core Stable"
    names[c] = n if n not in names.values() else f"{n} {c}"
prof.insert(0, "segment", pd.Series(names)); f["segment"] = f.cluster.map(names)
prof.round(3).to_csv(REPORTS/"cluster_profiles.csv")

# Recommended action per client (first matching rule wins)
f["action"] = np.select(
    [(f.value_tier=="High Value")&(f.revenue_trend<-.2), f.revenue_trend<-.2, f.value_tier=="Unprofitable",
     f.value_tier=="High Value", f.value_tier=="Mid Value"],
    ["Urgent senior RM retention visit","Retention outreach and service review","Reprice or reduce cost-to-serve",
     "Protect and cross-sell","Targeted product cross-sell"], "Move to digital self-service")

fig, ax = plt.subplots(1,2,figsize=(10,3.8))
ax[0].plot(ev.k, ev.inertia, marker="o"); ax[0].set_title("Elbow"); ax[0].set_xlabel("k")
ax[1].plot(ev.k, ev.silhouette, marker="o"); ax[1].set_title("Silhouette"); ax[1].set_xlabel("k")
plt.tight_layout(); plt.savefig(FIGS/"k_selection.png", dpi=110); plt.close()
pc = PCA(2, random_state=SEED).fit_transform(Z)
plt.figure(figsize=(8,5))
for c, n in names.items(): plt.scatter(*pc[f.cluster==c].T, s=10, label=n)
plt.legend(); plt.title("Client segments (PCA projection)"); plt.tight_layout(); plt.savefig(FIGS/"segments_pca.png", dpi=110); plt.close()

f.reset_index().to_csv(REPORTS/"client_scorecard.csv", index=False)

# Dashboard tables
f.reset_index().to_csv(DASH/"dim_client.csv", index=False)
d = pd.DataFrame({"date":pd.date_range(START, periods=MONTHS, freq="MS")})
d["year"]=d.date.dt.year; d["month_label"]=d.date.dt.strftime("%b %Y"); d["month_sort"]=d.year*100+d.date.dt.month
d.to_csv(DASH/"dim_date.csv", index=False)
R.rename(columns={"revenue_month":"date"}).to_csv(DASH/"fact_revenue.csv", index=False)
S.rename(columns={"cost_month":"date"}).to_csv(DASH/"fact_cost.csv", index=False)
T["date"] = T.txn_date.dt.to_period("M").dt.to_timestamp()
T.groupby(["client_id","date","txn_type","channel","status"], as_index=False).agg(
    txn_count=("amount_usd","size"), amount_usd=("amount_usd","sum")).to_csv(DASH/"fact_transactions.csv", index=False)

print(ev.round(3).to_string(index=False)); print(val.round(3).to_string()); print(prof.round(2).to_string())
