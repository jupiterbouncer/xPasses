"""Unit tests for minute window filtering including stoppage & extra time, plus API placeholders."""

import pytest
from fastapi.testclient import TestClient

from app.data.schemas import Pass
from app.features.progressive import filter_passes
from app.main import app


def _pass_at(minute: int, team: str = "Alpha") -> Pass:
    return Pass(
        match_id=42,
        team=team,
        player="Player 1",
        recipient="Player 2",
        minute=minute,
        second=10,
        x=50.0,
        y=40.0,
        end_x=65.0,
        end_y=40.0,
        outcome="Complete",
        pass_type="Open Play",
        possession_id=minute + 1,
        sequence_index=0,
    )


def test_minute_filtering_supports_stoppage_and_extra_time() -> None:
    passes = [
        _pass_at(0),
        _pass_at(45),
        _pass_at(46),
        _pass_at(90),
        _pass_at(93),   # 90+3 stoppage time
        _pass_at(118),  # extra time
        _pass_at(50, team="Beta"),
    ]

    first_half = filter_passes(passes, team="Alpha", start_min=0, end_min=45)
    assert [p.minute for p in first_half] == [0, 45]

    second_half_and_et = filter_passes(passes, team="Alpha", start_min=46, end_min=120)
    assert [p.minute for p in second_half_and_et] == [46, 90, 93, 118]

    stoppage_only = filter_passes(passes, team="Alpha", start_min=90, end_min=95)
    assert [p.minute for p in stoppage_only] == [90, 93]


def test_minute_filter_rejects_inverted_range() -> None:
    with pytest.raises(ValueError):
        filter_passes([_pass_at(10)], team="Alpha", start_min=60, end_min=30)


def test_future_model_routes_return_501() -> None:
    client = TestClient(app)
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    for name in ("sequence_clustering", "possession_value", "simulation"):
        res = client.get(f"/api/models/{name}")
        assert res.status_code == 501
        body = res.json()
        assert body["model"] == name
        assert body["status"] == "not_implemented"

    unknown = client.get("/api/models/nonexistent")
    assert unknown.status_code == 404
