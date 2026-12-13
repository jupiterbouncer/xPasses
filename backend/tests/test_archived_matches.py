from fastapi.testclient import TestClient

from app.main import app


def test_world_cup_picker_network_and_sources():
    client = TestClient(app)
    competitions = client.get("/api/competitions").json()
    world_cup = next(c for c in competitions if c["competition_name"] == "FIFA World Cup")
    season = next(s for s in world_cup["seasons"] if s["season_name"] == "2026")
    matches = client.get("/api/matches", params={"competition_id": world_cup["competition_id"],
                                                "season_id": season["season_id"]}).json()
    assert len(matches) == 104
    final = matches[0]
    assert (final["home_team"], final["home_score"], final["away_score"], final["away_team"]) == ("Spain", 1, 0, "Argentina")
    path = f"/api/matches/{final['match_id']}"
    assert "https://github.com/nlbair/wc2026-events" in client.get(path + "/teams").json()["sources"].values()
    for team in ("Spain", "Argentina"):
        params = {"team": team, "end_min": 150}
        xi = client.get(path + "/network", params={**params, "include_subs": False}).json()
        squad = client.get(path + "/network", params={**params, "include_subs": True}).json()
        assert xi["starters_only"] and len(xi["nodes"]) == 11 and xi["edges"]
        assert len(squad["nodes"]) > 11


def test_club_season_source_follows_match():
    client = TestClient(app)
    for competition, publisher in [(2, "RShiri match reports"), (9, "Footy Analysis"), (7, "Footy Analysis"),
                                   (11, "RShiri match reports"), (16, "RShiri match reports")]:
        match = client.get("/api/matches", params={"competition_id": competition, "season_id": -2526}).json()[0]
        path = f"/api/matches/{match['match_id']}"
        assert publisher in client.get(path + "/teams").json()["sources"]
        network = client.get(path + "/network", params={"team": match["home_team"], "include_subs": False}).json()
        assert network["starters_only"] and network["edges"]
    demo = client.get("/api/matches/3857286/teams").json()
    assert "StatsBomb Open Data" in demo["sources"]
