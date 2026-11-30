from pathlib import Path

import pytest

from core.errors import SyntaxIssue
from core.interpreter import Interpreter
from core.logger import RunLogger
from core.maze import parse_input, read_input
from core.parser import parse
from core.runtime import ListValue, value_text
from core.serializer import serialize


def execute(source, logger=None):
    engine = Interpreter(parse(source), parse_input('1 2\n>.\n').maze, logger)
    engine.run()
    return engine


def test_lists_grow_beyond_named_variables_and_literal_bound():
    engine = execute('list.new route\nset i to 0\nset bound to 100 + 50\nset more to true\n'
                     'while more\n  list.append route i\n  set i to i + 1\n  set more to i < bound\n'
                     'set n to list.length route\nprint n\n')
    assert engine.reason == 'completed'
    assert engine.runtime.console == ['150']
    assert engine.runtime.variables['route'].items == tuple(range(150))
    assert engine.count < 1000


def test_value_copy_mutation_removal_and_empty_list():
    engine = execute('list.new a\nlist.append a 3\nlist.append a 8\nset b to a\n'
                     'list.set b 0 9\nlist.remove a 0\nprint a\nprint b\n'
                     'list.clear b\nset n to list.length b\nprint b\nprint n\n')
    assert engine.reason == 'completed'
    assert engine.runtime.console == ['[8]', '[9,8]', '[]', '0']
    assert engine.runtime.variables['b'].item_type is int


@pytest.mark.parametrize('operation', ['list.clear a', 'list.remove a 0', 'list.new a'])
def test_emptying_does_not_reset_element_type(operation):
    engine = execute(f'list.new a\nlist.append a true\n{operation}\nlist.append a 1\n')
    assert engine.error.code == 'E_LIST_TYPE'
    assert engine.runtime.variables['a'] == ListValue((), bool)


@pytest.mark.parametrize('source,error', [
    ('list.append missing 1', 'E_UNINITIALIZED'),
    ('set a to 1\nlist.append a 2', 'E_NOT_LIST'),
    ('list.new a\nset x to list.get a 0', 'E_LIST_INDEX'),
    ('list.new a\nlist.append a 1\nlist.remove a true', 'E_LIST_INDEX'),
    ('list.new a\nlist.append a 1\nset i to 0 - 1\nlist.set a i 2', 'E_LIST_INDEX'),
    ('list.new a\nlist.append a 1\nlist.set a 1 2', 'E_LIST_INDEX'),
    ('list.new a\nlist.append a 1\nlist.append a false', 'E_LIST_TYPE'),
    ('list.new a\nlist.append a a', 'E_LIST_TYPE'),
    ('set a to 1\nlist.new a', 'E_TYPE_MISMATCH'),
    ('list.new a\nset a to 1', 'E_TYPE_MISMATCH'),
    ('list.new a\nif a\n  print 1', 'E_NON_BOOL_CONDITION'),
    ('list.new a\nset n to a + 1', 'E_BAD_OPERAND'),
    ('list.new a\nset n to a = a', 'E_BAD_OPERAND'),
    ('list.new a\nstep forward a', 'E_BAD_ARG'),
    ('list.new a\nset n to isThere a', 'E_BAD_ARG'),
    ('list.new a\nlist.append a 1\nlist.new b\nlist.append b true\nset a to b', 'E_TYPE_MISMATCH'),
])
def test_list_failures_are_reported_and_terminated(source, error):
    engine = execute(source)
    assert engine.error.code == error
    assert engine.logger.lines[-1] == 'EOR'
    assert engine.logger.lines[-2].endswith(error)


def test_failed_list_edit_keeps_original_and_logs_evaluated_operands():
    engine = execute('list.new a\nlist.append a 7\nset i to 0\nlist.set a i false\n')
    assert value_text(engine.runtime.variables['a']) == '[7]'
    assert engine.logger.lines[-2] == '4 list.set a 0 false E_LIST_TYPE'


def test_list_logs_are_flushed_per_step_and_stop_has_no_eor(tmp_path):
    path = tmp_path / 'log.txt'
    engine = Interpreter(parse('list.new ut\nlist.append ut 3\nset n to list.length ut\n'
                               'set irany to list.get ut 0\nprint ut\n'),
                         parse_input('1 1\n>\n').maze, RunLogger(path))
    expected = ['1 list.new ut', '2 list.append ut 3', '3 list.length ut 1',
                '4 list.get ut 0 3', '5 print [3]']
    for i, line in enumerate(expected):
        engine.step()
        assert path.read_text().splitlines() == expected[:i+1] + (['EOR'] if i == 4 else [])
    stopped = Interpreter(parse('list.new ut\nlist.append ut 1\n'), engine.robot.maze, RunLogger(path))
    stopped.step()
    stopped.stop()
    assert path.read_bytes() == b'1 list.new ut\n'


def test_all_extensions_roundtrip_with_nested_blocks_and_legacy_names():
    source = ('set list to 3\nset energy to 2\nset drill to list + energy\nlist.new route\n'
              'if true\n  list.append route drill\n  list.set route 0 energy\n'
              'else\n  list.remove route 0\nset n to list.length route\nset x to list.get route 0\n'
              'list.clear route\nmine.drill\nmine.support\nset x to mine.energy\n'
              'set x to mine.scan\nset x to mine.supports\nset danger to mine.risk\n')
    assert serialize(parse(source)) == source


@pytest.mark.parametrize('source', ['list.new', 'list.append a', 'list.set a 0', 'list.remove a 0 1',
                                     'list.clear a 0', 'list.new 1bad', 'list.append a 101',
                                     'set n to list.get a', 'set n to list.length',
                                     'set n to mine.energy 1', 'mine.drill 1', 'List.new a'])
def test_invalid_extension_syntax(source):
    with pytest.raises(SyntaxIssue):
        parse(source)


def test_list_example_file_and_help_example():
    from gui.round2_help import LIST_EXAMPLE
    for source in (LIST_EXAMPLE, read_input(Path('examples/input_lists.txt')).source):
        engine = execute(source)
        assert engine.reason == 'completed'
        assert engine.runtime.console == ['7', '2', '[7,10]']
