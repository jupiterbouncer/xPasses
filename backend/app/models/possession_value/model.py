"""Placeholder interface for Expected Threat (xT) / VAEP Possession Value (Phase 2)."""

from __future__ import annotations

from typing import Any

from app.data.schemas import Pass
from app.models.base import BaseTacticalModel


class PossessionValueModel(BaseTacticalModel):
    """Scores each pass by how much it increases the team's chance of scoring.

    Planned implementation uses a Markov Expected Threat (xT) surface on the
    configurable 12x8 PitchZoneGrid and scikit-learn action-value estimators.
    """

    name = "possession_value"
    description = (
        "Computes Expected Threat (xT) and VAEP-style action values to show "
        "which passes truly moved the team closer to a goal."
    )
    phase = "Phase 2"
    planned_capabilities = (
        "12x8 Markov Expected Threat (xT) transition & shot-probability grid",
        "Pass-level xT delta attribution per player and passing lane",
        "Pitch heatmap overlay layer for the frontend <Pitch /> component",
    )

    def fit(self, passes: list[Pass], **kwargs: Any) -> "PossessionValueModel":
        """Estimate zone transition and threat values (not yet implemented)."""
        raise NotImplementedError(
            "Possession value (xT/VAEP) modelling is planned for Phase 2 and is not yet implemented."
        )

    def predict(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        """Score passes with xT / VAEP delta values (not yet implemented)."""
        raise NotImplementedError(
            "Possession value (xT/VAEP) modelling is planned for Phase 2 and is not yet implemented."
        )
