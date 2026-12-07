"""Future tactical modelling packages (Phase 2+): sequence clustering, possession value, simulation."""

from app.models.base import BaseTacticalModel
from app.models.possession_value.model import PossessionValueModel
from app.models.sequence_clustering.model import SequenceClusteringModel
from app.models.simulation.model import PossessionSimulationModel

MODEL_REGISTRY: dict[str, type[BaseTacticalModel]] = {
    "sequence_clustering": SequenceClusteringModel,
    "possession_value": PossessionValueModel,
    "simulation": PossessionSimulationModel,
}

__all__ = [
    "BaseTacticalModel",
    "SequenceClusteringModel",
    "PossessionValueModel",
    "PossessionSimulationModel",
    "MODEL_REGISTRY",
]
