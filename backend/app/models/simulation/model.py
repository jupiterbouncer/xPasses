"""Empirical passing-chain simulation with whole-possession holdout."""

from collections import Counter, defaultdict
from random import Random

from app.data.schemas import Pass
from app.features.zones import PitchZoneGrid, is_in_final_third
from app.models.base import BaseTacticalModel

GRID = PitchZoneGrid()
SEED = 42
ROLLOUTS = 1000
STEP_LIMIT = 30
Zone = tuple[int, int]


def split_possessions(passes: list[Pass]) -> tuple[list[list[Pass]], list[list[Pass]]]:
    groups = defaultdict(list)
    for p in passes:
        groups[p.match_id, p.team, p.possession_id].append(p)
    keys = sorted(groups)
    Random(SEED).shuffle(keys)
    chains = [sorted(groups[key], key=lambda p: p.sequence_index) for key in keys]
    n_test = max(1, len(chains) // 5) if len(chains) > 1 else 0
    return chains[n_test:], chains[:n_test]


def steps(chain: list[Pass]):
    """Yield each observed pass until its chain enters the final third or stops."""
    for i, p in enumerate(chain):
        if p.outcome != "Complete":
            yield p, "stop", None
            break
        if is_in_final_third(p.end_x):
            yield p, "entry", None
            break
        if i + 1 == len(chain):
            yield p, "stop", None
            break
        following = chain[i + 1]
        yield p, "move", GRID.coordinates_to_zone(following.x, following.y)


class PossessionSimulationModel(BaseTacticalModel):
    name = "simulation"
    phase = "Phase 3"
    description = "Estimate final-third entry by pass from a starting zone."

    def fit(self, passes: list[Pass], **kwargs) -> "PossessionSimulationModel":
        training, held_out = split_possessions(passes)
        self.moves = defaultdict(list)
        self.starts = Counter()
        self.observed = Counter()
        self.observed_entries = Counter()
        for chain in training:
            self.starts[GRID.coordinates_to_zone(chain[0].x, chain[0].y)] += 1
            for p, outcome, next_zone in steps(chain):
                self.moves[GRID.coordinates_to_zone(p.x, p.y)].append((p, outcome, next_zone))
        for chain in held_out:
            zone = GRID.coordinates_to_zone(chain[0].x, chain[0].y)
            self.observed[zone] += 1
            self.observed_entries[zone] += any(outcome == "entry" for _, outcome, _ in steps(chain))
        return self

    def simulate(self, passes=None, *, start_zone: Zone | None = None, **kwargs) -> dict:
        supported = sorted((z for z in self.moves if z[0] < 8),
                           key=lambda z: (-self.starts[z], -len(self.moves[z]), z))
        zone = start_zone or (supported[0] if supported else (0, 0))
        runs = ROLLOUTS if zone in self.moves else 0
        rng = Random(SEED)
        counts = Counter()
        example = []
        for run in range(runs):
            current = zone
            result = "unresolved"
            for _ in range(STEP_LIMIT):
                options = self.moves.get(current)
                if not options:
                    break
                p, outcome, next_zone = rng.choice(options)
                if run == 0:
                    example.append(p.model_dump(include={"player", "recipient", "x", "y", "end_x", "end_y"}))
                if outcome != "move":
                    result = outcome
                    break
                current = next_zone
            counts[result] += 1
        observed = self.observed[zone]
        return dict(start_col=zone[0], start_row=zone[1], supported_zones=supported,
                    status="ready" if runs else "insufficient_data", seed=SEED, rollout_budget=ROLLOUTS,
                    rollouts=runs, entries=counts["entry"], stops=counts["stop"], unresolved=counts["unresolved"],
                    entry_rate=counts["entry"] / runs if runs else None,
                    unresolved_rate=counts["unresolved"] / runs if runs else None,
                    training_starts=self.starts[zone], training_passes=len(self.moves.get(zone, [])),
                    held_out_chains=observed, held_out_entries=self.observed_entries[zone],
                    observed_rate=self.observed_entries[zone] / observed if observed else None,
                    example_passes=example)

    def predict(self, passes: list[Pass], **kwargs) -> dict:
        return self.simulate(passes, **kwargs)
