"""Build read-only xPasses season files from OpenPlay Parquet or the 2026 World Cup CSV ZIP."""

import argparse
import csv
import gzip
import io
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
import pyarrow.parquet as pq

from app.data.archive import ARCHIVE_DIR
from app.data.schemas import CompetitionSeason, MatchSummaryInfo, Pass

COMPETITIONS = {
    "eng": (2, "Premier League", "England"),
    "ger": (9, "1. Bundesliga", "Germany"),
    "fra": (7, "Ligue 1", "France"),
    "esp": (11, "La Liga", "Spain"),
    "ucl": (16, "Champions League", "Europe"),
    "wc": (43, "FIFA World Cup", "International"),
}
SEASONS = {"2425": "2024/2025", "2526": "2025/2026", "2627": "2026/2027", "2026": "2026"}
PERIODS = {"FirstHalf": 1, "SecondHalf": 2, "FirstPeriodOfExtraTime": 3, "SecondPeriodOfExtraTime": 4,
           "ExtraTimeFirstHalf": 3, "ExtraTimeSecondHalf": 4}
RESTARTS = {"q_ThrowIn": "Throw-in", "q_CornerTaken": "Corner", "q_GoalKick": "Goal Kick",
            "q_FreekickTaken": "Free Kick", "q_KickOff": "Kick Off"}
STOPPAGE = {"End", "Foul", "OffsideGiven", "CornerAwarded", "SubstitutionOn", "SubstitutionOff"}


def flagged(value):
    return value is True or value in ("True", "true", 1)


def season_info(code, season):
    comp_id, name, country = COMPETITIONS[code]
    return CompetitionSeason(competition_id=comp_id, competition_name=name, country_name=country,
                             season_id=-int(season), season_name=SEASONS[season])


def records(frame):
    return frame.astype(object).where(frame.notna(), None).to_dict("records")


def normalize(events, info, jerseys):
    """Infer receivers only from the next identifiable touch by a different teammate."""
    passes = []
    previous = None
    last_team = last_period = None
    possession = sequence = 0
    duration = 90
    for event in events:
        period = PERIODS.get(event["period"])
        if not period:
            continue
        minute = int(event["expanded_minute"])
        duration = max(duration, minute)
        team, kind = event["team"], event["type"]
        if kind in STOPPAGE:
            previous = last_team = None
            continue
        is_pass = kind in ("Pass", "OffsidePass")
        if not (is_pass or flagged(event["is_touch"]) or kind in ("BallRecovery", "Interception")):
            continue
        restart = next((name for flag, name in RESTARTS.items() if flagged(event.get(flag))), None)
        player = event["player"]
        pid = int(float(event["player_id"])) if event["player_id"] is not None and event["player_id"] != "" else None
        second = int(float(event["second"] or 0))
        if last_team != team or last_period != period or restart:
            possession += 1
            sequence = 0
            previous = None
        if previous and pid and player and previous.player_id != pid:
            # Long gaps can span an unrecorded restart.
            elapsed = 60 * (minute - previous.minute) + second - previous.second
            if 0 <= elapsed <= 15:
                previous.recipient_id, previous.recipient = pid, player
        last_team, last_period, previous = team, period, None
        if not is_pass:
            continue
        if not player or not pid or any(event[k] in (None, "") for k in ("x", "y", "end_x", "end_y")):
            last_team = None
            continue
        complete = kind == "Pass" and event["outcome"] == "Successful"
        assist = flagged(event.get("q_IntentionalGoalAssist")) or flagged(event.get("q_Assist"))
        p = Pass(match_id=info.match_id, team=team, player=player, minute=minute, second=second,
                 x=round(float(event["x"]) * 1.2, 3), end_x=round(float(event["end_x"]) * 1.2, 3),
                 y=round((100 - float(event["y"])) * .8, 3), end_y=round((100 - float(event["end_y"])) * .8, 3),
                 outcome="Complete" if complete else "Incomplete", pass_type=restart or "Open Play",
                 possession_id=possession, sequence_index=sequence, player_id=pid, period=period,
                 jersey_number=jerseys.get(pid), is_assist=assist, is_key_pass=assist or flagged(event.get("q_KeyPass")))
        passes.append(p)
        sequence += 1
        if complete:
            previous = p
        else:
            last_team = None
    return passes, duration


WC_FIELDS = {"period_name": "period", "event": "type", "playerId": "player_id", "expandedMinute": "expanded_minute",
             "endX": "end_x", "endY": "end_y", "isTouch": "is_touch"}


