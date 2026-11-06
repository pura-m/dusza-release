import pytest


@pytest.mark.parametrize(('expression', 'expected'), [('2 + 3', 5), ('2 - 3', -1), ('2 * 3', 6), ('2 = 2', True), ('true = false', False), ('false <> true', True), ('2 <> 2', False), ('2 < 3', True), ('3 <= 3', True), ('3 > 2', True), ('3 >= 3', True), ('true and false', False), ('true or false', True), ('not true', False), ('not false', True), ('100 * 100', 10000)])
def test_operations(run, expression, expected):
    engine = run(f'set x to {expression}\nprint x\n')
    assert engine.error is None
    assert engine.runtime.variables['x'] == expected
    assert type(engine.runtime.variables['x']) is type(expected)


def test_fixed_type_lifetime_and_case(run):
    e = run('set x to 1\nset X to true\nif true\n  set a to 3\nset x to a\nprint X\nprint x\n')
    assert e.runtime.variables == {'x': 3, 'X': True, 'a': 3}
    assert e.runtime.console == ['true', '3']


def test_nested_branches_loop_and_else_trace(run):
    e = run('set n to 0\nset go to true\nwhile go\n  set test to n = 1\n  if test\n    print n\n  else\n    print false\n  set n to n + 1\n  set go to n < 3\nprint n\n')
    assert e.runtime.console == ['false', '1', 'false', '3']
    assert e.logger.lines.count('3') == 4
    assert e.logger.lines.count('7') == 2
    assert e.reason == 'completed'


def test_no_evaluation_in_skipped_branch(run):
    e = run('if false\n  print missing\nwhile false\n  mine here\n')
    assert e.logger.text == '1\n3\nEOR\n'


def test_large_integer_print_has_no_cpython_digit_limit(run):
    engine = run('set x to 100\n' + 'set x to x * x\n' * 12 + 'print x\n')
    expected = '1' + '0' * 8192
    assert engine.runtime.console == [expected]
    assert engine.logger.lines[-2:] == ['14 print ' + expected, 'EOR']


def test_leading_zero_literal_still_within_0_to_100(run):
    engine = run('print ' + '0' * 5000 + '1\n')
    assert engine.logger.text == '1 print 1\nEOR\n'
