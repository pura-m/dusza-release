"""A belso nezet falvizsgalata. Csak olvas: nem fedez fel es nem mozgat mezot."""
from dataclasses import dataclass
from math import floor, inf
from collections.abc import Sequence
from core.mining import BLOCKED_TILES


@dataclass(frozen=True)
class RayHit:
    distance: float
    texture_u: float
    side: int
    row: int
    col: int
    boundary: bool


def cast_ray(cells: Sequence[Sequence[str]], x: float, y: float, dx: float, dy: float) -> RayHit:
    """DDA a falig vagy a palyahatarig; az arany atjarhato marad."""
    if dx == 0 and dy == 0:
        raise ValueError('A sugar iranya nem lehet nulla.')
    col, row = floor(x), floor(y)
    delta_x = abs(1 / dx) if dx else inf
    delta_y = abs(1 / dy) if dy else inf
    step_x, step_y = (1 if dx >= 0 else -1), (1 if dy >= 0 else -1)
    side_x = (col + 1 - x if dx >= 0 else x - col) * delta_x
    side_y = (row + 1 - y if dy >= 0 else y - row) * delta_y
    while True:
        if side_x < side_y:
            distance = side_x
            side_x += delta_x
            col += step_x
            side = 0
        else:
            distance = side_y
            side_y += delta_y
            row += step_y
            side = 1
        boundary = not (0 <= row < len(cells) and 0 <= col < len(cells[0]))
        if boundary or cells[row][col] in BLOCKED_TILES:
            coordinate = y + distance * dy if side == 0 else x + distance * dx
            texture_u = coordinate - floor(coordinate)
            if (side == 0 and dx > 0) or (side == 1 and dy < 0):
                texture_u = 1 - texture_u
            return RayHit(max(distance, .001), texture_u, side, row, col, boundary)
