from core.ast_nodes import Expression, Program, Statement
from core.errors import SyntaxIssue
from core.lexer import BINARY_OPERATORS, tokenize, validate_identifier, validate_simple

LIST_COMMANDS = {'list.new': 1, 'list.append': 2, 'list.set': 3, 'list.remove': 2, 'list.clear': 1}
LIST_QUERIES = {'list.get': 2, 'list.length': 1}
MINING_QUERIES = ('mine.energy', 'mine.scan', 'mine.supports', 'mine.risk', 'mine.safe', 'mine.hasGold')


def parse_expression(tokens: tuple[str, ...], line: int = 0) -> Expression:
    if tokens and tokens[0] in LIST_QUERIES:
        op = tokens[0]
        if len(tokens) != LIST_QUERIES[op] + 1:
            raise SyntaxIssue(f'A(z) {op} {LIST_QUERIES[op]} paramétert vár.', line)
        validate_identifier(tokens[1], line)
        for token in tokens[2:]:
            validate_simple(token, line)
        return Expression(op, tokens[1:])
    if tokens and tokens[0] in MINING_QUERIES:
        if len(tokens) != 1:
            raise SyntaxIssue(f'A(z) {tokens[0]} nem vár paramétert.', line)
        return Expression(tokens[0], ())
    # A még paraméter nélküli szenzorhívás sem egyszerű változóhivatkozás.
    if tokens and tokens[0].lower() == 'isthere':
        if tokens[0] != 'isThere':
            raise SyntaxIssue('A szenzor neve isThere: kis i, nagy T. Példa: set arany to isThere 2.', line)
        if len(tokens) != 2:
            raise SyntaxIssue('Az isThere egy paramétert vár: 0 = üres, 1 = fal, 2 = arany, vagy egy változó. '
                              'Példa: set arany to isThere 2. A magyarázó felirat nem része a kódnak.', line)
        return Expression('isThere', (validate_simple(tokens[1], line),))
    if len(tokens) == 1:
        return Expression('value', (validate_simple(tokens[0], line),))
    if len(tokens) == 2 and tokens[0] == 'not':
        return Expression(tokens[0], (validate_simple(tokens[1], line),))
    if len(tokens) == 3 and tokens[1] in BINARY_OPERATORS:
        return Expression(tokens[1], (validate_simple(tokens[0], line), validate_simple(tokens[2], line)))
    raise SyntaxIssue('Érvénytelen értékkifejezés. Egyetlen művelet és egyszerű operandusok használhatók.', line)


def parse(source: str) -> Program:
    lines = tokenize(source)
    index = 0

    def block(indent: int, depth: int) -> list[Statement]:
        nonlocal index
        statements: list[Statement] = []
        while index < len(lines):
            current = lines[index]
            if current.indent < indent:
                break
            if current.indent > indent:
                raise SyntaxIssue('Váratlan behúzás.', current.number)
            tokens = current.tokens
            kind = tokens[0]
            if kind == 'else':
                break
            index += 1
            line = current.number
            node: Statement
            if kind in LIST_COMMANDS:
                if len(tokens) != LIST_COMMANDS[kind] + 1:
                    raise SyntaxIssue(f'A(z) {kind} {LIST_COMMANDS[kind]} paramétert vár.', line)
                validate_identifier(tokens[1], line)
                for token in tokens[2:]:
                    validate_simple(token, line)
                node = Statement(kind, line, target=tokens[1], operands=tokens[2:])
            elif kind in ('mine.drill', 'mine.support', 'mine.charge') and len(tokens) == 1:
                node = Statement(kind, line)
            elif kind in ('step', 'turn') and len(tokens) == 3 and tokens[1] == ('forward' if kind == 'step' else 'by'):
                node = Statement(kind, line, validate_simple(tokens[2], line))
            elif tokens == ('mine', 'here'):
                node = Statement('mine', line)
            elif kind == 'print' and len(tokens) == 2:
                node = Statement('print', line, validate_simple(tokens[1], line))
            elif kind == 'set' and len(tokens) >= 4 and tokens[2] == 'to':
                node = Statement('set', line, target=validate_identifier(tokens[1], line), expression=parse_expression(tokens[3:], line))
            elif kind in ('if', 'while') and len(tokens) == 2:
                if depth >= 3:
                    raise SyntaxIssue('Legfeljebb három vezérlőblokk ágyazható egymásba.', line)
                node = Statement(kind, line, validate_simple(tokens[1], line))
                if index < len(lines) and lines[index].indent > indent:
                    node.body = block(lines[index].indent, depth + 1)
                if kind == 'if' and index < len(lines) and lines[index].indent == indent and lines[index].tokens == ('else',):
                    node.else_line = lines[index].number
                    node.otherwise = []
                    index += 1
                    if index < len(lines) and lines[index].indent > indent:
                        node.otherwise = block(lines[index].indent, depth + 1)
            else:
                raise SyntaxIssue('Ismeretlen vagy hiányos MineScript-utasítás.', line)
            statements.append(node)
        return statements

    result = Program(block(0, 0))
    if index != len(lines):
        raise SyntaxIssue('Az else csak a hozzá tartozó if után, azonos behúzáson állhat.', lines[index].number)
    return result
