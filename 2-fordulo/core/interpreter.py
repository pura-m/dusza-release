from dataclasses import dataclass

from core.ast_nodes import Program, Statement
from core.errors import RuntimeFault
from core.logger import LogEntry, RunLogger
from core.maze import Maze
from core.robot import Robot
from core.runtime import Runtime, Value, value_text

LIMIT = 'INSTRUCTION_COUNT_LIMIT_EXCEEDED'


@dataclass(frozen=True)
class ElseStep:
    line: int


class Interpreter:
    """Minden futási mód közös, egy forrássoronként léptethető motorja."""

    def __init__(self, program: Program, maze: Maze, logger: RunLogger | None = None) -> None:
        self.robot = Robot(maze)
        self.runtime = Runtime()
        self.logger = logger if logger is not None else RunLogger()
        self.pending: list[Statement | ElseStep] = list(reversed(program.statements))
        self.count = 0
        self.current_line: int | None = None
        self.error: RuntimeFault | None = None
        self.done = False
        self.reason = ''
        if not self.pending:
            self._finish('completed')

    @property
    def next_line(self) -> int | None:
        return self.pending[-1].line if self.pending and not self.done else None

    def _finish(self, reason: str) -> None:
        if self.done:
            return
        self.reason = reason
        self.done = True
        try:
            if reason != 'stopped':
                self.logger.write(LIMIT if reason == 'limit' else 'EOR')
        finally:
            self.logger.close()

    def stop(self) -> None:
        self._finish('stopped')

    def step(self) -> LogEntry | None:
        if self.done:
            return None
        node = self.pending.pop()
        self.count += 1
        self.current_line = node.line
        entry = LogEntry(node.line)

        def api(name: str, token: str | None = None) -> Value | None:
            entry.api = name
            if token is not None:
                entry.parameter = self.runtime.resolve(token)
            if name == 'mine here':
                self.robot.mine_here()
            elif name == 'step forward':
                self.robot.step_forward(entry.parameter)
            elif name == 'turn by':
                self.robot.turn_by(entry.parameter)
            elif name == 'print':
                self.runtime.console.append(value_text(entry.parameter))
            elif name == 'isThere':
                entry.result = self.robot.is_there(entry.parameter)
            return entry.result

        def extension(name: str, tokens: tuple[str, ...] = ()) -> Value | None:
            entry.api = name
            if name.startswith('list.'):
                list_name, *operands = tokens
                entry.details = (list_name,)
                arguments = []
                for token in operands:
                    value = self.runtime.resolve(token)
                    arguments.append(value)
                    entry.details += (value_text(value),)
                if name in ('list.get', 'list.length'):
                    entry.result = self.runtime.query_list(name, list_name, tuple(arguments))
                else:
                    self.runtime.change_list(name, list_name, tuple(arguments))
            elif name in ('mine.drill', 'mine.support', 'mine.charge'):
                previous_collapse = self.robot.last_collapse
                try:
                    if name == 'mine.drill':
                        self.robot.drill()
                    elif name == 'mine.support':
                        self.robot.place_support()
                    else:
                        self.robot.charge()
                    entry.result = self.robot.energy
                finally:
                    if name == 'mine.drill' and self.robot.last_collapse and self.robot.last_collapse is not previous_collapse:
                        entry.details = ('collapsed=' + ','.join(f'{r+1}:{c+1}' for r, c in sorted(self.robot.last_collapse)),)
            else:
                entry.result = self.robot.mining_query(name)
            return entry.result

        try:
            if isinstance(node, ElseStep):
                pass
            elif node.kind == 'set':
                assert node.expression is not None
                if node.expression.operator.startswith(('list.', 'mine.')):
                    value = extension(node.expression.operator, node.expression.operands)
                else:
                    value = self.runtime.evaluate(node.expression, lambda token: api('isThere', token))
                self.runtime.assign(node.target, value)
            elif node.kind.startswith('list.'):
                extension(node.kind, (node.target, *node.operands))
            elif node.kind.startswith('mine.'):
                extension(node.kind)
            elif node.kind == 'if':
                if self.runtime.condition(node.argument):
                    self.pending.extend(reversed(node.body))
                elif node.otherwise is not None:
                    self.pending.extend(reversed(node.otherwise))
                    assert node.else_line is not None
                    self.pending.append(ElseStep(node.else_line))
            elif node.kind == 'while':
                if self.runtime.condition(node.argument):
                    self.pending.append(node)
                    self.pending.extend(reversed(node.body))
            else:
                name = {'step': 'step forward', 'turn': 'turn by', 'mine': 'mine here', 'print': 'print'}[node.kind]
                api(name, node.argument if node.kind != 'mine' else None)
        except RuntimeFault as fault:
            fault.line, fault.api = node.line, entry.api
            fault.parameter, fault.result = entry.parameter, entry.result
            self.error = fault
            entry.error = fault.code
        self.logger.write(entry.text())
        if self.error:
            self._finish('error')
        elif not self.pending:
            self._finish('completed')
        elif self.count == 1000:
            self._finish('limit')
        return entry

    def run(self) -> None:
        while not self.done:
            self.step()
