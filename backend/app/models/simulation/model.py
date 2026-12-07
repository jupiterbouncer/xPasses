"""Placeholder interface for Possession Flow & Tactical Simulation (Phase 3)."""

from __future__ import annotations

from typing import Any

from app.data.schemas import Pass
from app.models.base import BaseTacticalModel


class PossessionSimulationModel(BaseTacticalModel):
    """Simulates possession chains and what-if tactical adjustments.

    Planned implementation samples transition probabilities from the learned
    passing graph and zone-to-zone transition matrix.
    """

    name = "simulation"
    description = (
        "Simulates how possessions unfold and tests 'what-if' player positioning "
        "changes before kick-off."
    )
    phase = "Phase 3"
    planned_capabilities = (
        "Monte Carlo possession-chain rollouts over the team pass network",
        "Counterfactual pressing & position-shift sensitivity analysis",
        "Animated trajectory overlay for the frontend <Pitch /> component",
    )

    def fit(self, passes: list[Pass], **kwargs: Any) -> "PossessionSimulationModel":
        """Fit transition dynamics for simulation (not yet implemented)."""
        raise NotImplementedError(
            "Possession simulation is planned for Phase 3 and is not yet implemented."
        )

    def predict(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        """Run single-step next-pass distribution predictions (not yet implemented)."""
        return self.simulate(passes, **kwargs)

    def simulate(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        """Simulate synthetic possession trajectories (not yet implemented)."""
        raise NotImplementedError(
            "Possession simulation is planned for Phase 3 and is not yet implemented."
        )
