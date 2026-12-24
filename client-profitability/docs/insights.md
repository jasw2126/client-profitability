# Business insights and recommendations

All data is **synthetic**. The patterns were designed into the generator, so these findings show the method, not real banking facts. Figures are USD, Dec 2025 to Nov 2026.

## Portfolio
- Revenue $42.44M, service cost $18.97M, profit $23.47M (55.3% margin), 1,200 clients.
- 240 High Value clients (20%) produce $20.16M, about 86% of net profit.
- 396 clients (33%) are unprofitable and lose $1.24M.
- Relationship Management (51%) and Client Support (33%) make up most of the cost of unprofitable clients.

## Segments (K-Means)
| Segment | Clients | Revenue | Profit | What to do |
|---|---|---|---|---|
| Strategic Relationships | 204 | $26.17M | $19.10M | Named senior coverage, quarterly reviews, FX and trade cross-sell |
| Core Stable | 414 | $10.15M | $4.88M | Cash-management and FX product bundles |
| Declining / At Risk | 175 | $2.36M | $0.32M | 30-day outreach for clients with falling revenue or activity |
| High Cost-to-Serve | 182 | $1.74M | -$0.77M | Pooled coverage, self-service, minimum-fee review |
| High-Volume Thin Margin | 225 | $2.02M | -$0.06M | API straight-through processing, volume-based repricing |

## Scenarios (illustrative assumptions, not forecasts)
| Action | Assumption | Annual effect |
|---|---|---|
| Fix loss makers | Recover 30% to 50% of current losses | $0.37M to $0.62M profit |
| Cross-sell to Core Stable | 5% revenue uplift | about $0.51M revenue |
| Retain declining clients | Avoid losing a further 10% of segment revenue | about $0.24M revenue |

## Priorities
1. Protect the Strategic segment, because profit is highly concentrated.
2. Lower cost-to-serve before repricing, to limit attrition risk.
3. Run the retention watchlist (SQL Q5) monthly.
4. Pilot each action with a control group and measure it before scaling.

## Limitations
- Profit excludes credit losses, capital charges, funding cost allocation and tax.
- The K-Means structure is moderate (silhouette 0.40) and segment boundaries are soft.
- Onboarding date and account status are not modelled as churn outcomes, so this does not predict churn.
