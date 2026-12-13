"""StatsBomb Open Data loader, local file cache, and Pass schema normalizer."""

from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Any, Optional

import httpx
import pandas as pd

from app.data import archive
from app.config import CACHE_DIR, DEMO_DIR, PITCH_LENGTH, PITCH_WIDTH, STATSBOMB_BASE_URL
from app.data.cache import read_json, read_parquet, write_json, write_parquet
from app.data.schemas import (
    CompetitionSeason,
    MatchSummaryInfo,
    Pass,
    PossessionAction,
    TeamRosterSummary,
)


class StatsBombClientError(RuntimeError):
    """Raised when StatsBomb Open Data cannot be fetched or parsed."""


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, float(value)))


def _read_path(path: Path, cache_dir: Path) -> Path:
    if cache_dir == CACHE_DIR and not path.exists():
        return DEMO_DIR / path.relative_to(cache_dir)
    return path


def _fetch_json(relative_path: str, cache_dir: Path = CACHE_DIR) -> Any:
    """Fetch JSON from local cache or StatsBomb Open Data GitHub repo."""
    cache_path = cache_dir / relative_path
    cached = read_json(_read_path(cache_path, cache_dir))
    if cached is not None:
        return cached

    url = f"{STATSBOMB_BASE_URL}/{relative_path.lstrip('/')}"
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.get(
                url,
                headers={"User-Agent": "xPasses-Phase1/0.1 (StatsBomb Open Data)"},
            )
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPStatusError as exc:
        raise StatsBombClientError(
            f"StatsBomb data not found for '{relative_path}' (HTTP {exc.response.status_code})."
        ) from exc
    except (httpx.RequestError, ValueError) as exc:
        raise StatsBombClientError(
            f"Failed to download StatsBomb data for '{relative_path}': {exc}"
        ) from exc

    write_json(cache_path, payload)
    return payload


def get_competitions(cache_dir: Path = CACHE_DIR) -> list[CompetitionSeason]:
    """Return available competition-seasons from StatsBomb Open Data."""
    raw = _fetch_json("competitions.json", cache_dir=cache_dir)
    items: list[CompetitionSeason] = list(archive.catalog()[0])
    for row in raw:
        items.append(
            CompetitionSeason(
                competition_id=int(row["competition_id"]),
                season_id=int(row["season_id"]),
                competition_name=str(row["competition_name"]),
                country_name=str(row.get("country_name") or "International"),
                season_name=str(row["season_name"]),
                competition_gender=str(row.get("competition_gender") or "male"),
            )
        )
    # Sort alphabetically by competition, newest seasons first where names sort descending.
    items.sort(key=lambda c: (c.competition_name.lower(), c.season_name), reverse=False)
    return items


def get_matches(
    competition_id: int,
    season_id: int,
    cache_dir: Path = CACHE_DIR,
) -> list[MatchSummaryInfo]:
    """Return matches for a given competition and season, caching match summaries."""
    if season_id < 0:
        return archive.catalog()[1].get((competition_id, season_id), [])
    raw = _fetch_json(f"matches/{competition_id}/{season_id}.json", cache_dir=cache_dir)
    matches: list[MatchSummaryInfo] = []
    for row in raw:
        match_id = int(row["match_id"])
        home_team = str(row["home_team"]["home_team_name"])
        away_team = str(row["away_team"]["away_team_name"])
        comp_name = str(row["competition"]["competition_name"])
        season_name = str(row["season"]["season_name"])
        home_score = int(row.get("home_score") or 0)
        away_score = int(row.get("away_score") or 0)
        stadium = row.get("stadium")
        stadium_name = str(stadium["name"]) if isinstance(stadium, dict) and stadium.get("name") else None

        info = MatchSummaryInfo(
            match_id=match_id,
            match_date=str(row.get("match_date") or ""),
            kick_off=row.get("kick_off"),
            competition_id=competition_id,
            season_id=season_id,
            competition_name=comp_name,
            season_name=season_name,
            home_team=home_team,
            away_team=away_team,
            home_score=home_score,
            away_score=away_score,
            stadium_name=stadium_name,
        )
        matches.append(info)
        # Index match metadata individually for fast cold lookups on /matches/{id}/teams.
        index_path = cache_dir / "match_index" / f"{match_id}.json"
        if not _read_path(index_path, cache_dir).exists():
            write_json(index_path, info.model_dump())

    matches.sort(key=lambda m: (m.match_date, m.match_id))
    return matches


