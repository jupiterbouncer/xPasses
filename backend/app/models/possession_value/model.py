"""Expected Threat from observed shots, carries and completed passes."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from app.config import BACKEND_ROOT
from app.data.cache import read_json, write_json
from app.data.schemas import Pass, PossessionAction
from app.features.zones import PitchZoneGrid
from app.models.base import BaseTacticalModel


class PossessionValueModel(BaseTacticalModel):
    name = "possession_value"
    phase = "Phase 2"
    grid = PitchZoneGrid()

    def __init__(self) -> None:
        self.surface = np.zeros((self.grid.rows, self.grid.cols))

    def _zone(self, x: float, y: float) -> int:
        return self.grid.zone_to_id(*self.grid.coordinates_to_zone(x, y))

    def fit(self, actions: list[PossessionAction], **kwargs: Any) -> "PossessionValueModel":
        size = self.surface.size
        transitions = np.zeros((size, size))
        shots = np.zeros(size)
        goals = np.zeros(size)
        for action in actions:
            start = self._zone(action.x, action.y)
            if action.action_type == "Shot":
                shots[start] += 1
                goals[start] += action.is_goal
            elif action.action_type == "Carry" or action.outcome == "Complete":
                transitions[start, self._zone(action.end_x, action.end_y)] += 1

        # goals / actions = P(shot) * P(goal | shot). Unobserved zones stay zero.
        totals = np.maximum(1, shots + transitions.sum(axis=1))
        rewards = goals / totals
        move_probs = transitions / totals[:, None]
        values = np.zeros(size)
        for _ in range(50):
            updated = rewards + move_probs @ values
            change = np.abs(updated - values).max()
            values = updated
            if change < 1e-6:
                break
        self.surface = values.reshape(self.surface.shape)
        return self

    def predict(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]:
        totals: dict[str, float] = defaultdict(float)
        counts: dict[str, int] = defaultdict(int)
        jerseys = {}
        scored = []
        values = self.surface.ravel()
        for p in passes:
            delta = 0.0
            if p.outcome == "Complete":
                delta = float(values[self._zone(p.end_x, p.end_y)] - values[self._zone(p.x, p.y)])
            totals[p.player] += delta
            counts[p.player] += 1
            jerseys[p.player] = p.jersey_number
            scored.append(dict(player=p.player, recipient=p.recipient, minute=p.minute, x=p.x,
                               y=p.y, end_x=p.end_x, end_y=p.end_y, xt_added=delta))

        return dict(
            team_total_xt=sum(totals.values()), xt_surface=self.surface.tolist(),
            player_xt=[dict(player=name, jersey_number=jerseys[name], passes=counts[name],
                            total_xt=totals[name], avg_xt_per_pass=totals[name] / counts[name])
                       for name in sorted(totals, key=totals.get, reverse=True)],
            top_passes=sorted(scored, key=lambda row: row["xt_added"], reverse=True)[:10],
        )


def load_reference_model() -> tuple[PossessionValueModel, str]:
    """The shipped tournament sample makes first use independent of network access."""
    path = BACKEND_ROOT / ".cache" / "models" / "xt_12x8.json"
    weights = read_json(path)
    if weights is None:
        weights = read_json(Path(__file__).with_name("xt_reference.json"))
        write_json(path, weights)
    model = PossessionValueModel()
    model.surface = np.asarray(weights["xt_surface"], dtype=float)
    return model, weights["sample"]
