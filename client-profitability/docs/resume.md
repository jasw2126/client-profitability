# Resume and interview material

**Corporate Client Profitability & Intelligent Segmentation System** | Python, PostgreSQL, SQL, Scikit-learn, Streamlit, Excel
- Built an analytics pipeline on synthetic corporate banking data (1,200 clients, about 220,000 transactions) with data-quality checks and fee reconciliation.
- Wrote PostgreSQL views and window-function queries for profitability, profit concentration and retention watchlists.
- Segmented clients with RFM and K-Means (5 clusters; stability ARI 0.98, silhouette 0.40), finding 33% of clients unprofitable.
- Delivered a formula-driven Excel report and an interactive Streamlit dashboard with recommended actions by segment.

**30-second pitch:** I wanted to see which corporate clients actually create value once cost-to-serve is counted. I generated synthetic data, cleaned it, modelled it in PostgreSQL, then tiered and clustered clients. Profit was highly concentrated, and a third of clients lost money, mainly through relationship and support costs.

**Likely questions**
- Why synthetic data? Real client data is confidential. The findings show method, not market facts.
- Why aggregate before joining? Joining revenue, cost and transactions directly multiplies rows and inflates totals.
- Why log transforms and scaling? K-Means uses distance, so skewed or large-scale features would dominate.
- Why k=5? Best silhouette for k from 3 to 6, and the clusters map to distinct actions.
- Weakness? Hierarchical clustering agrees only partly (ARI 0.57), so treat boundaries as soft.
