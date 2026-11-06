import pytest
from core.editor import BlockDocument
from core.errors import SyntaxIssue
from core.parser import parse


def node(source):
    return parse(source).statements[0]


def test_non_linear_edit_and_subtree_delete():
    d = BlockDocument()
    d.insert(node('while megy'))
    d.insert(node('print count'), 1, 'after')
    d.insert(node('if arany\nelse\n'), 1, 'body')
    d.insert(node('step forward 1'), 2, 'else')
    d.insert(node('set megy to true'), 1, 'before')
    assert d.source == 'set megy to true\nwhile megy\n  if arany\n  else\n    step forward 1\nprint count\n'
    d.delete(2)
    assert d.source == 'set megy to true\nprint count\n'
    d.undo()
    assert 'step forward 1' in d.source
    d.redo()
    assert 'while' not in d.source


def test_depth_limit_and_transaction_rollback():
    d = BlockDocument('while true\n  if true\n    if true\n')
    original = d.source
    with pytest.raises(SyntaxIssue):
        d.insert(node('while false'), 3, 'body')
    assert d.source == original and not d.undo_stack
    d.insert(node('print 1'), 3, 'body')
    assert '      print 1' in d.source


def test_update_keeps_both_branches():
    d = BlockDocument('if x\n  print 1\nelse\n  print 2\n')
    d.update(1, node('if true'))
    assert d.source == 'if true\n  print 1\nelse\n  print 2\n'
    d.clear()
    assert d.source == ''
    d.undo()
    assert 'else' in d.source


def test_invalid_direct_ast_rejected():
    d = BlockDocument()
    candidate = node('set x to 1')
    candidate.target = 'WHILE'
    with pytest.raises(SyntaxIssue):
        d.insert(candidate)
    assert d.source == ''
