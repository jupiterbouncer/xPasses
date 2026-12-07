"""Unit tests for StatsBomb 120x80 coordinate handling and zone mapping."""

import pytest

from app.features.zones import (
    PitchZoneGrid,
    clamp_coordinates,
    is_in_final_third,
    map_to_zone,
)


def test_clamp_coordinates_bounds() -> None:
    assert clamp_coordinates(-4.5, 85.2) == (0.0, 80.0)
    assert clamp_coordinates(125.0, -2.0) == (120.0, 0.0)
    assert clamp_coordinates(60.0, 40.0) == (60.0, 40.0)


def test_map_to_zone_default_12x8() -> None:
    assert map_to_zone(0.0, 0.0) == (0, 0)
    assert map_to_zone(120.0, 80.0) == (11, 7)
    assert map_to_zone(60.0, 40.0) == (6, 4)
    assert map_to_zone(15.0, 25.0) == (1, 2)


def test_pitch_zone_grid_configurable_and_centers() -> None:
    grid = PitchZoneGrid(cols=6, rows=4)
    col, row = grid.coordinates_to_zone(10.0, 10.0)
    assert (col, row) == (0, 0)
    assert grid.zone_to_id(col, row) == 0
    assert grid.zone_center(0, 0) == (10.0, 10.0)

    with pytest.raises(ValueError):
        grid.zone_to_id(6, 0)


def test_is_in_final_third() -> None:
    assert not is_in_final_third(79.9)
    assert is_in_final_third(80.0)
    assert is_in_final_third(110.0)