@lru_cache(maxsize=16)
def get_network_lineup(match_id: int, team: str, cache_dir: Path = CACHE_DIR) -> tuple[set[int], dict[str, str]]:
    """Look up kickoff players and familiar names without changing pass identities."""
    if match_id < 0:
        return set(archive.load_match(match_id)[2].get(team, [])), {}
    try:
        squads = _fetch_json(f"lineups/{match_id}.json", cache_dir)
    except StatsBombClientError:
        squads = []
    starters = set()
    names = {}
    for squad in squads:
        if squad["team_name"] != team:
            continue
        for player in squad["lineup"]:
            full = player["player_name"]
            nickname = player.get("player_nickname")
            if player["player_id"] == 5503:  # Lionel Andrés Messi Cuccittini
                names[full] = "Messi"
            elif nickname and nickname != full:
                names[full] = nickname
            if any(pos.get("start_reason") == "Starting XI" for pos in player.get("positions", [])):
                starters.add(player["player_id"])
    if len(starters) != 11:
        # Older lineup files may lack position history. The event feed records kickoff.
        starters.clear()
        events = read_json(_read_path(cache_dir / "events" / f"{match_id}.json", cache_dir)) or []
        for event in events:
            if event["type"]["name"] == "Starting XI" and event["team"]["name"] == team:
                starters.update(slot["player"]["id"] for slot in event["tactics"]["lineup"])
                break
    return starters, names


def _build_jersey_lookup(match_id: int, cache_dir: Path) -> dict[int, int]:
    """Fetch lineups and map player_id -> jersey_number."""
    lookup: dict[int, int] = {}
    try:
        lineups = _fetch_json(f"lineups/{match_id}.json", cache_dir=cache_dir)
    except StatsBombClientError:
        return lookup

    for team_entry in lineups:
        for player in team_entry.get("lineup", []):
            pid = player.get("player_id")
            jersey = player.get("jersey_number")
            if pid is not None and jersey is not None:
                lookup[int(pid)] = int(jersey)
    return lookup


