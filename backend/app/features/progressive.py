"""Tactical pass classification (progressive, into final third, key passes) and filtering."""

from __future__ import annotations

import math
from typing import Literal

from app.config import PITCH_LENGTH, PITCH_WIDTH
from app.data.schemas import Pass
from app.features.zones import clamp_coordinates, is_in_final_third

PassFilterType = Literal["all", "progressive", "into_final_third", "key_passes"]
PASS_TYPE_FILTERS: tuple[PassFilterType, ...] = (
    "all",
    "progressive",
    "into_final_third",
    "key_passes",
)

_SET_PIECE_EXCLUSIONS = {"Throw-in", "Corner", "Goal Kick", "Kick Off"}
_GOAL_CENTER_X = PITCH_LENGTH
_GOAL_CENTER_Y = PITCH_WIDTH / 2.0


def _distance_to_goal(x: float, y: float) -> float:
    cx, cy = clamp_coordinates(x, y)
    return math.hypot(_GOAL_CENTER_X - cx, _GOAL_CENTER_Y - cy)


def _in_penalty_box(x: float, y: float) -> bool:
    return x >= 102.0 and 18.0 <= y <= 62.0


def is_progressive_pass(
    p: Pass,
    *,
    exclude_set_pieces: bool = True,
) -> bool:
    """Determine whether a pass meaningfully advances the ball toward the opponent goal.

    A pass is progressive if:
    1. It is not an excluded dead-ball restart (throw-in, corner, goal kick, kick off)
       when ``exclude_set_pieces`` is True, AND
    2. Either it enters the opponent's 18-yard penalty area from outside it, OR
       it reduces distance to the opponent's goal center (120, 40) by at least 25%
       (with at least 5 units of progress toward goal, or >= 30 units when staying
       entirely inside the team's own half).
    """
    if exclude_set_pieces and p.pass_type in _SET_PIECE_EXCLUSIONS:
        return False

    sx, sy = clamp_coordinates(p.x, p.y)
    ex, ey = clamp_coordinates(p.end_x, p.end_y)

    # Entering the opponent penalty box from outside is always progressive.
    if not _in_penalty_box(sx, sy) and _in_penalty_box(ex, ey):
        return True

    dist_start = _distance_to_goal(sx, sy)
    dist_end = _distance_to_goal(ex, ey)
    gain = dist_start - dist_end

    if gain < 5.0:
        return False

    # Deep inside own half requires a substantial forward carry/pass (>= 30 units).
    if sx <= 60.0 and ex <= 60.0:
        return gain >= 30.0 or (dist_start > 0 and gain / dist_start >= 0.25)

    return dist_start > 0 and (gain / dist_start) >= 0.25


def is_into_final_third(p: Pass) -> bool:
    """Return True when a pass originates outside the attacking third and ends inside it."""
    sx, _ = clamp_coordinates(p.x, p.y)
    ex, _ = clamp_coordinates(p.end_x, p.end_y)
    return not is_in_final_third(sx) and is_in_final_third(ex)


def matches_pass_filter(p: Pass, pass_type: str = "all") -> bool:
    """Check whether a pass satisfies the requested tactical filter category."""
    normalized = pass_type.strip().lower()
    if normalized == "all":
        return True
    if normalized == "progressive":
        return is_progressive_pass(p)
    if normalized == "into_final_third":
        return is_into_final_third(p)
    if normalized == "key_passes":
        return bool(p.is_key_pass)
    raise ValueError(
        f"Unsupported pass_type '{pass_type}'. Expected one of {PASS_TYPE_FILTERS}."
    )


def filter_passes(
    passes: list[Pass],
    *,
    team: str,
    start_min: int = 0,
    end_min: int = 130,
    pass_type: str = "all",
) -> list[Pass]:
    """Filter a match's pass list by team, inclusive minute window, and pass category."""
    if start_min > end_min:
        raise ValueError("start_min must be less than or equal to end_min.")

    target_team = team.strip().lower()
    return [
        p
        for p in passes
        if p.team.strip().lower() == target_team
        and start_min <= p.minute <= end_min
        and matches_pass_filter(p, pass_type)
    ]
