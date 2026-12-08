from fastapi.testclient import TestClient

from app.api import routes_models
from app.api.schemas import PossessionValueResponse, SequenceClusteringResponse
from app.main import app
from tests.test_sequence_clustering import chain


def test_model_routes_filter_team_and_minutes(monkeypatch):
    passes = chain(1, 40, 5)
    other_team = [p.model_copy(update={"team": "B"}) for p in passes]
    monkeypatch.setattr(routes_models, "get_match_passes_and_meta", lambda _: (passes + other_team, {}))
    client = TestClient(app)
    params = dict(match_id=1, team="a", start_min=5, end_min=5)
    xt = client.get("/api/models/possession_value", params=params)
    assert xt.status_code == 200
    result = PossessionValueResponse.model_validate(xt.json())
    assert result.team == "A"
    assert sum(p.passes for p in result.player_xt) == 3
    assert len(result.xt_surface) == 8 and all(len(row) == 12 for row in result.xt_surface)
    styles = client.get("/api/models/sequence_clustering", params=params)
    assert styles.status_code == 200
    assert SequenceClusteringResponse.model_validate(styles.json()).total_sequences == 1
    for name in ("sequence_clustering", "possession_value"):
        path = f"/api/models/{name}"
        assert client.get(path, params=dict(params, team="Other")).status_code == 404
        assert client.get(path, params=dict(params, start_min=6)).status_code == 400
        empty = client.get(path, params=dict(params, end_min=20, start_min=20)).json()
        assert empty.get("clusters", empty.get("player_xt")) == []
    assert client.get("/api/models/simulation").status_code == 501
