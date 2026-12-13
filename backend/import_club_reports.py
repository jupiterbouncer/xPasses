"""Import published RSoccer match details from a local XEPL, XLALIGA or XUCL checkout."""

import argparse
import json
from pathlib import Path

from app.data.archive import ARCHIVE_DIR
from app.data.schemas import MatchSummaryInfo, Pass
from import_openplay import season_info, write_season

REPORTS = {"XEPL": ("eng", "epl"), "XLALIGA": ("esp", "laliga"), "XUCL": ("ucl", "ucl")}


def read_report(path):
    # Parse the assigned JSON as data. The source file is never executed.
    text = path.read_text(encoding="utf-8-sig").strip()
    prefix, _, payload = text.partition("=")
    if prefix.strip() != "window.MATCH_DETAIL":
        raise ValueError(f"Unexpected match report format in {path}")
    return json.loads(payload.rstrip(";"))


def report_match(report, info):
    rosters, starters = {}, {}
    for side, team in (("home", info.home_team), ("away", info.away_team)):
        squad = report["lineups"][side]
        roster = {}
        for player in [*squad["starters"], *squad["subs"]]:
            # IDs are local to the match. Names in the passes use the same upstream lookup.
            pid = (1000 if side == "away" else 0) + len(roster) + 1
            roster[player["name"]] = (pid, player["num"])
        starters[team] = [roster[player["name"]][0] for player in squad["starters"]]
        rosters[side] = roster

    passes = []
    possession = sequence = 0
    last_side = None
    last_time = -1
    period = 1
    for row in report["passes"]:
        side, player = row["team"], row["player"]
        if not player:
            last_side = None
            continue
        minute, second = int(row["min"]), int(row["sec"] or 0)
        time = minute * 60 + second
        # The report retains the regulation clock, including first-half stoppage time.
        if time < last_time and minute in (45, 90, 105):
            period = {45: 2, 90: 3, 105: 4}[minute]
        kickoff = abs(row["x"] - 50) <= 0.5 and abs(row["y"] - 50) <= 0.5
        if kickoff and minute in (45, 90, 105):
            period = max(period, {45: 2, 90: 3, 105: 4}[minute])
        if last_side != side or time < last_time or time - last_time > 30 or kickoff and minute in (0, 45, 90, 105):
            possession += 1
            sequence = 0
        roster = rosters[side]
        pid, jersey = roster.get(player, (None, None))
        receiver = row.get("recv") if row["ok"] else None
        if receiver == player:
            receiver = None
        passes.append(Pass(
            match_id=info.match_id, team=info.home_team if side == "home" else info.away_team,
            player=player, player_id=pid, jersey_number=jersey, recipient=receiver,
            recipient_id=roster.get(receiver, (None, None))[0], minute=minute, second=second, period=period,
            x=round(row["x"] * 1.2, 3), y=round((100 - row["y"]) * .8, 3),
            end_x=round(row["ex"] * 1.2, 3), end_y=round((100 - row["ey"]) * .8, 3),
            outcome="Complete" if row["ok"] else "Incomplete", pass_type="Unspecified",
            possession_id=possession, sequence_index=sequence, is_key_pass=bool(row["key"] or row["assist"]),
            is_assist=bool(row["assist"]),
        ))
        last_side = side if row["ok"] else None
        last_time = time
        sequence += 1
    return info, starters, max(90, report["maxMin"], max(p.minute for p in passes)), passes


def fixtures(root, league, season, schedule):
    for match in json.loads(schedule.read_text(encoding="utf-8-sig"))["matches"]:
        match_id = int(match["fotmob_id"])
        path = root / f"{league}_dashboard" / "matches_detail" / f"{match_id}.js"
        if not path.is_file():
            continue
        report = read_report(path)
        lineups = report.get("lineups") or {}
        if not report.get("passes") or any(len(lineups.get(s, {}).get("starters", [])) != 11 for s in ("home", "away")):
            continue
        info = MatchSummaryInfo(
            **season.model_dump(), match_id=-(100_000_000 + match_id), match_date=report["date"],
            kick_off=match.get("kickoff_utc"), stadium_name=report.get("venue") or None,
            home_team=report["home"]["name"], away_team=report["away"]["name"],
            home_score=report["home"]["score"], away_score=report["away"]["score"],
        )
        yield report_match(report, info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--output", type=Path, default=ARCHIVE_DIR)
    args = parser.parse_args()
    code, league = REPORTS[args.checkout.name]
    for year in (2024, 2025, 2026):
        end = str(year + 1)[-2:]
        season = season_info(code, str(year)[-2:] + end)
        schedule = args.checkout / league / "schedules" / f"SCHEDULE_{year}-{end}.json"
        write_season(args.output, season, fixtures(args.checkout, league, season, schedule), {
            "RShiri match reports": f"https://github.com/RShiri/{args.checkout.name}",
            "WhoScored": "https://www.whoscored.com/", "FotMob": "https://www.fotmob.com/",
        })
