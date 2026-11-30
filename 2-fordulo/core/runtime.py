from collections.abc import Callable
from decimal import Decimal
from dataclasses import dataclass
import operator

from core.ast_nodes import Expression
from core.errors import RuntimeFault

Scalar = int | bool


@dataclass(frozen=True)
class ListValue:
    items: tuple[Scalar, ...] = ()
    item_type: type | None = None


Value = Scalar | ListValue
OPERATIONS: dict[str, Callable[[Value, Value], Value]] = {
    '+': operator.add, '-': operator.sub, '*': operator.mul,
    '=': operator.eq, '<>': operator.ne, '<': operator.lt, '<=': operator.le,
    '>': operator.gt, '>=': operator.ge, 'and': operator.and_, 'or': operator.or_,
}


def value_text(value: Value) -> str:
    if isinstance(value, ListValue):
        return '[' + ','.join(value_text(item) for item in value.items) + ']'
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
        previous = self.variables.get(name)
        if isinstance(previous, ListValue) and previous.item_type is not None:
            if value.item_type not in (None, previous.item_type):
                raise RuntimeFault('E_TYPE_MISMATCH')
            value = ListValue(value.items, previous.item_type)
        self.variables[name] = value

    def list_value(self, name: str) -> ListValue:
        value = self.resolve(name)
        if not isinstance(value, ListValue):
            raise RuntimeFault('E_NOT_LIST')
        return value

    @staticmethod
    def list_index(value: Value, size: int) -> int:
        if type(value) is not int or not 0 <= value < size:
            raise RuntimeFault('E_LIST_INDEX')
        return value

    def change_list(self, op: str, name: str, arguments: tuple[Value, ...]) -> None:
        if op == 'list.new':
            self.assign(name, ListValue())
            return
        current = self.list_value(name)
        items, kind = current.items, current.item_type
        if op in ('list.set', 'list.remove'):
            index = self.list_index(arguments[0], len(items))
        if op in ('list.set', 'list.append'):
            value = arguments[-1]
            if type(value) not in (int, bool) or kind not in (None, type(value)):
                raise RuntimeFault('E_LIST_TYPE')
            kind = type(value)
        if op == 'list.append':
            items += (value,)
        elif op == 'list.set':
            items = items[:index] + (value,) + items[index + 1:]
        elif op == 'list.remove':
            items = items[:index] + items[index + 1:]
        elif op == 'list.clear':
            items = ()
        else:
            raise ValueError(op)
        self.variables[name] = ListValue(items, kind)

    def query_list(self, op: str, name: str, arguments: tuple[Value, ...]) -> Scalar:
        value = self.list_value(name)
        if op == 'list.length':
            return len(value.items)
        return value.items[self.list_index(arguments[0], len(value.items))]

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
            if type(left) is not type(right) or isinstance(left, ListValue):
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
