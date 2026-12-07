"""Placeholder interface for Pass Sequence Embeddings & Clustering (Phase 2)."""

from __future__ import annotations

from typing import Any

from app.data.schemas import Pass
from app.models.base import BaseTacticalModel


class SequenceClusteringModel(BaseTacticalModel):
    """Clusters possession chains into recurring tactical build-up archetypes.

    Planned implementation will embed sequences using zone transitions from
    :class:`app.features.zones.PitchZoneGrid` and cluster via scikit-learn.
    """

    name = "sequence_clustering"
    description = (
        "Groups possession chains into recognizable tactical styles "
        "(e.g., short build-up, wing switch, direct counter)."
    )
    phase = "Phase 2"
    planned_capabilities = (
        "Possession-level trajectory encoding over 12x8 pitch zones",
        "Unsupervised clustering (KMeans / HDBSCAN) via scikit-learn",
        "Cluster prototype visualization on the reusable <Pitch /> component",
    )

    def fit(self, passes: list[Pass], **kwargs: Any) -> "SequenceClusteringModel":
        """Fit sequence embeddings and cluster centroids (not yet implemented)."""
        raise NotImplementedError(
            "Sequence clustering is planned for Phase 2 and is not yet implemented."
        )

    def predict(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        """Assign possession sequences to style clusters (not yet implemented)."""
        raise NotImplementedError(
            "Sequence clustering is planned for Phase 2 and is not yet implemented."
        )
