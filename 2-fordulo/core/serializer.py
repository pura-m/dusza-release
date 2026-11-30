from core.ast_nodes import Expression, Program, Statement


def expression_text(expression: Expression) -> str:
    if expression.operator.startswith(('list.', 'mine.')):
        return ' '.join((expression.operator, *expression.operands))
    if expression.operator == 'value':
        return expression.operands[0]
    if expression.operator in ('not', 'isThere'):
        return f'{expression.operator} {expression.operands[0]}'
    return f'{expression.operands[0]} {expression.operator} {expression.operands[1]}'


def statement_text(node: Statement) -> str:
    if node.kind.startswith('list.'):
        return ' '.join((node.kind, node.target, *node.operands))
    if node.kind.startswith('mine.'):
        return node.kind
    if node.kind == 'mine':
        return 'mine here'
    if node.kind == 'set':
        assert node.expression is not None
        return f'set {node.target} to {expression_text(node.expression)}'
    prefix = {'step': 'step forward', 'turn': 'turn by'}.get(node.kind, node.kind)
    return f'{prefix} {node.argument}'


def serialize(program: Program) -> str:
    lines: list[str] = []

    def emit(nodes: list[Statement], depth: int) -> None:
        for node in nodes:
            prefix = '  ' * depth
            lines.append(prefix + statement_text(node))
            if node.kind in ('if', 'while'):
                emit(node.body, depth + 1)
            if node.otherwise is not None:
                lines.append(prefix + 'else')
                emit(node.otherwise, depth + 1)

    emit(program.statements, 0)
    return '\n'.join(lines) + ('\n' if lines else '')
