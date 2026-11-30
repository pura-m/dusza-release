from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

StatementKind = Literal['step', 'turn', 'mine', 'print', 'set', 'if', 'while',
                        'list.new', 'list.append', 'list.set', 'list.remove', 'list.clear',
                        'mine.drill', 'mine.support', 'mine.charge']


@dataclass
class Expression:
    """Egyetlen művelet; az operandusok mindig simpleval tokenek."""

    operator: str
    operands: tuple[str, ...]


@dataclass
class Statement:
    kind: StatementKind
    line: int = 0
    argument: str = ''
    target: str = ''
    expression: Expression | None = None
    body: list[Statement] = field(default_factory=list)
    otherwise: list[Statement] | None = None
    else_line: int | None = None
    operands: tuple[str, ...] = ()


@dataclass
class Program:
    statements: list[Statement] = field(default_factory=list)
