# Model validation

| Check | Result | Reading |
|---|---|---|
| Silhouette (k=5) | 0.40 | Moderate separation, usable but overlapping |
| Davies-Bouldin | 0.88 | Lower is better; best among k=2 to 8 |
| Stability (30 runs on 80% samples), ARI | mean 0.98, min 0.94 | Segments are reproducible |
| Agreement with hierarchical clustering, ARI | 0.57 | Only partial; boundaries depend on the algorithm |
| Agreement with hidden synthetic archetypes, ARI | 0.69 | Recovers much of the planted structure (not possible with real data) |

k was chosen as the best silhouette for k between 3 and 6, since 2 groups are too coarse to act on.
Features: log recency, frequency, monetary value and balance, clipped margin and revenue trend, all standardised.
Because margin is a feature, segment profit differences are expected and are not independent proof of quality.
See `reports/kmeans_k_selection.csv`, `reports/cluster_profiles.csv` and `reports/figures/`.
