"""Plain-English team passing summary statistics and rule-based tactical narrative."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np

from app.data.schemas import Pass
from app.features.network import PassNetworkResult
from app.features.progressive import filter_passes, is_into_final_third, is_progressive_pass


@dataclass
class PlayerConnectionStat:
    """Most connected player summary."""

    player: str
    jersey_number: Optional[int]
    passes_made: int
    passes_received: int
    total_involvements: int


@dataclass
class PassingLaneStat:
    """Most frequently used player-to-player passing link."""

    source: str
    target: str
    count: int
    completion_pct: float


@dataclass
class TeamSummaryStats:
    """Plain-English summary stats and tactical narrative for a team and time window."""

    team: str
    start_min: int
    end_min: int
    total_passes: int
    completed_passes: int
    completion_pct: float
    progressive_passes: int
    final_third_passes: int
    key_passes: int
    most_connected_player: Optional[PlayerConnectionStat]
    most_used_lane: Optional[PassingLaneStat]
    avg_team_width: float
    avg_team_depth: float
    depth_spread: float
    tactical_summary: str


def _describe_tempo_and_accuracy(total: int, pct: float, start_min: int, end_min: int, team: str) -> str:
    window_label = f"minutes {start_min}–{end_min}"
    if total == 0:
        return f"{team} recorded no passes during {window_label}."
    if pct >= 85.0:
        accuracy_phrase = "kept the ball with crisp accuracy"
    elif pct >= 76.0:
        accuracy_phrase = "moved the ball steadily"
    else:
        accuracy_phrase = "played a direct, high-risk passing game"
    return f"{team} {accuracy_phrase}, completing {pct:.1f}% of their {total} passes between {window_label}."


def _describe_shape(avg_depth: float, avg_width: float) -> str:
    if avg_depth >= 63.0:
        height_phrase = "pushed high up into the opponent's half"
    elif avg_depth >= 50.0:
        height_phrase = "held a balanced mid-block shape"
    else:
        height_phrase = "built patiently from deep inside their own half"

    if avg_width >= 52.0:
        width_phrase = "while stretching play wide across both flanks"
    elif avg_width >= 38.0:
        width_phrase = "with moderate width between the touchlines"
    else:
        width_phrase = "staying compact through central areas"
    return f"On average, the team {height_phrase} (avg line {avg_depth:.1f} m) {width_phrase} ({avg_width:.1f} m wide)."


def compute_team_summary(
    passes: list[Pass],
    network: PassNetworkResult,
    *,
    team: str,
    start_min: int = 0,
    end_min: int = 130,
) -> TeamSummaryStats:
    """Compute plain-English team summary metrics and a rule-based tactical narrative."""
    team_passes = filter_passes(
        passes,
        team=team,
        start_min=start_min,
        end_min=end_min,
        pass_type="all",
    )
    total = len(team_passes)
    completed = sum(1 for p in team_passes if p.outcome == "Complete")
    completion_pct = round((100.0 * completed) / total, 1) if total > 0 else 0.0
    progressive_count = sum(1 for p in team_passes if is_progressive_pass(p))
    final_third_count = sum(1 for p in team_passes if is_into_final_third(p))
    key_pass_count = sum(1 for p in team_passes if p.is_key_pass)

    most_connected: Optional[PlayerConnectionStat] = None
    if network.nodes:
        top_node = max(
            network.nodes,
            key=lambda n: (n.total_involvements, n.passes_made),
        )
        most_connected = PlayerConnectionStat(
            player=top_node.player,
            jersey_number=top_node.jersey_number,
            passes_made=top_node.passes_made,
            passes_received=top_node.passes_received,
            total_involvements=top_node.total_involvements,
        )

    most_used_lane: Optional[PassingLaneStat] = None
    if network.edges:
        top_edge = max(network.edges, key=lambda e: (e.count, e.completion_pct))
        most_used_lane = PassingLaneStat(
            source=top_edge.source,
            target=top_edge.target,
            count=top_edge.count,
            completion_pct=top_edge.completion_pct,
        )

    # Prefer regular (non-low-sample) players for width/depth so late subs don't distort shape.
    regular_nodes = [n for n in network.nodes if not n.low_sample]
    shape_nodes = regular_nodes if len(regular_nodes) >= 3 else network.nodes

    if shape_nodes:
        xs = np.array([n.avg_x for n in shape_nodes], dtype=float)
        ys = np.array([n.avg_y for n in shape_nodes], dtype=float)
        avg_width = round(float(np.max(ys) - np.min(ys)), 1)
        avg_depth = round(float(np.mean(xs)), 1)
        depth_spread = round(float(np.max(xs) - np.min(xs)), 1)
    else:
        avg_width = 0.0
        avg_depth = 0.0
        depth_spread = 0.0

    sentences = [_describe_tempo_and_accuracy(total, completion_pct, start_min, end_min, team)]
    if shape_nodes:
        sentences.append(_describe_shape(avg_depth, avg_width))
    if most_connected:
        hub_text = (
            f"{most_connected.player} acted as the main passing hub "
            f"({most_connected.total_involvements} involvements)"
        )
        if most_used_lane:
            hub_text += (
                f", while the busiest link ran from {most_used_lane.source} to "
                f"{most_used_lane.target} ({most_used_lane.count} passes, "
                f"{most_used_lane.completion_pct:.1f}% complete)."
            )
        else:
            hub_text += "."
        sentences.append(hub_text)
    if total > 0:
        sentences.append(
            f"They played {progressive_count} progressive passes, entered the final third "
            f"{final_third_count} times, and created {key_pass_count} key passes."
        )

    return TeamSummaryStats(
        team=team,
        start_min=start_min,
        end_min=end_min,
        total_passes=total,
        completed_passes=completed,
        completion_pct=completion_pct,
        progressive_passes=progressive_count,
        final_third_passes=final_third_count,
        key_passes=key_pass_count,
        most_connected_player=most_connected,
        most_used_lane=most_used_lane,
        avg_team_width=avg_width,
        avg_team_depth=avg_depth,
        depth_spread=depth_spread,
        tactical_summary=" ".join(sentences),
    )
