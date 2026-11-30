from core.errors import RuntimeFault
from core.maze import DELTAS, Maze
from core.mining import BLOCKED_TILES, DRILLABLE_TILES, QUERY_COSTS, SCAN_CODES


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
        self.energy = self.maze.rules.energy if self.maze.rules else 0
        self.supports: set[tuple[int, int]] = set()
        self.excavated: set[tuple[int, int]] = set()
        self.last_collapse: set[tuple[int, int]] = set()
        self.destroyed = False
        self.depleted = False

    def inside(self, row: int, col: int) -> bool:
        return 0 <= row < self.maze.rows and 0 <= col < self.maze.cols

    @property
    def ahead(self) -> tuple[int, int]:
        dr, dc = DELTAS[self.direction]
        return self.row + dr, self.col + dc

    @property
    def at_charger(self) -> bool:
        return (self.row, self.col) == (self.maze.start_row, self.maze.start_col)

    @property
    def sensor(self) -> int:
        # A kirajzolás költségmentes betekintése; a program az is_there API-t használja.
        row, col = self.ahead
        if not self.inside(row, col) or self.cells[row][col] in BLOCKED_TILES:
            return 1
        return 2 if self.cells[row][col] == '@' else 0

    def ensure_alive(self) -> None:
        if self.destroyed:
            raise RuntimeFault('E_COLLAPSE')
        if self.depleted:
            raise RuntimeFault('E_NO_ENERGY')

    def require_mining(self):
        self.ensure_alive()
        if self.maze.rules is None:
            raise RuntimeFault('E_MINING_DISABLED')
        return self.maze.rules

    def spend(self, cost_name: str) -> None:
        self.ensure_alive()
        if self.maze.rules is not None:
            self.energy = max(0, self.energy - getattr(self.maze.rules, cost_name))
            if self.energy == 0:
                self.depleted = True
                raise RuntimeFault('E_NO_ENERGY')

    def drillable_ahead(self) -> bool:
        return self.inside(*self.ahead) and self.cells[self.ahead[0]][self.ahead[1]] in DRILLABLE_TILES

    def empty_neighbors(self, row: int, col: int) -> int:
        return sum(
            self.inside(row + dr, col + dc)
            and self.cells[row + dr][col + dc] == '.'
            and (row + dr, col + dc) not in self.supports
            for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)
        )

    def drill_risk(self) -> bool:
        """Belső, mellékhatásmentes vizsgálat; a nyelvi lekérdezés külön fizeti a költségét."""
        self.require_mining()
        return self.drillable_ahead() and self.empty_neighbors(*self.ahead) >= 6

    def drill(self) -> None:
        self.require_mining()
        if not self.drillable_ahead():
            raise RuntimeFault('E_NOT_DRILLABLE')
        row, col = self.ahead
        self.spend('drill_cost')
        self.cells[row][col] = '@' if self.cells[row][col] == 'g' else '.'
        self.row, self.col = row, col
        self.excavated.add((row, col))
        self.discovered.add((row, col))
        if self.empty_neighbors(row, col) >= 6:
            self.last_collapse = {(row, col)}
            self.destroyed = True
            raise RuntimeFault('E_COLLAPSE')

    def place_support(self) -> None:
        self.require_mining()
        if (self.row, self.col) in self.supports:
            raise RuntimeFault('E_ALREADY_SUPPORTED')
        self.spend('support_cost')
        self.supports.add((self.row, self.col))

    def charge(self) -> None:
        rules = self.require_mining()
        if not self.at_charger:
            raise RuntimeFault('E_NOT_CHARGER')
        self.spend('charge_cost')
        self.energy = rules.energy

    def mining_query(self, name: str) -> int | bool:
        self.require_mining()
        self.spend(QUERY_COSTS[name])
        if name == 'mine.energy':
            return self.energy
        if name == 'mine.supports':
            return len(self.supports)
        if name == 'mine.risk':
            return self.drill_risk()
        if name == 'mine.safe':
            return self.drillable_ahead() and not self.drill_risk()
        if name == 'mine.hasGold':
            return self.inside(*self.ahead) and self.cells[self.ahead[0]][self.ahead[1]] == 'g'
        if name == 'mine.scan':
            row, col = self.ahead
            if self.inside(row, col):
                self.discovered.add((row, col))
                return SCAN_CODES[self.cells[row][col]]
            return 1
        raise ValueError(name)

    @staticmethod
    def nonnegative(value: int | bool) -> None:
        if type(value) is not int or value < 0:
            raise RuntimeFault('E_BAD_ARG')

    def step_forward(self, count: int | bool) -> None:
        self.ensure_alive()
        self.nonnegative(count)
        for _ in range(count):
            if self.sensor == 1:
                raise RuntimeFault('E_BEDROCK_HIT')
            self.spend('step_cost')
            self.row, self.col = self.ahead
            self.discovered.add((self.row, self.col))

    def turn_by(self, count: int | bool) -> None:
        self.ensure_alive()
        self.nonnegative(count)
        cost = self.maze.rules.turn_cost if self.maze.rules else 0
        if cost:
            completed = min(count, (self.energy - 1) // cost)
            self.direction = (self.direction + completed) % 4
            self.energy -= completed * cost
            if completed < count:
                self.spend('turn_cost')  # A következő negyedfordulat lemeríti az akkumulátort.
        else:
            self.direction = (self.direction + count) % 4

    def mine_here(self) -> None:
        self.ensure_alive()
        if self.cells[self.row][self.col] != '@':
            raise RuntimeFault('E_NO_GOLD')
        self.spend('mine_cost')
        self.cells[self.row][self.col] = '.'
        self.gold += 1

    def is_there(self, kind: int | bool) -> bool:
        self.ensure_alive()
        if type(kind) is not int or kind not in (0, 1, 2):
            raise RuntimeFault('E_BAD_ARG')
        self.spend('sensor_cost')
        if self.inside(*self.ahead):
            self.discovered.add(self.ahead)
        return self.sensor == kind
