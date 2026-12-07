"""Pass network graph construction using NetworkX."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional

import networkx as nx

from app.config import LOW_SAMPLE_PASS_THRESHOLD
from app.data.schemas import Pass
from app.features.progressive import filter_passes


@dataclass
class PassNetworkNode:
    """Player node positioned at their average pass-origin coordinates."""

    player: str
    jersey_number: Optional[int]
    avg_x: float
    avg_y: float
    passes_made: int
    passes_completed: int
    passes_received: int
    total_involvements: int
    completion_pct: float
    low_sample: bool
    is_key_player: bool = False


@dataclass
class PassNetworkEdge:
    """Directed passing link between two teammates."""

    source: str
    target: str
    count: int
    completed: int
    completion_pct: float


@dataclass
class PassNetworkResult:
    """Complete graph representation and metadata for a team's pass network."""

    team: str
    start_min: int
    end_min: int
    pass_type: str
    min_edge: int
    nodes: list[PassNetworkNode] = field(default_factory=list)
    edges: list[PassNetworkEdge] = field(default_factory=list)
    total_passes_in_window: int = 0
    filtered_pass_count: int = 0
    low_sample_threshold: int = LOW_SAMPLE_PASS_THRESHOLD


def build_pass_network(
    passes: list[Pass],
    *,
    team: str,
    start_min: int = 0,
    end_min: int = 130,
    pass_type: str = "all",
    min_edge: int = 1,
    low_sample_threshold: int = LOW_SAMPLE_PASS_THRESHOLD,
) -> PassNetworkResult:
    """Build a directed NetworkX pass network for a team within a minute window.

    Substitutions are handled gracefully:
    - Each player's average (x, y) position is computed per player from their pass origins.
    - Players who originated fewer than ``low_sample_threshold`` passes in the window
      are flagged with ``low_sample=True`` so the UI can distinguish late subs.
    - When filtering to a subset (e.g. ``key_passes``), any receiver who originated zero
      matching passes still gets a valid position from their overall window pass origins
      (or incoming pass destination if they had zero passes).
    """
    window_passes = filter_passes(
        passes,
        team=team,
        start_min=start_min,
        end_min=end_min,
        pass_type="all",
    )
    active_passes = (
        window_passes
        if pass_type.strip().lower() == "all"
        else filter_passes(
            passes,
            team=team,
            start_min=start_min,
            end_min=end_min,
            pass_type=pass_type,
        )
    )

    if not active_passes:
        return PassNetworkResult(
            team=team,
            start_min=start_min,
            end_min=end_min,
            pass_type=pass_type,
            min_edge=min_edge,
            nodes=[],
            edges=[],
            total_passes_in_window=len(window_passes),
            filtered_pass_count=0,
            low_sample_threshold=low_sample_threshold,
        )

    # Track per-player pass origins across both the active filter and full window.
    active_origins: dict[str, list[tuple[float, float]]] = defaultdict(list)
    window_origins: dict[str, list[tuple[float, float]]] = defaultdict(list)
    fallback_receive_pos: dict[str, list[tuple[float, float]]] = defaultdict(list)
    jersey_numbers: dict[str, Optional[int]] = {}
    made_counts: dict[str, int] = defaultdict(int)
    made_completed: dict[str, int] = defaultdict(int)
    received_counts: dict[str, int] = defaultdict(int)

    for p in window_passes:
        window_origins[p.player].append((p.x, p.y))
        if p.jersey_number is not None and p.player not in jersey_numbers:
            jersey_numbers[p.player] = p.jersey_number

    graph = nx.DiGraph()
    edge_stats: dict[tuple[str, str], dict[str, int]] = defaultdict(
        lambda: {"count": 0, "completed": 0}
    )

    for p in active_passes:
        active_origins[p.player].append((p.x, p.y))
        made_counts[p.player] += 1
        if p.outcome == "Complete":
            made_completed[p.player] += 1
        if p.jersey_number is not None:
            jersey_numbers[p.player] = p.jersey_number

        if p.recipient and p.recipient != p.player:
            received_counts[p.recipient] += 1
            fallback_receive_pos[p.recipient].append((p.end_x, p.end_y))
            pair = (p.player, p.recipient)
            edge_stats[pair]["count"] += 1
            if p.outcome == "Complete":
                edge_stats[pair]["completed"] += 1

    # Add edges meeting min_edge threshold to NetworkX DiGraph.
    edges: list[PassNetworkEdge] = []
    for (src, dst), stats in edge_stats.items():
        if stats["count"] >= min_edge:
            pct = round((100.0 * stats["completed"]) / stats["count"], 1)
            graph.add_edge(src, dst, weight=stats["count"], completed=stats["completed"])
            edges.append(
                PassNetworkEdge(
                    source=src,
                    target=dst,
                    count=stats["count"],
                    completed=stats["completed"],
                    completion_pct=pct,
                )
            )
    edges.sort(key=lambda e: (-e.count, e.source, e.target))

    # Determine nodes to display: any player who originated a pass in the active set
    # or appears in an active edge.
    candidate_players = set(active_origins.keys())
    for edge in edges:
        candidate_players.add(edge.source)
        candidate_players.add(edge.target)

    nodes: list[PassNetworkNode] = []
    for player_name in sorted(candidate_players):
        coords = (
            active_origins.get(player_name)
            or window_origins.get(player_name)
            or fallback_receive_pos.get(player_name)
        )
        if not coords:
            continue
        avg_x = round(sum(c[0] for c in coords) / len(coords), 2)
        avg_y = round(sum(c[1] for c in coords) / len(coords), 2)
        made = made_counts.get(player_name, 0)
        comp = made_completed.get(player_name, 0)
        rec = received_counts.get(player_name, 0)
        comp_pct = round((100.0 * comp) / made, 1) if made > 0 else 0.0
        window_made = len(window_origins.get(player_name, []))
        low_sample = max(made, window_made if pass_type != "all" else made) < low_sample_threshold
        if pass_type == "all":
            low_sample = made < low_sample_threshold

        graph.add_node(player_name, avg_x=avg_x, avg_y=avg_y, passes_made=made)
        nodes.append(
            PassNetworkNode(
                player=player_name,
                jersey_number=jersey_numbers.get(player_name),
                avg_x=avg_x,
                avg_y=avg_y,
                passes_made=made,
                passes_completed=comp,
                passes_received=rec,
                total_involvements=made + rec,
                completion_pct=comp_pct,
                low_sample=low_sample,
            )
        )

    # Highlight the player with the highest total involvements as the key hub.
    if nodes:
        top_player = max(nodes, key=lambda n: (n.total_involvements, n.passes_made)).player
        for node in nodes:
            if node.player == top_player and node.total_involvements > 0:
                node.is_key_player = True

    nodes.sort(key=lambda n: (-n.passes_made, n.player))

    return PassNetworkResult(
        team=team,
        start_min=start_min,
        end_min=end_min,
        pass_type=pass_type,
        min_edge=min_edge,
        nodes=nodes,
        edges=edges,
        total_passes_in_window=len(window_passes),
        filtered_pass_count=len(active_passes),
        low_sample_threshold=low_sample_threshold,
    )
