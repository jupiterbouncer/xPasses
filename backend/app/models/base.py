"""Documented base interface for Phase 2+ tactical modelling modules."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.data.schemas import Pass


class BaseTacticalModel(ABC):
    """Abstract base class shared by all future xPasses modelling modules.

    Subclasses operate directly on normalized :class:`app.data.schemas.Pass` sequences
    and feature representations (such as 12x8 PitchZoneGrid mappings or pass networks).
    """

    name: str = "base_tactical_model"
    description: str = "Abstract tactical model interface."
    phase: str = "Phase 2+"
    planned_capabilities: tuple[str, ...] = ()

    @abstractmethod
    def fit(self, passes: list[Pass], **kwargs: Any) -> "BaseTacticalModel":
        """Fit model parameters from normalized historical pass events."""

    @abstractmethod
    def predict(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        """Generate predictions or tactical valuations for new pass events."""

    def simulate(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        """Run forward tactical simulations (implemented by simulation models)."""
        raise NotImplementedError(
            f"Model '{self.name}' is scheduled for {self.phase} and is not yet implemented."
        )
