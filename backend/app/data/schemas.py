"""Normalized domain models for StatsBomb match metadata and pass events."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class Pass(BaseModel):
    """Normalized internal representation of a football pass event.

    Uses StatsBomb pitch coordinates (length 0..120 left-to-right, width 0..80 top-to-bottom).
    """

    match_id: int
    team: str
    player: str
    recipient: Optional[str] = None
    minute: int = Field(ge=0)
    second: int = Field(ge=0, le=59)
    x: float
    y: float
    end_x: float
    end_y: float
    outcome: str
    pass_type: str
    possession_id: int
    sequence_index: int = Field(ge=0)
    player_id: Optional[int] = None
    recipient_id: Optional[int] = None
    jersey_number: Optional[int] = None
    period: int = 1
    is_key_pass: bool = False
    is_assist: bool = False


class PossessionAction(BaseModel):
    match_id: int
    team: str
    player: str
    player_id: Optional[int] = None
    minute: int
    second: int
    period: int
    possession_id: int
    sequence_index: int
    action_type: Literal["Pass", "Carry", "Shot"]
    x: float
    y: float
    end_x: float
    end_y: float
    outcome: str
    is_goal: bool = False
    statsbomb_xg: Optional[float] = None


class CompetitionSeason(BaseModel):
    """Single competition-season entry from StatsBomb Open Data."""

    competition_id: int
    season_id: int
    competition_name: str
    country_name: str
    season_name: str
    competition_gender: str = "male"


class MatchSummaryInfo(BaseModel):
    """Match metadata item for the competition/season match selector."""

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


class TeamRosterSummary(BaseModel):
    """Basic team metadata returned for a selected match."""

    name: str
    side: str  # "home" or "away"
    score: Optional[int] = None
    pass_count: int = 0
