from unittest.mock import patch

from fastapi.testclient import TestClient

from app.data.cache import write_json
from app.data.statsbomb import get_network_lineup
from app.main import app


def test_demo_starting_xi_and_substitutes():
    client = TestClient(app)
    params = {"team": "Qatar", "min_edge": 1}
    path = "/api/matches/3857286/network"
    with patch("app.data.statsbomb.httpx.Client.get", side_effect=AssertionError("Demo must work offline")):
        xi = client.request("GET", path, params={**params, "include_subs": "false"}).json()
        all_players = client.request("GET", path, params=params).json()
    names = {node["player"] for node in xi["nodes"]}
    assert xi["starters_only"] and len(names) == 11
    assert not all_players["starters_only"]
    assert names < {node["player"] for node in all_players["nodes"]}
    assert xi["filtered_pass_count"] < all_players["filtered_pass_count"]
    assert all(edge["source"] in names and edge["target"] in names for edge in xi["edges"])


def test_legacy_events_and_messi_label(tmp_path):
    name = "Lionel Andrés Messi Cuccittini"
    write_json(tmp_path / "lineups/1.json", [
        {"team_name": "Argentina", "lineup": [{"player_id": 5503, "player_name": name}]}
    ])
    ids = [5503, *range(10)]
    write_json(tmp_path / "events/1.json", [{
        "type": {"name": "Starting XI"}, "team": {"name": "Argentina"},
        "tactics": {"lineup": [{"player": {"id": pid}} for pid in ids]},
    }])
    starters, names = get_network_lineup(1, "Argentina", tmp_path)
    assert starters == set(ids)
    assert names[name] == "Messi"
