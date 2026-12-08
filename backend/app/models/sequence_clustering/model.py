"""Group possession chains by geometry, speed and progression."""

from __future__ import annotations

from collections import defaultdict
from math import hypot
from typing import Any

import numpy as np

from app.data.schemas import Pass
from app.features.progressive import is_into_final_third, is_progressive_pass
from app.models.base import BaseTacticalModel


def _chains(passes: list[Pass], min_passes: int) -> list[list[Pass]]:
    groups: dict[tuple[int, str, int], list[Pass]] = defaultdict(list)
    for p in passes:
        groups[p.match_id, p.team, p.possession_id].append(p)
    return [sorted(group, key=lambda p: p.sequence_index) for group in groups.values()
            if len(group) >= min_passes]


def _features(chain: list[Pass]) -> list[float]:
    first, last = chain[0], chain[-1]
    gain, drift = last.end_x - first.x, last.end_y - first.y
    ys = [y for p in chain for y in (p.y, p.end_y)]
    length = sum(hypot(p.end_x - p.x, p.end_y - p.y) for p in chain)
    duration = max(1, (last.minute - first.minute) * 60 + last.second - first.second)
    return [first.x, first.y, last.end_x, last.end_y, gain, abs(drift), np.mean(ys),
            max(ys) - min(ys), len(chain), length, hypot(gain, drift) / max(1e-6, length),
            duration, len(chain) / duration, float(any(map(is_into_final_third, chain))),
            sum(map(is_progressive_pass, chain)) / len(chain)]


def _label(mean: np.ndarray) -> str:
    gain, flank, directness = mean[4], mean[6], mean[10]
    if gain >= 30 and directness >= 0.65:
        return "Direct counter"
    if gain > 0 and flank < 80 / 3:
        return "Left-wing progression"
    if gain > 0 and flank > 160 / 3:
        return "Right-wing progression"
    return "Deep circulation" if mean[2] < 60 else "Patient central build-up"


class SequenceClusteringModel(BaseTacticalModel):
    name = "sequence_clustering"
    phase = "Phase 2"

    def fit(self, passes: list[Pass], *, k: int = 4, min_passes: int = 3, **kwargs: Any) -> "SequenceClusteringModel":
        # Import only when this layer is opened so the explorer starts quickly.
        from sklearn.cluster import KMeans
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler

        self.min_passes = min_passes
        chains = _chains(passes, min_passes)
        self.pipeline = None
        if chains:
            features = np.array([_features(chain) for chain in chains])
            k = min(k, len(np.unique(features, axis=0)))
            self.pipeline = Pipeline([("scaler", StandardScaler()),
                                      ("kmeans", KMeans(n_clusters=k, n_init=10, random_state=42))])
            self.pipeline.fit(features)
        return self

    def predict(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        chains = _chains(passes, self.min_passes)
        if not chains or self.pipeline is None:
            return dict(total_sequences=0, k=0, clusters=[])
        features = np.array([_features(chain) for chain in chains])
        distances = self.pipeline.transform(features)
        labels = distances.argmin(axis=1)
        clusters = []
        for label in np.unique(labels):
            members = np.flatnonzero(labels == label)
            mean = features[members].mean(axis=0)
            prototype = chains[members[distances[members, label].argmin()]]
            clusters.append(dict(
                cluster_id=int(label), label=_label(mean), count=len(members),
                share_pct=100 * len(members) / len(chains), avg_passes=mean[8], avg_net_gain=mean[4],
                final_third_pct=100 * mean[13],
                summary=f"These chains average {mean[8]:.1f} passes and enter the final third {mean[13]:.0%} of the time.",
                prototype_passes=[p.model_dump(include={"x", "y", "end_x", "end_y", "player", "recipient"})
                                  for p in prototype],
            ))
        clusters.sort(key=lambda item: (-item["count"], item["cluster_id"]))
        return dict(total_sequences=len(chains), k=len(clusters), clusters=clusters)
