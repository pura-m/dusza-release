from core.ast_nodes import Expression, Program, Statement
from core.errors import SyntaxIssue
from core.lexer import BINARY_OPERATORS, tokenize, validate_identifier, validate_simple


def parse_expression(tokens: tuple[str, ...], line: int = 0) -> Expression:
    if len(tokens) == 1:
        return Expression('value', (validate_simple(tokens[0], line),))
    if len(tokens) == 2 and tokens[0] in ('not', 'isThere'):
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
            if kind in ('step', 'turn') and len(tokens) == 3 and tokens[1] == ('forward' if kind == 'step' else 'by'):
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
