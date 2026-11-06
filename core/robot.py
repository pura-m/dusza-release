from core.errors import RuntimeFault
from core.maze import DELTAS, Maze


class Robot:
    def __init__(self, maze: Maze) -> None:
        self.maze = maze
        self.reset()

    def reset(self) -> None:
        self.cells = [list(row) for row in self.maze.cells]
        self.row = self.maze.start_row
        self.col = self.maze.start_col
        self.direction = self.maze.start_direction
        self.gold = 0
        self.discovered: set[tuple[int, int]] = {(self.row, self.col)}

    def inside(self, row: int, col: int) -> bool:
        return 0 <= row < self.maze.rows and 0 <= col < self.maze.cols

    @property
    def ahead(self) -> tuple[int, int]:
        dr, dc = DELTAS[self.direction]
        return self.row + dr, self.col + dc

    @property
    def sensor(self) -> int:
        row, col = self.ahead
        return {'.': 0, '#': 1, '@': 2}[self.cells[row][col]] if self.inside(row, col) else 1

    @staticmethod
    def nonnegative(value: int | bool) -> None:
        if type(value) is not int or value < 0:
            raise RuntimeFault('E_BAD_ARG')

    def step_forward(self, count: int | bool) -> None:
        self.nonnegative(count)
        for _ in range(count):
            if self.sensor == 1:
                raise RuntimeFault('E_BEDROCK_HIT')
            self.row, self.col = self.ahead
            self.discovered.add((self.row, self.col))

    def turn_by(self, count: int | bool) -> None:
        self.nonnegative(count)
        self.direction = (self.direction + count) % 4

    def mine_here(self) -> None:
        if self.cells[self.row][self.col] != '@':
            raise RuntimeFault('E_NO_GOLD')
        self.cells[self.row][self.col] = '.'
        self.gold += 1

    def is_there(self, kind: int | bool) -> bool:
        if type(kind) is not int or kind not in (0, 1, 2):
            raise RuntimeFault('E_BAD_ARG')
        if self.inside(*self.ahead):
            self.discovered.add(self.ahead)
        return self.sensor == kind
