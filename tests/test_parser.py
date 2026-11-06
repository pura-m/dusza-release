import pytest
from core.errors import SyntaxIssue
from core.lexer import KEYWORDS, validate_identifier
from core.parser import parse
from core.serializer import serialize


@pytest.mark.parametrize('source', ['', 'mine here\n', 'set x to 3\nprint x\n', 'if true\nelse\n', 'while true\n', 'if true\n  while false\n    if true\n      print 1\n    else\n      print 0\n'])
def test_round_trip(source):
    assert serialize(parse(source)) == source


def test_independent_indentation():
    source = 'if true\n   print 1\nelse\n     while false\n        print 2\nif false\n print 3\n'
    program = parse(source)
    assert program.statements[0].else_line == 3
    assert program.statements[0].otherwise[0].body[0].line == 5
    assert parse(serialize(program)) == program


@pytest.mark.parametrize('name', sorted(KEYWORDS) + [x.upper() for x in sorted(KEYWORDS)] + ['9lives', 'árvíz', 'a_b', '', 'isThere', 'wHiLe'])
def test_bad_identifiers(name):
    with pytest.raises(SyntaxIssue):
        validate_identifier(name)


@pytest.mark.parametrize('source', ['set x to 101', 'set x to -1', 'set x to 1 + 2 * 3', 'if isThere 1', 'print 1 + 2', 'set x to (1)', 'While true', 'set x to True', 'step  forward 1', '\tprint 1', 'if true\n  else\n', 'else\n', 'print 1\n\nprint 2', 'if true\n  while true\n    if true\n      while false'])
def test_invalid_syntax(source):
    with pytest.raises(SyntaxIssue):
        parse(source)


def test_identifier_case_and_literal_bounds():
    assert len(parse('set a to 0\nset A to 100\nset a0 to 000\n').statements) == 3


def test_else_binds_nearest_same_indent():
    p = parse('if true\n  if false\n    print 1\n  else\n    print 2\nelse\n  print 3\n')
    assert p.statements[0].else_line == 6
    assert p.statements[0].body[0].else_line == 4
