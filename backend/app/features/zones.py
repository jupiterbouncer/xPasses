"""StatsBomb coordinate validation and configurable pitch zone mapping (default 12x8)."""

from __future__ import annotations

from dataclasses import dataclass

from app.config import DEFAULT_ZONE_COLS, DEFAULT_ZONE_ROWS, PITCH_LENGTH, PITCH_WIDTH


def clamp_coordinates(
    x: float,
    y: float,
    pitch_length: float = PITCH_LENGTH,
    pitch_width: float = PITCH_WIDTH,
) -> tuple[float, float]:
    """Clamp raw coordinates into valid StatsBomb pitch bounds [0, 120] x [0, 80]."""
    clamped_x = max(0.0, min(float(pitch_length), float(x)))
    clamped_y = max(0.0, min(float(pitch_width), float(y)))
    return clamped_x, clamped_y


def is_in_final_third(x: float, pitch_length: float = PITCH_LENGTH) -> bool:
    """Return True if an x-coordinate lies inside the attacking final third (x >= 80)."""
    return float(x) >= (2.0 / 3.0) * float(pitch_length)


def map_to_zone(
    x: float,
    y: float,
    cols: int = DEFAULT_ZONE_COLS,
    rows: int = DEFAULT_ZONE_ROWS,
    pitch_length: float = PITCH_LENGTH,
    pitch_width: float = PITCH_WIDTH,
) -> tuple[int, int]:
    """Map a (x, y) pitch coordinate to zero-indexed (col, row) grid coordinates."""
    if cols <= 0 or rows <= 0:
        raise ValueError("Grid dimensions cols and rows must be positive integers.")
    cx, cy = clamp_coordinates(x, y, pitch_length=pitch_length, pitch_width=pitch_width)
    col = min(cols - 1, int((cx / pitch_length) * cols))
    row = min(rows - 1, int((cy / pitch_width) * rows))
    return col, row


@dataclass(frozen=True)
class PitchZoneGrid:
    """Configurable rectangular grid over the 120x80 StatsBomb pitch for xT/heatmap modules."""

    cols: int = DEFAULT_ZONE_COLS
    rows: int = DEFAULT_ZONE_ROWS
    pitch_length: float = PITCH_LENGTH
    pitch_width: float = PITCH_WIDTH

    def coordinates_to_zone(self, x: float, y: float) -> tuple[int, int]:
        """Return (col, row) for the given pitch location."""
        return map_to_zone(
            x,
            y,
            cols=self.cols,
            rows=self.rows,
            pitch_length=self.pitch_length,
            pitch_width=self.pitch_width,
        )

    def zone_to_id(self, col: int, row: int) -> int:
        """Convert (col, row) into a linear 0..(cols*rows - 1) zone index."""
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            raise ValueError(f"Zone ({col}, {row}) out of bounds for {self.cols}x{self.rows}.")
        return row * self.cols + col

    def zone_center(self, col: int, row: int) -> tuple[float, float]:
        """Return the center (x, y) coordinates of a zone cell."""
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            raise ValueError(f"Zone ({col}, {row}) out of bounds for {self.cols}x{self.rows}.")
        cell_w = self.pitch_length / self.cols
        cell_h = self.pitch_width / self.rows
        return (col + 0.5) * cell_w, (row + 0.5) * cell_h
