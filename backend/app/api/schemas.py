"""Pydantic response schemas for the xPasses REST API."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Service health response."""

    status: str = "ok"
    service: str = "xPasses"
    version: str = "0.1.0"


class SeasonOption(BaseModel):
    """Single season available under a competition."""

    season_id: int
    season_name: str


class CompetitionResponse(BaseModel):
    """Grouped competition with its available seasons."""

    competition_id: int
    competition_name: str
    country_name: str
    competition_gender: str
    seasons: list[SeasonOption]


class MatchResponse(BaseModel):
    """Match metadata item for dropdown selection."""

    match_id: int
    match_date: str
    kick_off: Optional[str] = None
    competition_id: int
    season_id: int
    competition_name: str
    season_name: str
    home_team: str
    away_team: str
    home_score: int
    away_score: int
    stadium_name: Optional[str] = None


class TeamInfoResponse(BaseModel):
    """Team entry inside a match."""

    name: str
    side: str
    score: Optional[int] = None
    pass_count: int


class MatchTeamsResponse(BaseModel):
    """Teams and match clock bounds for a selected match."""

    match_id: int
    max_minute: int
    competition_name: Optional[str] = None
    season_name: Optional[str] = None
    match_date: Optional[str] = None
    teams: list[TeamInfoResponse]
    sources: dict[str, str]


class NetworkNodeResponse(BaseModel):
    """Player node on the 120x80 StatsBomb pitch."""

    display_name: Optional[str] = None
    player: str
    jersey_number: Optional[int] = None
    avg_x: float = Field(ge=0.0, le=120.0)
    avg_y: float = Field(ge=0.0, le=80.0)
    passes_made: int
    passes_completed: int
    passes_received: int
    total_involvements: int
    completion_pct: float
    low_sample: bool
    is_key_player: bool


class NetworkEdgeResponse(BaseModel):
    """Directed passing edge between two teammates."""

    source: str
    target: str
    count: int
    completed: int
    completion_pct: float


class PassNetworkResponse(BaseModel):
    """Complete pass network graph payload ready for SVG/D3 rendering."""

    starters_only: bool
    match_id: int
    team: str
    start_min: int
    end_min: int
    pass_type: str
    min_edge: int
    max_minute: int
    total_passes_in_window: int
    filtered_pass_count: int
    low_sample_threshold: int
    nodes: list[NetworkNodeResponse]
    edges: list[NetworkEdgeResponse]


class MostConnectedResponse(BaseModel):
    """Top player by passing involvements."""

    player: str
    jersey_number: Optional[int] = None
    passes_made: int
    passes_received: int
    total_involvements: int


class MostUsedLaneResponse(BaseModel):
    """Most frequent passing connection."""

    source: str
    target: str
    count: int
    completion_pct: float


class TeamSummaryResponse(BaseModel):
    """Plain-English tactical summary and key metrics for a team window."""

    match_id: int
    team: str
    start_min: int
    end_min: int
    max_minute: int
    total_passes: int
    completed_passes: int
    completion_pct: float
    progressive_passes: int
    final_third_passes: int
    key_passes: int
    most_connected_player: Optional[MostConnectedResponse] = None
    most_used_lane: Optional[MostUsedLaneResponse] = None
    avg_team_width: float
    avg_team_depth: float
    depth_spread: float
    tactical_summary: str


class ModelWindow(BaseModel):
    match_id: int
    team: str
    start_min: int
    end_min: int


class PassSegment(BaseModel):
    player: str
    recipient: Optional[str]
    x: float
    y: float
    end_x: float
    end_y: float


class ValuedPass(PassSegment):
    minute: int
    xt_added: float


class PlayerThreat(BaseModel):
    player: str
    jersey_number: Optional[int]
    passes: int
    total_xt: float
    avg_xt_per_pass: float


class PossessionValueResponse(ModelWindow):
    training_sample: str
    team_total_xt: float
    xt_surface: list[list[float]]
    player_xt: list[PlayerThreat]
    top_passes: list[ValuedPass]


class SequenceCluster(BaseModel):
    cluster_id: int
    label: str
    summary: str
    count: int
    share_pct: float
    avg_passes: float
    avg_net_gain: float
    final_third_pct: float
    prototype_passes: list[PassSegment]


class SequenceClusteringResponse(ModelWindow):
    total_sequences: int
    k: int
    clusters: list[SequenceCluster]


class SimulationResponse(BaseModel):
    match_id: int
    team: str
    start_col: int
    start_row: int
    supported_zones: list[tuple[int, int]]
    status: Literal["ready", "insufficient_data"]
    seed: int
    rollout_budget: int
    rollouts: int
    entries: int
    stops: int
    unresolved: int
    entry_rate: Optional[float]
    unresolved_rate: Optional[float]
    training_starts: int
    training_passes: int
    held_out_chains: int
    held_out_entries: int
    observed_rate: Optional[float]
    example_passes: list[PassSegment]


class ModelNotImplementedResponse(BaseModel):
    """Structured 501 response for Phase 2+ model endpoints."""

    model: str
    status: str = "not_implemented"
    phase: str
    detail: str
    planned_capabilities: list[str]
