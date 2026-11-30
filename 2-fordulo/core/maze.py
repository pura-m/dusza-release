from dataclasses import dataclass
from pathlib import Path

from core.mining import MiningRules

DIRECTIONS = '^<v>'  # negyedfordulatok balra
DELTAS = ((-1, 0), (0, -1), (1, 0), (0, 1))


@dataclass(frozen=True)
class Maze:
    cells: tuple[str, ...]
    start_row: int
    start_col: int
    start_direction: int
    rules: MiningRules | None = None

    @property
    def rows(self) -> int:
        return len(self.cells)

    @property
    def cols(self) -> int:
        return len(self.cells[0])

    @property
    def gold_count(self) -> int:
        return sum(row.count('@') + row.count('g') for row in self.cells)

    def map_text(self) -> str:
        rows = list(self.cells)
        row = rows[self.start_row]
        rows[self.start_row] = row[:self.start_col] + DIRECTIONS[self.start_direction] + row[self.start_col + 1:]
        header = self.rules.header() + '\n' if self.rules is not None else ''
        return header + f'{self.rows} {self.cols}\n' + '\n'.join(rows) + '\n'


@dataclass(frozen=True)
class InputDocument:
    maze: Maze
    source: str

    def to_text(self) -> str:
        return self.maze.map_text() + self.source


def parse_input(text: str) -> InputDocument:
    lines = text.lstrip('\ufeff').splitlines(keepends=True)
    rules = None
    if lines and lines[0].startswith('!minescript2 '):
        rules = MiningRules.from_header(lines.pop(0).strip())
    try:
        height, width = map(int, lines[0].split())
        if not (1 <= height <= 15 and 1 <= width <= 15):
            raise ValueError
        cells = [row.rstrip('\r\n') for row in lines[1:height + 1]]
        if len(cells) != height or any(len(row) != width for row in cells):
            raise ValueError
        robots = [(r, c, DIRECTIONS.index(ch)) for r, row in enumerate(cells) for c, ch in enumerate(row) if ch in DIRECTIONS]
        allowed = '.@#' + DIRECTIONS + ('rg' if rules is not None else '')
        if len(robots) != 1 or any(ch not in allowed for row in cells for ch in row):
            raise ValueError
        r, c, direction = robots[0]
        cells[r] = cells[r][:c] + '.' + cells[r][c + 1:]
    except (ValueError, IndexError) as exc:
        raise ValueError('Hibás térkép: 1–15 sor és oszlop, valamint pontosan egy robot szükséges.') from exc
    return InputDocument(Maze(tuple(cells), r, c, direction, rules), ''.join(lines[height + 1:]).replace('\r\n', '\n'))


def read_input(path: str | Path) -> InputDocument:
    return parse_input(Path(path).read_text(encoding='utf-8-sig'))
