"""Unsupervised learning on contribution profiles.

Each impact category is described by its contribution profile: the share of
its total that comes from each contributor (absolute values, so credits count
by their size). Categories with similar profiles are driven by the same
processes, so they tend to move together when those processes change.
Hierarchical clustering (average linkage, cosine distance) groups them.

The number of groups is chosen with the mean silhouette score. Because small
differences in the score mean little, the smallest number of groups whose
score is within TOLERANCE of the best one is chosen, and the other close
choices are reported.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

TOLERANCE = 0.02
MAX_GROUPS = 10


@dataclass
class ClusterResult:
    labels: pd.Series          # category -> group number (1, 2, ...)
    silhouette: float | None   # mean silhouette of the chosen grouping
    drivers: dict              # group number -> main contributors, largest first
    scores: dict = field(default_factory=dict)   # number of groups -> mean silhouette
    close: list = field(default_factory=list)    # other numbers of groups within TOLERANCE
    tolerance: float = TOLERANCE


def _silhouette(dist: np.ndarray, labels: np.ndarray) -> float:
    scores = []
    for i in range(len(labels)):
        same = (labels == labels[i])
        same[i] = False
        if not same.any():
            scores.append(0.0)
            continue
        a = dist[i, same].mean()
        b = min(dist[i, labels == other].mean() for other in set(labels) if other != labels[i])
        scores.append(0.0 if max(a, b) == 0 else (b - a) / max(a, b))
    return float(np.mean(scores))


def choose_groups(scores: dict, tolerance: float = TOLERANCE) -> tuple:
    """Smallest number of groups whose score is within `tolerance` of the best,
    and the other numbers of groups that are also within it."""
    best = max(scores.values())
    near = sorted(k for k, s in scores.items() if s >= best - tolerance - 1e-12)
    return near[0], near[1:]


def cluster_categories(sh: pd.DataFrame, max_groups: int = MAX_GROUPS,
                       n_drivers: int = 2) -> ClusterResult:
    from scipy.cluster.hierarchy import fcluster, linkage       # loaded only when needed
    from scipy.spatial.distance import pdist, squareform

    profiles = sh.abs().fillna(0.0)
    profiles = profiles.div(profiles.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    n = len(profiles)

    scores, labelling = {}, {}
    if n >= 3:
        condensed = np.nan_to_num(pdist(profiles.values, metric="cosine"), nan=1.0)
        tree = linkage(condensed, method="average")
        dist = squareform(condensed)
        for k in range(2, min(max_groups, n - 1) + 1):
            labels = fcluster(tree, k, criterion="maxclust")
            if len(set(labels)) == k:
                scores[k] = round(_silhouette(dist, labels), 2)
                labelling[k] = labels

    if scores:
        chosen, close = choose_groups(scores)
        raw, silhouette = labelling[chosen], scores[chosen]
    else:
        raw, silhouette, close = np.ones(n, dtype=int), None, []

    order = {}
    for label in raw:                       # renumber groups by first appearance
        order.setdefault(label, len(order) + 1)
    labels = pd.Series([order[x] for x in raw], index=profiles.index, name="group")

    drivers = {}
    for group in sorted(set(labels)):
        mean_profile = profiles[labels == group].mean()
        drivers[group] = list(mean_profile.sort_values(ascending=False, kind="stable")
                              .head(n_drivers).index)
    return ClusterResult(labels, silhouette, drivers, scores, close)
