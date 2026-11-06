from collections.abc import Callable
from copy import deepcopy
from typing import Literal

from core.ast_nodes import Program, Statement
from core.errors import SyntaxIssue
from core.parser import parse
from core.serializer import serialize

Position = Literal['before', 'after', 'body', 'else', 'end']


def locate(program: Program, line: int) -> tuple[list[Statement], int]:
    def search(nodes: list[Statement]) -> tuple[list[Statement], int] | None:
        for index, node in enumerate(nodes):
            if node.line == line:
                return nodes, index
            found = search(node.body)
            if found is None and node.otherwise is not None:
                found = search(node.otherwise)
            if found is not None:
                return found
        return None

    result = search(program.statements)
    if result is None:
        raise SyntaxIssue('Nincs kijelölt blokk.')
    return result


class BlockDocument:
    def __init__(self, source: str = '') -> None:
        self.program = parse(source)
        self.source = source
        self.undo_stack: list[str] = []
        self.redo_stack: list[str] = []

    def _commit(self, change: Callable[[Program], None]) -> None:
        candidate = deepcopy(self.program)
        change(candidate)
        source = serialize(candidate)
        validated = parse(source)
        if source == self.source:
            return
        self.undo_stack.append(self.source)
        self.redo_stack.clear()
        self.source, self.program = source, validated

    def insert(self, node: Statement, selected_line: int | None = None, position: Position = 'end') -> None:
        def change(program: Program) -> None:
            new = deepcopy(node)
            if position == 'end':
                program.statements.append(new)
                return
            if selected_line is None:
                raise SyntaxIssue('Előbb jelölj ki egy blokkot a beszúrás helyéhez.')
            nodes, index = locate(program, selected_line)
            selected = nodes[index]
            if position in ('before', 'after'):
                nodes.insert(index + (position == 'after'), new)
            elif position == 'body':
                if selected.kind not in ('if', 'while'):
                    raise SyntaxIssue('Csak if vagy while blokk törzsébe lehet beszúrni.')
                selected.body.append(new)
            elif position == 'else':
                if selected.kind != 'if' or selected.otherwise is None:
                    raise SyntaxIssue('Ehhez a blokkhoz nem tartozik else ág.')
                selected.otherwise.append(new)
            else:
                raise SyntaxIssue('Ismeretlen beszúrási hely.')
        self._commit(change)

    def update(self, line: int, replacement: Statement) -> None:
        def change(program: Program) -> None:
            nodes, index = locate(program, line)
            old = nodes[index]
            if old.kind != replacement.kind:
                raise SyntaxIssue('A blokk típusa módosítással nem cserélhető le.')
            new = deepcopy(replacement)
            new.body, new.otherwise = old.body, old.otherwise
            nodes[index] = new
        self._commit(change)

    def delete(self, line: int) -> None:
        def change(program: Program) -> None:
            nodes, index = locate(program, line)
            nodes.pop(index)
        self._commit(change)

    def clear(self) -> None:
        self._commit(lambda program: program.statements.clear())

    def undo(self) -> None:
        if self.undo_stack:
            self.redo_stack.append(self.source)
            self.source = self.undo_stack.pop()
            self.program = parse(self.source)

    def redo(self) -> None:
        if self.redo_stack:
            self.undo_stack.append(self.source)
            self.source = self.redo_stack.pop()
            self.program = parse(self.source)
