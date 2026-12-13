"""Import 2025/26 French and German event CSVs with openfootball's fixture catalog."""

import argparse
import ast
import csv
import json
from pathlib import Path

from app.data.archive import ARCHIVE_DIR
from app.data.schemas import MatchSummaryInfo
from import_openplay import RESTARTS, normalize, season_info, write_season

# Exact correspondences between the fixture publisher and the event publisher.
TEAM_NAMES = {
    "AJ Auxerre": "Auxerre", "Angers SCO": "Angers", "AS Monaco FC": "Monaco", "FC Lorient": "Lorient",
    "FC Metz": "Metz", "FC Nantes": "Nantes", "Le Havre AC": "Le Havre", "Lille OSC": "Lille",
    "OGC Nice": "Nice", "Olympique de Marseille": "Marseille", "Olympique Lyonnais": "Lyon",
    "Paris FC": "Paris FC", "Paris Saint-Germain FC": "PSG", "Racing Club de Lens": "Lens",
    "RC Strasbourg Alsace": "Strasbourg", "Stade Brestois 29": "Brest", "Stade Rennais FC 1901": "Rennes",
    "Toulouse FC": "Toulouse", "1. FC Heidenheim 1846": "FC Heidenheim", "1. FC Köln": "FC Koln",
    "1. FC Union Berlin": "Union Berlin", "1. FSV Mainz 05": "Mainz", "Bayer 04 Leverkusen": "Leverkusen",
    "Borussia Dortmund": "Borussia Dortmund", "Borussia Mönchengladbach": "Borussia M.Gladbach",
    "Eintracht Frankfurt": "Eintracht Frankfurt", "FC Augsburg": "Augsburg", "FC Bayern München": "Bayern",
    "FC St. Pauli 1910": "St. Pauli", "Hamburger SV": "Hamburg", "RB Leipzig": "RBL",
    "SC Freiburg": "Freiburg", "SV Werder Bremen": "Werder Bremen", "TSG 1899 Hoffenheim": "Hoffenheim",
    "VfB Stuttgart": "Stuttgart", "VfL Wolfsburg": "Wolfsburg",
}

# These legs had identical half-time and full-time scorelines in both meetings.
# Dates were verified against the teams, corners and shots in ESPN's match reports.
VERIFIED_DATES = {
    "1910602": "2025-08-24", "1910606": "2025-08-31", "1910616": "2025-09-12", "1910784": "2025-12-06",
    "1910808": "2026-01-17", "1910822": "2026-01-24", "1910825": "2026-01-31", "1910864": "2026-04-17",
    "1911279": "2025-08-24", "1911348": "2025-09-14", "1911353": "2025-11-02", "1911374": "2025-09-28",
    "1911447": "2026-02-01", "1911471": "2026-02-22", "1911538": "2026-05-13", "1911577": "2026-05-10",
}


def published_fixtures(files, schedule, season):
    games = json.loads(schedule.read_text(encoding="utf-8-sig"))["matches"]
    by_opponents = {}
    for game in games:
        if "score" not in game:
            continue
        if isinstance(game["score"], list):
            game["score"] = {"ft": game["score"]}
        home, away = TEAM_NAMES[game["team1"]], TEAM_NAMES[game["team2"]]
        by_opponents.setdefault(frozenset((home, away)), []).append((home, away, game))
    used = set()
    for path in sorted(files.glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        if not any(row["type"] == "Pass" for row in rows):
            continue
        starters, jerseys = {}, {}
        for row in rows:
            if row["type"] == "FormationSet":
                q = {q["type"]["displayName"]: q.get("value") for q in ast.literal_eval(row["qualifiers"])}
                fields = [q[k].split(",") for k in ("InvolvedPlayers", "JerseyNumber", "TeamPlayerFormation")]
                starters[row["team"]] = []
                for pid, num, slot in zip(*fields, strict=True):
                    jerseys[int(pid)] = int(num)
                    if int(slot) > 0:
                        starters[row["team"]].append(int(pid))
        goals = dict.fromkeys(starters, 0)
        halftime = goals.copy()
        for row in rows:
            if row["type"] == "Goal":
                team = row["team"]
                if "'OwnGoal'" in row["qualifiers"]:
                    team, = goals.keys() - {team}
                goals[team] += 1
                if row["period"] == "FirstHalf":
                    halftime[team] += 1
        # Scores are team-relative in the events and home-relative in the fixture list.
        candidates = [(h, a, g) for h, a, g in by_opponents.get(frozenset(starters), [])
                      if g["score"]["ft"] == [goals[h], goals[a]]
                      and g["score"].get("ht", [halftime[h], halftime[a]]) == [halftime[h], halftime[a]]]
        if len(candidates) > 1:
            candidates = [(h, a, g) for h, a, g in candidates if g["date"] == VERIFIED_DATES.get(path.stem)]
        if len(candidates) != 1:
            print(f"Skipping {path.stem}: no unique verified fixture")
            continue
        home, away, game = candidates[0]
        if (home, away) in used:
            raise ValueError(f"Duplicate fixture for {home} and {away}")
        used.add((home, away))
        info = MatchSummaryInfo(**season.model_dump(), match_id=-int(path.stem), match_date=game["date"],
                                kick_off=game.get("time"), home_team=home, away_team=away,
                                home_score=goals[home], away_score=goals[away])
        for row in rows:
            row["outcome"] = row["outcome_type"]
            for flag in (*RESTARTS, "q_Assist", "q_KeyPass", "q_IntentionalGoalAssist"):
                row[flag] = f"'{flag[2:]}'" in row["qualifiers"]
        passes, duration = normalize(rows, info, jerseys)
        yield info, starters, duration, passes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("league_games", type=Path)
    parser.add_argument("fixture_dir", type=Path)
    parser.add_argument("--output", type=Path, default=ARCHIVE_DIR)
    args = parser.parse_args()
    for code, folder, fixture in (("ger", "GER-Bundesliga_2025", "de.1"), ("fra", "FRA-Ligue_1_2025", "fr.1")):
        season = season_info(code, "2526")
        matches = published_fixtures(args.league_games / folder, args.fixture_dir / f"{fixture}.json", season)
        write_season(args.output, season, matches, {
            "Footy Analysis": "https://github.com/caffeine1005/footy_analysis",
            "WhoScored": "https://www.whoscored.com/", "openfootball fixtures": "https://github.com/openfootball/football.json",
            "ESPN fixture checks": f"https://www.espn.com/soccer/scoreboard/_/league/{code}.1",
        })