def world_cup_matches(path, season):
    with ZipFile(path) as archive:
        for filename in sorted(archive.namelist()):
            if not filename.endswith("_events.csv"):
                continue
            with archive.open(filename) as src:
                rows = list(csv.DictReader(io.TextIOWrapper(src, encoding="utf-8-sig")))
            first = rows[0]
            teams = [first["home_team"], first["away_team"]]
            scores = {team: int(first[side + "_score"]) for side, team in zip(("home", "away"), teams)}
            starters, jerseys = {}, {}
            for row in rows:
                team = row["team"]
                if row["event"] == "FormationSet":
                    fields = [row["qual_" + k].split(",") for k in ("InvolvedPlayers", "JerseyNumber", "TeamPlayerFormation")]
                    starters[team] = []
                    for pid, shirt, slot in zip(*fields, strict=True):
                        jerseys[int(pid)] = int(shirt)
                        if int(slot) > 0:
                            starters[team].append(int(pid))
                # CSV header scores are at 90 minutes. Count extra-time goals, excluding shootouts.
                if row["event"] == "Goal" and row["period_value"] in ("3", "4"):
                    scoring_team = teams[1 - teams.index(team)] if flagged(row.get("qual_OwnGoal")) else team
                    scores[scoring_team] += 1
            info = MatchSummaryInfo(**season.model_dump(), match_id=-int(first["match_id"]), match_date=first["match_date"],
                                    home_team=teams[0], away_team=teams[1], home_score=scores[teams[0]], away_score=scores[teams[1]])
            def to_event(row):
                event = {col: row[col] for col in ("team", "player", "second", "x", "y", "outcome")}
                event.update({dest: row[src] for src, dest in WC_FIELDS.items()})
                for flag in (*RESTARTS, "q_KeyPass", "q_Assist", "q_IntentionalGoalAssist"):
                    event[flag] = row.get(flag.replace("q_", "qual_"))
                return event
            passes, duration = normalize(map(to_event, rows), info, jerseys)
            yield info, starters, duration, passes


def parquet_matches(folder, code, key, season):
    filters = [("comp", "=", code), ("season", "=", key)]
    matches = pd.read_parquet(folder / "matches.parquet", filters=filters)
    squads = pd.read_parquet(folder / "lineups.parquet", filters=filters).groupby("match_id")
    file = folder / f"events_{code}_{key}.parquet"
    columns = ["match_id", "period", "type", "player_id", "expanded_minute", "end_x", "end_y", "is_touch",
               "team", "player", "second", "x", "y", "outcome"]
    flags = [*RESTARTS, "q_KeyPass", "q_Assist", "q_IntentionalGoalAssist"]
    columns += [flag for flag in flags if flag in pq.read_schema(file).names]
    events = pd.read_parquet(file, columns=columns).groupby("match_id", sort=False)
    for row in records(matches):
        mid = row["match_id"]
        squad = squads.get_group(mid)
        starters = {team: group.player_id.astype(int).tolist() for team, group in squad[squad.is_starter].groupby("team", observed=True)}
        jerseys = dict(zip(squad.player_id, squad.shirt_no.astype(object).where(squad.shirt_no.notna(), None)))
        info = MatchSummaryInfo(**season.model_dump(), match_id=-mid, match_date=str(row["date"])[:10],
                                kick_off=str(row["kickoff"]) if row["kickoff"] else None, stadium_name=row["venue"],
                                home_team=row["home_team"], away_team=row["away_team"],
                                home_score=row["home_score"], away_score=row["away_score"])
        passes, duration = normalize(records(events.get_group(mid)), info, jerseys)
        yield info, starters, duration, passes


def write_season(directory, season, fixtures, sources):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{season.competition_id}_{-season.season_id}.sqlite3"
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as tmp:
        temp = Path(tmp.name)
    count = 0
    try:
        with closing(sqlite3.connect(temp)) as db:
            db.execute("CREATE TABLE season (info TEXT)")
            db.execute("INSERT INTO season VALUES (?)", (json.dumps({**season.model_dump(), "sources": sources}),))
            db.execute("CREATE TABLE matches (id INTEGER PRIMARY KEY, info TEXT, starters TEXT, duration INTEGER, passes BLOB)")
            for info, starters, duration, passes in fixtures:
                if not passes or set(starters) != {info.home_team, info.away_team}:
                    raise ValueError(f"Missing passes or teams in {info.match_id}")
                if any(len(set(ids)) != 11 for ids in starters.values()):
                    raise ValueError(f"Incomplete starting XI in {info.match_id}")
                columns = {k: [getattr(p, k) for p in passes] for k in Pass.model_fields if k != "match_id"}
                blob = gzip.compress(json.dumps(columns, ensure_ascii=False, separators=(",", ":")).encode(),
                                     compresslevel=6, mtime=0)
                db.execute("INSERT INTO matches VALUES (?, ?, ?, ?, ?)",
                           (info.match_id, info.model_dump_json(), json.dumps(starters), duration, blob))
                count += 1
            if not count:
                raise ValueError(f"No matches found for {season.competition_name} {season.season_name}")
            db.commit()
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    print(f"{season.competition_name} {season.season_name}: {count} matches")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="World Cup CSV ZIP or directory containing OpenPlay release files")
    parser.add_argument("--output", type=Path, default=ARCHIVE_DIR)
    args = parser.parse_args()
    if args.source.is_file():
        season = season_info("wc", "2026")
        write_season(args.output, season, world_cup_matches(args.source, season), {
            "Noah Bair’s World Cup archive": "https://github.com/nlbair/wc2026-events",
            "WhoScored": "https://www.whoscored.com/",
        })
    else:
        available = [(c, s) for c in COMPETITIONS if c != "wc" for s in ("2425", "2526", "2627")
                     if (args.source / f"events_{c}_{s}.parquet").is_file()]
        if not available:
            parser.error("No requested club-season event files found in the source directory")
        for code, key in available:
            season = season_info(code, key)
            write_season(args.output, season, parquet_matches(args.source, code, key, season),
                         {"OpenPlay (Noah Bair)": "https://github.com/nlbair/openplay"})
