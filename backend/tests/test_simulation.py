from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.simulation import model as simulation
from app.models.simulation.model import PossessionSimulationModel, split_possessions
from tests.test_sequence_clustering import chain


def sample(possession, end=85, outcome="Complete"):
    p = chain(possession, 40, 5)[0]
    return p.model_copy(update={"end_x": end, "outcome": outcome})


@pytest.mark.parametrize(("end", "outcome", "rate"), [
    (80, "Complete", 1), (80, "Incomplete", 0), (79, "Complete", 0),
])
def test_entry_and_terminal_pass_rules(end, outcome, rate):
    model = PossessionSimulationModel().fit([sample(i, end, outcome) for i in range(10)])
    result = model.simulate()
    assert result["entry_rate"] == result["observed_rate"] == rate
    assert result["training_starts"] == 8
    assert result["entries"] + result["stops"] == result["rollouts"]
    assert result["unresolved"] == 0
    assert result == model.simulate()
    empty = model.simulate(start_zone=(0, 0))
    assert empty["status"] == "insufficient_data" and empty["rollouts"] == 0
    assert empty["entry_rate"] is None and empty["observed_rate"] is None


def test_disjoint_split_and_observed_outcomes():
    passes = []
    for i in range(25):
        first = sample(i, end=24)
        second = sample(i, end=85 if i % 2 else 29).model_copy(update={"x": 35, "sequence_index": 1})
        passes.extend([second, first])
    train, test = split_possessions(passes)
    assert {c[0].possession_id for c in train}.isdisjoint(c[0].possession_id for c in test)
    assert len(test) == 5
    model = PossessionSimulationModel().fit(passes)
    result = model.simulate(start_zone=(1, 4))
    assert result["held_out_entries"] == sum(c[0].possession_id % 2 for c in test)
    assert result["held_out_chains"] == len(test)
    assert result["example_passes"][1]["x"] == 35
    assert result["unresolved"] == 0


def test_bounded_repeat_zone_paths(monkeypatch):
    monkeypatch.setattr(simulation, "STEP_LIMIT", 1)
    first = sample(1, end=18)
    last = first.model_copy(update={"sequence_index": 1})
    result = PossessionSimulationModel().fit([first, last]).simulate()
    assert 0 < result["unresolved"] < result["rollouts"]
    assert result["unresolved"] + result["stops"] == result["rollouts"]


def test_demo_api_and_bounds():
    client = TestClient(app)
    params = {"match_id": 3857286, "team": "Qatar"}
    with patch("app.data.statsbomb.httpx.Client.get", side_effect=AssertionError("Demo must work offline")):
        data = client.request("GET", "/api/models/simulation", params=params).json()
    assert data["status"] == "ready" and data["rollouts"] == 1000
    assert data["training_starts"] > 0 and data["supported_zones"]
    assert data["entries"] + data["stops"] + data["unresolved"] == 1000
    for invalid in [{"start_col": 2}, {"start_row": 4}, {"start_col": 8, "start_row": 2}]:
        assert client.get("/api/models/simulation", params=params | invalid).status_code == 422
