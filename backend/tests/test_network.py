"""Unit tests for pass network building, substitutions, and edge thresholds."""

from app.data.schemas import Pass
from app.features.network import build_pass_network


def _pass(
    player: str,
    recipient: str | None,
    x: float,
    y: float,
    end_x: float,
    end_y: float,
    *,
    outcome: str = "Complete",
    minute: int = 10,
    jersey: int = 8,
    seq: int = 0,
) -> Pass:
    return Pass(
        match_id=100,
        team="Tactico FC",
        player=player,
        recipient=recipient,
        minute=minute,
        second=0,
        x=x,
        y=y,
        end_x=end_x,
        end_y=end_y,
        outcome=outcome,
        pass_type="Open Play",
        possession_id=1,
        sequence_index=seq,
        jersey_number=jersey,
    )


def test_network_positions_edges_and_completion_pct() -> None:
    passes = [
        _pass("Midfielder", "Winger", 50.0, 30.0, 80.0, 15.0, outcome="Complete", jersey=8, seq=0),
        _pass("Midfielder", "Winger", 60.0, 50.0, 85.0, 20.0, outcome="Incomplete", jersey=8, seq=1),
        _pass("Midfielder", "Striker", 55.0, 40.0, 95.0, 40.0, outcome="Complete", jersey=8, seq=2),
        _pass("Midfielder", "Striker", 55.0, 40.0, 95.0, 40.0, outcome="Complete", jersey=8, seq=3),
        _pass("Midfielder", "Winger", 55.0, 40.0, 82.0, 18.0, outcome="Complete", jersey=8, seq=4),
        _pass("Winger", "Striker", 80.0, 16.0, 95.0, 38.0, outcome="Complete", jersey=7, seq=5),
    ]

    net = build_pass_network(passes, team="Tactico FC", min_edge=2)
    nodes = {n.player: n for n in net.nodes}

    assert set(nodes.keys()) == {"Midfielder", "Winger", "Striker"}
    # Midfielder average origin: x=(50+60+55+55+55)/5=55.0, y=(30+50+40+40+40)/5=40.0
    assert nodes["Midfielder"].avg_x == 55.0
    assert nodes["Midfielder"].avg_y == 40.0
    assert nodes["Midfielder"].passes_made == 5
    assert nodes["Midfielder"].low_sample is False
    assert nodes["Midfielder"].is_key_player is True

    # Winger only made 1 pass (< 5), so flagged as low_sample (e.g. substitute / cameo).
    assert nodes["Winger"].passes_made == 1
    assert nodes["Winger"].low_sample is True

    # Edges with min_edge=2: Midfielder->Winger (3 passes, 2 complete = 66.7%) and Midfielder->Striker (2 passes, 100%)
    edge_map = {(e.source, e.target): e for e in net.edges}
    assert ("Midfielder", "Winger") in edge_map
    assert ("Midfielder", "Striker") in edge_map
    assert ("Winger", "Striker") not in edge_map
    assert edge_map[("Midfielder", "Winger")].count == 3
    assert edge_map[("Midfielder", "Winger")].completion_pct == 66.7