def normalize_events_to_passes(
    match_id: int,
    events: list[dict[str, Any]],
    jersey_lookup: Optional[dict[int, int]] = None,
) -> tuple[list[Pass], dict[str, Any]]:
    """Normalize raw StatsBomb event JSON objects into Pass models and match metadata.

    Handles missing recipients/outcomes, clamps coordinates to [0, 120] x [0, 80],
    assigns per-possession sequence indices, and extracts team names & max minute.
    """
    jersey_map = dict(jersey_lookup or {})
    starting_teams: list[str] = []
    possession_counters: dict[int, int] = defaultdict(int)
    passes: list[Pass] = []
    max_minute = 90

    for event in events:
        ev_type = (event.get("type") or {}).get("name")
        ev_minute = int(event.get("minute") or 0)
        if ev_minute > max_minute:
            max_minute = ev_minute

        if ev_type == "Starting XI":
            team_name = (event.get("team") or {}).get("name")
            if team_name and team_name not in starting_teams:
                starting_teams.append(str(team_name))
            tactics = event.get("tactics") or {}
            for slot in tactics.get("lineup", []):
                p_info = slot.get("player") or {}
                pid = p_info.get("id")
                jersey = slot.get("jersey_number")
                if pid is not None and jersey is not None and int(pid) not in jersey_map:
                    jersey_map[int(pid)] = int(jersey)
            continue

        if ev_type != "Pass":
            continue

        location = event.get("location")
        pass_obj = event.get("pass") or {}
        end_location = pass_obj.get("end_location")
        player_info = event.get("player") or {}
        team_info = event.get("team") or {}
        if not location or not end_location or not player_info.get("name") or not team_info.get("name"):
            continue

        possession_id = int(event.get("possession") or 0)
        seq_idx = possession_counters[possession_id]
        possession_counters[possession_id] += 1

        player_id = int(player_info["id"]) if player_info.get("id") is not None else None
        recipient_info = pass_obj.get("recipient") or {}
        recipient_name = str(recipient_info["name"]) if recipient_info.get("name") else None
        recipient_id = (
            int(recipient_info["id"]) if recipient_info.get("id") is not None else None
        )

        # In StatsBomb JSON, absence of pass.outcome means the pass was completed.
        outcome_obj = pass_obj.get("outcome")
        outcome = str(outcome_obj["name"]) if isinstance(outcome_obj, dict) and outcome_obj.get("name") else "Complete"

        pass_type_obj = pass_obj.get("type")
        pass_type = (
            str(pass_type_obj["name"])
            if isinstance(pass_type_obj, dict) and pass_type_obj.get("name")
            else "Open Play"
        )

        is_assist = bool(pass_obj.get("goal_assist", False))
        is_key_pass = bool(pass_obj.get("shot_assist", False) or is_assist)

        x = _clamp(float(location[0]), 0.0, PITCH_LENGTH)
        y = _clamp(float(location[1]), 0.0, PITCH_WIDTH)
        end_x = _clamp(float(end_location[0]), 0.0, PITCH_LENGTH)
        end_y = _clamp(float(end_location[1]), 0.0, PITCH_WIDTH)

        minute = max(0, int(event.get("minute") or 0))
        second = max(0, min(59, int(event.get("second") or 0)))
        period = int(event.get("period") or 1)

        jersey_number = jersey_map.get(player_id) if player_id is not None else None

        passes.append(
            Pass(
                match_id=match_id,
                team=str(team_info["name"]),
                player=str(player_info["name"]),
                recipient=recipient_name,
                minute=minute,
                second=second,
                x=x,
                y=y,
                end_x=end_x,
                end_y=end_y,
                outcome=outcome,
                pass_type=pass_type,
                possession_id=possession_id,
                sequence_index=seq_idx,
                player_id=player_id,
                recipient_id=recipient_id,
                jersey_number=jersey_number,
                period=period,
                is_key_pass=is_key_pass,
                is_assist=is_assist,
            )
        )

    meta = {
        "match_id": match_id,
        "teams": starting_teams,
        "max_minute": max_minute,
        "total_passes": len(passes),
    }
    return passes, meta


def get_match_actions(match_id: int, cache_dir: Path = CACHE_DIR) -> list[PossessionAction]:
    path = cache_dir / "processed" / f"{match_id}_actions.parquet"
    cached = read_parquet(path)
    if cached is not None:
        return [PossessionAction(**row) for row in cached.astype(object).where(cached.notna(), None).to_dict("records")]

    actions = []
    counters: dict[int, int] = defaultdict(int)
    for event in _fetch_json(f"events/{match_id}.json", cache_dir):
        kind = event["type"]["name"]
        if kind not in ("Pass", "Carry", "Shot"):
            continue
        detail = event.get(kind.lower(), {})
        start, end = event.get("location"), detail.get("end_location")
        if not start or not end or not event.get("player") or not event.get("team"):
            continue
        possession = event["possession"]
        outcome = detail.get("outcome", {}).get("name", "Complete")
        actions.append(PossessionAction(
            match_id=match_id, team=event["team"]["name"], player=event["player"]["name"],
            player_id=event["player"].get("id"), minute=event["minute"], second=event["second"],
            period=event["period"], possession_id=possession, sequence_index=counters[possession],
            action_type=kind, x=_clamp(start[0], 0, PITCH_LENGTH), y=_clamp(start[1], 0, PITCH_WIDTH),
            end_x=_clamp(end[0], 0, PITCH_LENGTH), end_y=_clamp(end[1], 0, PITCH_WIDTH),
            outcome=outcome, is_goal=kind == "Shot" and outcome == "Goal",
            statsbomb_xg=detail.get("statsbomb_xg"),
        ))
        counters[possession] += 1
    write_parquet(path, pd.DataFrame([action.model_dump() for action in actions]))
    return actions


def get_competition_actions(competition_id: int, season_id: int, max_matches: int = 30,
                            cache_dir: Path = CACHE_DIR) -> list[PossessionAction]:
    matches = get_matches(competition_id, season_id, cache_dir)
    return [action for match in matches[:max_matches] for action in get_match_actions(match.match_id, cache_dir)]


