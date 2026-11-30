import pytest


@pytest.mark.parametrize(('source', 'log'), [
    ('set a to 1\nset a to true', '1\n2 E_TYPE_MISMATCH\nEOR\n'),
    ('set a to missing', '1 E_UNINITIALIZED\nEOR\n'),
    ('if 1', '1 E_NON_BOOL_CONDITION\nEOR\n'),
    ('while 0', '1 E_NON_BOOL_CONDITION\nEOR\n'),
    ('if missing', '1 E_UNINITIALIZED\nEOR\n'),
    ('set a to true + missing', '1 E_BAD_OPERAND\nEOR\n'),
    ('set a to missing + true', '1 E_UNINITIALIZED\nEOR\n'),
    ('set a to true = missing', '1 E_UNINITIALIZED\nEOR\n'),
    ('set a to 0 = false', '1 E_BAD_OPERAND\nEOR\n'),
    ('set a to false and missing', '1 E_UNINITIALIZED\nEOR\n'),
    ('set a to true or missing', '1 E_UNINITIALIZED\nEOR\n'),
    ('set a to 1 and missing', '1 E_BAD_OPERAND\nEOR\n'),
    ('set a to not 1', '1 E_BAD_OPERAND\nEOR\n'),
    ('step forward true', '1 step forward true E_BAD_ARG\nEOR\n'),
    ('step forward missing', '1 step forward E_UNINITIALIZED\nEOR\n'),
    ('turn by false', '1 turn by false E_BAD_ARG\nEOR\n'),
    ('turn by missing', '1 turn by E_UNINITIALIZED\nEOR\n'),
    ('print missing', '1 print E_UNINITIALIZED\nEOR\n'),
    ('set a to isThere missing', '1 isThere E_UNINITIALIZED\nEOR\n'),
    ('set a to isThere true', '1 isThere true E_BAD_ARG\nEOR\n'),
    ('set a to isThere 3', '1 isThere 3 E_BAD_ARG\nEOR\n'),
    ('mine here', '1 mine here E_NO_GOLD\nEOR\n'),
    ('step forward 4', '1 step forward 4 E_BEDROCK_HIT\nEOR\n'),
    ('set a to 0 - 1\nturn by a', '1\n2 turn by -1 E_BAD_ARG\nEOR\n'),
    ('set a to 1\nset a to isThere 0', '1\n2 isThere 0 true E_TYPE_MISMATCH\nEOR\n'),
    ('set a to 1\nset a to false and missing', '1\n2 E_UNINITIALIZED\nEOR\n'),
])
def test_exact_error_and_first_error_stop(run, source, log):
    e = run(source + '\nprint 99\n')
    assert e.logger.text == log
    assert e.error is not None
    assert '99' not in e.runtime.console
    assert e.error.line == len(source.splitlines())


@pytest.mark.parametrize('op', ['+', '-', '*', '<', '<=', '>', '>=', 'and', 'or'])
def test_right_operand_type(run, op):
    expr = f'true {op} 1' if op in ('and', 'or') else f'1 {op} true'
    assert run(f'set a to {expr}').error.code == 'E_BAD_OPERAND'


def test_failed_assignment_does_not_create_or_replace_variable(run):
    assert 'x' not in run('set x to y').runtime.variables
    assert run('set x to 2\nset x to true').runtime.variables == {'x': 2}
