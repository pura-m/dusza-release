from collections.abc import Callable
from decimal import Decimal
import operator

from core.ast_nodes import Expression
from core.errors import RuntimeFault

Value = int | bool
OPERATIONS: dict[str, Callable[[Value, Value], Value]] = {
    '+': operator.add, '-': operator.sub, '*': operator.mul,
    '=': operator.eq, '<>': operator.ne, '<': operator.lt, '<=': operator.le,
    '>': operator.gt, '>=': operator.ge, 'and': operator.and_, 'or': operator.or_,
}


def value_text(value: Value) -> str:
    if type(value) is bool:
        return 'true' if value else 'false'
    try:
        return str(value)
    except ValueError:
        # A CPython 3.11+ decimális int->str védelmi határa nem nyelvi korlát.
        # Az egészből képzett Decimal pontos, nem függ a kontextus pontosságától.
        return format(Decimal(value), 'f')


class Runtime:
    def __init__(self) -> None:
        self.variables: dict[str, Value] = {}
        self.console: list[str] = []

    def resolve(self, token: str) -> Value:
        if token in ('true', 'false'):
            return token == 'true'
        if token.isascii() and token.isdigit():
            return int(token.lstrip('0') or '0')
        if token not in self.variables:
            raise RuntimeFault('E_UNINITIALIZED')
        return self.variables[token]

    def assign(self, name: str, value: Value) -> None:
        if name in self.variables and type(self.variables[name]) is not type(value):
            raise RuntimeFault('E_TYPE_MISMATCH')
        self.variables[name] = value

    def condition(self, token: str) -> bool:
        value = self.resolve(token)
        if type(value) is not bool:
            raise RuntimeFault('E_NON_BOOL_CONDITION')
        return value

    def evaluate(self, expression: Expression, sensor: Callable[[str], Value]) -> Value:
        op = expression.operator
        if op == 'isThere':
            return sensor(expression.operands[0])
        left = self.resolve(expression.operands[0])
        if op == 'value':
            return left
        if op in ('=', '<>'):
            right = self.resolve(expression.operands[1])
            if type(left) is not type(right):
                raise RuntimeFault('E_BAD_OPERAND')
            return OPERATIONS[op](left, right)
        expected = bool if op in ('not', 'and', 'or') else int
        # Az első operandust a második beolvasása ELŐTT ellenőrizzük.
        if type(left) is not expected:
            raise RuntimeFault('E_BAD_OPERAND')
        if op == 'not':
            return not left
        right = self.resolve(expression.operands[1])
        if type(right) is not expected:
            raise RuntimeFault('E_BAD_OPERAND')
        return OPERATIONS[op](left, right)