def _passes_to_dataframe(passes: list[Pass]) -> pd.DataFrame:
    records = [p.model_dump() for p in passes]
    df = pd.DataFrame(records)
    if not df.empty:
        # Ensure nullable integer columns survive Parquet round-trips cleanly.
        for col in ("player_id", "recipient_id", "jersey_number"):
            df[col] = df[col].astype("Int64")
    return df


def _dataframe_to_passes(df: pd.DataFrame) -> list[Pass]:
    if df.empty:
        return []
    passes: list[Pass] = []
    for row in df.to_dict(orient="records"):
        for opt_int in ("player_id", "recipient_id", "jersey_number"):
            val = row.get(opt_int)
            row[opt_int] = None if pd.isna(val) else int(val)
        if pd.isna(row.get("recipient")):
            row["recipient"] = None
        passes.append(Pass(**row))
    return passes


def get_match_passes_and_meta(
    match_id: int,
    cache_dir: Path = CACHE_DIR,
) -> tuple[list[Pass], dict[str, Any]]:
    """Load normalized passes and metadata for a match, using Parquet cache when available."""
    if match_id < 0:
        if match_id not in archive.catalog()[2]:
            raise StatsBombClientError(f"Unknown archive match {match_id}.")
        passes, meta, _ = archive.load_match(match_id)
        return passes, meta
    return _load_match_passes(match_id, cache_dir)


@lru_cache(maxsize=12)
def _load_match_passes(match_id: int, cache_dir: Path) -> tuple[list[Pass], dict[str, Any]]:
    parquet_path = cache_dir / "processed" / f"{match_id}_passes.parquet"
    meta_path = cache_dir / "processed" / f"{match_id}_meta.json"

    cached_df = read_parquet(_read_path(parquet_path, cache_dir))
    cached_meta = read_json(_read_path(meta_path, cache_dir))
    if cached_df is not None and cached_meta is not None:
        return _dataframe_to_passes(cached_df), cached_meta

    events = _fetch_json(f"events/{match_id}.json", cache_dir=cache_dir)
    jersey_lookup = _build_jersey_lookup(match_id, cache_dir=cache_dir)
    passes, meta = normalize_events_to_passes(match_id, events, jersey_lookup=jersey_lookup)

    # Enrich teams from match_index if available so home/away ordering is guaranteed.
    match_index = read_json(_read_path(cache_dir / "match_index" / f"{match_id}.json", cache_dir))
    if isinstance(match_index, dict):
        meta["home_team"] = match_index.get("home_team")
        meta["away_team"] = match_index.get("away_team")
        meta["home_score"] = match_index.get("home_score")
        meta["away_score"] = match_index.get("away_score")
        meta["competition_name"] = match_index.get("competition_name")
        meta["season_name"] = match_index.get("season_name")
        meta["match_date"] = match_index.get("match_date")
    elif len(meta.get("teams", [])) >= 2:
        meta["home_team"] = meta["teams"][0]
        meta["away_team"] = meta["teams"][1]

    df = _passes_to_dataframe(passes)
    write_parquet(parquet_path, df)
    write_json(meta_path, meta)
    return passes, meta


def get_match_teams(
    match_id: int,
    cache_dir: Path = CACHE_DIR,
) -> tuple[list[TeamRosterSummary], dict[str, Any]]:
    """Return home and away team summaries plus match context for a match ID."""
    passes, meta = get_match_passes_and_meta(match_id, cache_dir)
    pass_counts: dict[str, int] = defaultdict(int)
    for p in passes:
        pass_counts[p.team] += 1

    home_name = meta.get("home_team")
    away_name = meta.get("away_team")
    teams_order = meta.get("teams") or list(pass_counts.keys())
    if not home_name and len(teams_order) >= 1:
        home_name = teams_order[0]
    if not away_name and len(teams_order) >= 2:
        away_name = teams_order[1]

    rosters: list[TeamRosterSummary] = []
    if home_name:
        rosters.append(
            TeamRosterSummary(
                name=home_name,
                side="home",
                score=meta.get("home_score"),
                pass_count=pass_counts.get(home_name, 0),
            )
        )
    if away_name:
        rosters.append(
            TeamRosterSummary(
                name=away_name,
                side="away",
                score=meta.get("away_score"),
                pass_count=pass_counts.get(away_name, 0),
            )
        )
    return rosters, meta
