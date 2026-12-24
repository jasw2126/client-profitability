"""Client profitability dashboard. Run from the repository root: streamlit run app/dashboard.py"""
from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[1] / "data" / "dashboard"
L12, L6 = pd.Timestamp("2025-12-01"), pd.Timestamp("2026-06-01")
TIERS = ["High Value", "Mid Value", "Low Value", "Unprofitable"]
COLOURS = alt.Scale(domain=TIERS, range=["#14467A", "#4C8BC4", "#B5C4D4", "#B3372F"])

st.set_page_config(page_title="Client profitability", layout="wide")

@st.cache_data
def load():
    read = lambda n, **kw: pd.read_csv(DATA / f"{n}.csv", **kw)
    return (read("dim_client"), read("fact_revenue", parse_dates=["date"]),
            read("fact_cost", parse_dates=["date"]), read("fact_transactions", parse_dates=["date"]))

if not (DATA / "dim_client.csv").exists():
    st.error("Data not found. Run `python src/01_generate_data.py`, then scripts 02 and 03.")
    st.stop()
clients, rev, cost, txn = load()

st.title("Client profitability")
st.caption("Synthetic corporate banking data. Twelve months to 30 November 2026, in USD.")

view = clients
for col, label in [("region", "Region"), ("industry", "Industry"), ("company_size", "Company size"),
                   ("segment", "Segment"), ("value_tier", "Value tier")]:
    chosen = st.sidebar.multiselect(label, sorted(clients[col].unique()), placeholder="All")
    if chosen:
        view = view[view[col].isin(chosen)]
if view.empty:
    st.info("No clients match these filters. Remove one in the sidebar.")
    st.stop()
ids = view.client_id
rev, cost, txn = (d[d.client_id.isin(ids)] for d in (rev, cost, txn))

revenue, spend = view.revenue.sum(), view.cost.sum()
profit = revenue - spend
for box, label, value in zip(st.columns(5),
        ["Revenue", "Service cost", "Profit", "Margin", "Unprofitable clients"],
        [f"${revenue/1e6:,.2f}M", f"${spend/1e6:,.2f}M", f"${profit/1e6:,.2f}M",
         f"{profit/revenue:.1%}" if revenue else "n/a",
         f"{(view.profit < 0).sum():,}"]):
    box.metric(label, value)

overview, client_tab, segments, retention, detail = st.tabs(
    ["Overview", "Clients", "Segments", "Retention", "Client detail"])

with overview:
    st.subheader("Where profit is made and lost")
    st.write("Clients ranked from most to least profitable. The line rises while clients add profit "
             "and falls once loss-making clients are included.")
    curve = view[["client_id", "profit"]].sort_values("profit", ascending=False).reset_index(drop=True)
    curve["share"] = (curve.index + 1) / len(curve)
    curve["cumulative"] = curve.profit.cumsum() / 1e6
    st.altair_chart(alt.Chart(curve).mark_area(color="#14467A", opacity=.85).encode(
        x=alt.X("share:Q", title="Share of clients", axis=alt.Axis(format="%")),
        y=alt.Y("cumulative:Q", title="Cumulative profit (USD million)"),
        tooltip=[alt.Tooltip("share:Q", format=".0%"), alt.Tooltip("cumulative:Q", format=",.2f")]),
        width="stretch")
    left, right = st.columns(2)
    left.subheader("Monthly revenue and cost")
    monthly = pd.DataFrame({"Revenue": rev.groupby("date").revenue_usd.sum(),
                            "Service cost": cost.groupby("date").cost_usd.sum()})
    left.line_chart(monthly, color=["#14467A", "#B3372F"])
    right.subheader("Profit by industry")
    right.bar_chart(view.groupby("industry").profit.sum(), horizontal=True, color="#14467A")

with client_tab:
    st.altair_chart(alt.Chart(view).mark_circle(size=50, opacity=.7).encode(
        x=alt.X("revenue:Q", scale=alt.Scale(type="log"), title="Revenue (log scale)"),
        y=alt.Y("profit:Q", title="Profit"),
        color=alt.Color("value_tier:N", scale=COLOURS, title="Value tier"),
        tooltip=["client_id", "segment", "revenue", "cost", "profit"]).interactive(),
        width="stretch")
    cols = ["client_id", "industry", "region", "segment", "value_tier", "revenue", "cost", "profit"]
    st.dataframe(view[cols].sort_values("profit", ascending=False), hide_index=True, width="stretch")

with segments:
    g = view.groupby("segment").agg(clients=("client_id", "size"), revenue=("revenue", "sum"),
                                    cost=("cost", "sum"), profit=("profit", "sum"))
    g["margin %"] = (100 * g.profit / g.revenue).round(1)
    st.dataframe(g.sort_values("profit", ascending=False).round(1), width="stretch")
    st.bar_chart(g.profit, horizontal=True, color="#14467A")
    left, right = st.columns(2)
    left.subheader("Segment by value tier")
    left.dataframe(pd.crosstab(view.segment, view.value_tier), width="stretch")
    right.subheader("RFM group by segment")
    right.dataframe(pd.crosstab(view.rfm_segment, view.segment), width="stretch")

with retention:
    drop = st.slider("Show clients whose revenue fell by at least (%)", 10, 60, 30, 5)
    six = pd.DataFrame({
        "prior_6m": rev[(rev.date >= L12) & (rev.date < L6)].groupby("client_id").revenue_usd.sum(),
        "latest_6m": rev[rev.date >= L6].groupby("client_id").revenue_usd.sum()})
    six["change %"] = (100 * (six.latest_6m / six.prior_6m - 1)).round(1)
    watch = view.set_index("client_id")[["relationship_manager", "segment", "value_tier", "action"]].join(six)
    watch = watch[watch["change %"] <= -drop].assign(lost=lambda d: d.prior_6m - d.latest_6m)
    watch = watch.sort_values("lost", ascending=False).drop(columns="lost").round(1)
    if watch.empty:
        st.info("No clients fell that far. Lower the threshold.")
    else:
        st.write(f"{len(watch):,} clients, largest revenue loss first.")
        st.dataframe(watch, width="stretch")
        st.download_button("Download watchlist", watch.to_csv(), "retention_watchlist.csv", "text/csv")

with detail:
    cid = st.selectbox("Client", view.sort_values("client_id").client_id)
    c = view[view.client_id == cid].iloc[0]
    st.write(f"**{c.client_name}**: {c.segment}, {c.value_tier}. Suggested action: {c.action}.")
    r = rev[rev.client_id == cid].groupby("date").revenue_usd.sum()
    k = cost[cost.client_id == cid].groupby("date").cost_usd.sum()
    st.line_chart(pd.DataFrame({"Revenue": r, "Service cost": k}), color=["#14467A", "#B3372F"])
    left, right = st.columns(2)
    left.subheader("Cost by type, 12 months")
    left.bar_chart(cost[(cost.client_id == cid) & (cost.date >= L12)].groupby("cost_type").cost_usd.sum(),
                   horizontal=True, color="#B3372F")
    right.subheader("Completed transactions, 12 months")
    mine = txn[(txn.client_id == cid) & (txn.date >= L12) & (txn.status == "Completed")]
    right.dataframe(mine.groupby("txn_type")[["txn_count", "amount_usd"]].sum(), width="stretch")
