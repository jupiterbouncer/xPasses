"""API routes for competitions, matches, teams, pass networks, and summaries."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from app.api.schemas import (
    CompetitionResponse,
    MatchResponse,
    MatchTeamsResponse,
    MostConnectedResponse,
    MostUsedLaneResponse,
    NetworkEdgeResponse,
    NetworkNodeResponse,
    PassNetworkResponse,
    SeasonOption,
    TeamInfoResponse,
    TeamSummaryResponse,
)
from app.data.statsbomb import (
    StatsBombClientError,
    get_competitions,
    get_match_passes_and_meta,
    get_match_teams,
    get_network_lineup,
    get_matches,
)
from app.features.network import build_pass_network
from app.features.summary import compute_team_summary

router = APIRouter(prefix="/api", tags=["Pass Network Explorer"])

PassTypeQuery = Literal["all", "progressive", "into_final_third", "key_passes"]


@router.get(
    "/competitions",
    response_model=list[CompetitionResponse],
    summary="List available competitions and seasons",
)
def list_competitions() -> list[CompetitionResponse]:
    """Return competitions from the bundled archives and StatsBomb, grouped by season."""
    try:
        items = get_competitions()
    except StatsBombClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    grouped: dict[int, dict[str, object]] = {}
    seasons_by_comp: dict[int, list[SeasonOption]] = defaultdict(list)

    for item in items:
        if item.competition_id not in grouped:
            grouped[item.competition_id] = {
                "competition_id": item.competition_id,
                "competition_name": item.competition_name,
                "country_name": item.country_name,
                "competition_gender": item.competition_gender,
            }
        seasons_by_comp[item.competition_id].append(
            SeasonOption(season_id=item.season_id, season_name=item.season_name)
        )

    responses: list[CompetitionResponse] = []
    for comp_id, info in grouped.items():
        seasons = sorted(
            seasons_by_comp[comp_id],
            key=lambda s: s.season_name,
            reverse=True,
        )
        responses.append(
            CompetitionResponse(
                competition_id=int(info["competition_id"]),  # type: ignore[arg-type]
                competition_name=str(info["competition_name"]),
                country_name=str(info["country_name"]),
                competition_gender=str(info["competition_gender"]),
                seasons=seasons,
            )
        )

    # Prioritize widely recognized tournaments first while keeping alphabetical clarity.
    featured_order = {
        "FIFA World Cup": 0,
        "UEFA Euro": 1,
        "Champions League": 2,
        "Premier League": 3,
        "La Liga": 4,
        "Women's World Cup": 5,
    }
    responses.sort(
        key=lambda c: (
            featured_order.get(c.competition_name, 99),
            c.competition_name.lower(),
        )
    )
    return responses


@router.get(
    "/matches",
    response_model=list[MatchResponse],
    summary="List matches for a competition and season",
)
def list_matches(
    competition_id: int = Query(..., description="Competition ID from /api/competitions"),
    season_id: int = Query(..., description="Season ID from /api/competitions"),
) -> list[MatchResponse]:
    """Return matches for the selected competition and season."""
    try:
        matches = get_matches(competition_id=competition_id, season_id=season_id)
    except StatsBombClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return [MatchResponse(**m.model_dump()) for m in matches]


@router.get(
    "/matches/{match_id}/teams",
    response_model=MatchTeamsResponse,
    summary="Get teams and match duration for a match",
)
def list_match_teams(match_id: int) -> MatchTeamsResponse:
    """Return home/away team details and maximum match minute (supports extra time)."""
    try:
        rosters, meta = get_match_teams(match_id)
    except StatsBombClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return MatchTeamsResponse(
        match_id=match_id,
        max_minute=int(meta.get("max_minute") or 90),
        competition_name=meta.get("competition_name"),
        season_name=meta.get("season_name"),
        match_date=meta.get("match_date"),
        teams=[TeamInfoResponse(**r.model_dump()) for r in rosters],
        sources=meta.get("sources", {"StatsBomb Open Data": "https://github.com/statsbomb/open-data"}),
    )


def _resolve_team_name(requested_team: str, passes_teams: set[str]) -> str:
    if not requested_team.strip():
        raise HTTPException(status_code=400, detail="Query parameter 'team' is required.")
    for name in passes_teams:
        if name.lower() == requested_team.strip().lower():
            return name
    if passes_teams:
        available = ", ".join(sorted(passes_teams))
        raise HTTPException(
            status_code=404,
            detail=f"Team '{requested_team}' not found in match. Available teams: {available}.",
        )
    return requested_team


@router.get(
    "/matches/{match_id}/network",
    response_model=PassNetworkResponse,
    summary="Build filtered pass network for a team",
)
def get_match_network(
    match_id: int,
    team: str = Query(..., description="Exact team name in the selected match"),
    start_min: int = Query(0, ge=0, le=150, description="Inclusive start minute"),
    end_min: int = Query(120, ge=0, le=150, description="Inclusive end minute"),
    pass_type: PassTypeQuery = Query("all", description="Pass filter category"),
    min_edge: int = Query(1, ge=1, le=50, description="Minimum passes required for an edge"),
    include_subs: bool = Query(True, description="Include substitute players on the pass map"),
) -> PassNetworkResponse:
    """Compute player average positions and directed pass links for the chosen window."""
    if start_min > end_min:
        raise HTTPException(
            status_code=400,
            detail="start_min must be less than or equal to end_min.",
        )

    try:
        passes, meta = get_match_passes_and_meta(match_id)
    except StatsBombClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    resolved_team = _resolve_team_name(team, {p.team for p in passes})
    starters, display_names = get_network_lineup(match_id, resolved_team)
    starters_only = not include_subs and len(starters) == 11
    if starters_only:
        passes = [
            p for p in passes
            if p.player_id in starters and (p.recipient is None or p.recipient_id in starters)
        ]
    network = build_pass_network(
        passes,
        team=resolved_team,
        start_min=start_min,
        end_min=end_min,
        pass_type=pass_type,
        min_edge=min_edge,
    )

    return PassNetworkResponse(
        match_id=match_id,
        team=network.team,
        start_min=network.start_min,
        end_min=network.end_min,
        pass_type=network.pass_type,
        min_edge=network.min_edge,
        max_minute=int(meta.get("max_minute") or 90),
        total_passes_in_window=network.total_passes_in_window,
        filtered_pass_count=network.filtered_pass_count,
        low_sample_threshold=network.low_sample_threshold,
        starters_only=starters_only,
        nodes=[NetworkNodeResponse(**asdict(n), display_name=display_names.get(n.player))
               for n in network.nodes],
        edges=[NetworkEdgeResponse(**asdict(e)) for e in network.edges],
    )


@router.get(
    "/matches/{match_id}/summary",
    response_model=TeamSummaryResponse,
    summary="Get plain-English summary statistics and narrative for a team",
)
def get_match_summary(
    match_id: int,
    team: str = Query(..., description="Exact team name in the selected match"),
    start_min: int = Query(0, ge=0, le=150, description="Inclusive start minute"),
    end_min: int = Query(120, ge=0, le=150, description="Inclusive end minute"),
) -> TeamSummaryResponse:
    """Return plain-English passing statistics, team shape metrics, and tactical text summary."""
    if start_min > end_min:
        raise HTTPException(
            status_code=400,
            detail="start_min must be less than or equal to end_min.",
        )

    try:
        passes, meta = get_match_passes_and_meta(match_id)
    except StatsBombClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    resolved_team = _resolve_team_name(team, {p.team for p in passes})
    network = build_pass_network(
        passes,
        team=resolved_team,
        start_min=start_min,
        end_min=end_min,
        pass_type="all",
        min_edge=1,
    )
    summary = compute_team_summary(
        passes,
        network,
        team=resolved_team,
        start_min=start_min,
        end_min=end_min,
    )

    return TeamSummaryResponse(
        match_id=match_id,
        team=summary.team,
        start_min=summary.start_min,
        end_min=summary.end_min,
        max_minute=int(meta.get("max_minute") or 90),
        total_passes=summary.total_passes,
        completed_passes=summary.completed_passes,
        completion_pct=summary.completion_pct,
        progressive_passes=summary.progressive_passes,
        final_third_passes=summary.final_third_passes,
        key_passes=summary.key_passes,
        most_connected_player=(
            MostConnectedResponse(**asdict(summary.most_connected_player))
            if summary.most_connected_player
            else None
        ),
        most_used_lane=(
            MostUsedLaneResponse(**asdict(summary.most_used_lane))
            if summary.most_used_lane
            else None
        ),
        avg_team_width=summary.avg_team_width,
        avg_team_depth=summary.avg_team_depth,
        depth_spread=summary.depth_spread,
        tactical_summary=summary.tactical_summary,
    )
