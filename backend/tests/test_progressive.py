"""Unit tests for progressive pass, final-third, and key-pass classification."""

from app.data.schemas import Pass
from app.features.progressive import is_into_final_third, is_progressive_pass


def _make_pass(
    x: float,
    y: float,
    end_x: float,
    end_y: float,
    *,
    pass_type: str = "Open Play",
    is_key_pass: bool = False,
) -> Pass:
    return Pass(
        match_id=1,
        team="Home FC",
        player="Player A",
        recipient="Player B",
        minute=15,
        second=30,
        x=x,
        y=y,
        end_x=end_x,
        end_y=end_y,
        outcome="Complete",
        pass_type=pass_type,
        possession_id=10,
        sequence_index=0,
        is_key_pass=is_key_pass,
    )


def test_progressive_forward_pass_is_detected() -> None:
    # From (40, 40) dist=80 to (75, 40) dist=45 -> 43.75% closer to goal.
    p = _make_pass(40.0, 40.0, 75.0, 40.0)
    assert is_progressive_pass(p) is True


def test_sideways_and_backward_passes_are_not_progressive() -> None:
    sideways = _make_pass(60.0, 15.0, 60.0, 65.0)
    backward = _make_pass(70.0, 40.0, 50.0, 40.0)
    short_tap = _make_pass(60.0, 40.0, 63.0, 40.0)
    assert is_progressive_pass(sideways) is False
    assert is_progressive_pass(backward) is False
    assert is_progressive_pass(short_tap) is False


def test_pass_into_penalty_box_is_progressive() -> None:
    into_box = _make_pass(92.0, 15.0, 108.0, 35.0)
    assert is_progressive_pass(into_box) is True


def test_set_pieces_excluded_from_progressive_by_default() -> None:
    throw_in = _make_pass(50.0, 0.0, 85.0, 20.0, pass_type="Throw-in")
    assert is_progressive_pass(throw_in) is False
    assert is_progressive_pass(throw_in, exclude_set_pieces=False) is True


def test_into_final_third_detection() -> None:
    entering = _make_pass(72.0, 30.0, 84.0, 32.0)
    already_inside = _make_pass(82.0, 30.0, 96.0, 32.0)
    assert is_into_final_third(entering) is True
    assert is_into_final_third(already_inside) is False
