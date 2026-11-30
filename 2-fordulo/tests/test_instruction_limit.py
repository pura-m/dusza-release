def test_empty(run):
    e = run('')
    assert e.count == 0 and e.logger.text == 'EOR\n'


def test_exactly_1000_completes(run):
    e = run('print 1\n' * 1000)
    assert e.count == 1000 and e.reason == 'completed'
    assert len(e.logger.lines) == 1001 and e.logger.lines[-1] == 'EOR'


def test_1001_is_not_executed(run):
    e = run('print 1\n' * 1000 + 'mine here\n')
    assert e.error is None and e.reason == 'limit'
    assert len(e.logger.lines) == 1001 and e.logger.lines[-1] == 'INSTRUCTION_COUNT_LIMIT_EXCEEDED'
    assert len(e.runtime.console) == 1000


def test_empty_infinite_loop_is_counted(run):
    e = run('while true\n')
    assert e.count == 1000 and e.logger.lines[:-1] == ['1'] * 1000


def test_error_at_1000_takes_precedence(run):
    e = run('print 1\n' * 999 + 'mine here\nprint 2\n')
    assert e.count == 1000 and e.reason == 'error' and e.logger.lines[-1] == 'EOR'


def test_limit_before_final_false_while_check(run):
    e = run('set n to 0\nset go to true\nset limit to 100 * 3\nset limit to limit + 32\nwhile go\n  set n to n + 1\n  set go to n < limit\n')
    assert e.reason == 'limit'  # 4 + 332*3 = 1000; a záró feltétel már az 1001. lenne.
    assert e.runtime.variables['n'] == 332


def test_final_false_while_check_exactly_at_1000(run):
    e = run('print 0\n' * 96 + 'set n to 0\nset go to true\nset limit to 100 * 3\nwhile go\n  set n to n + 1\n  set go to n < limit\n')
    assert e.count == 1000 and e.reason == 'completed'
    assert e.logger.lines[-2:] == ['100', 'EOR']


def test_else_counts_as_instruction(run):
    e = run('print 0\n' * 998 + 'if false\nelse\n  mine here\n')
    assert e.error is None and e.count == 1000 and e.reason == 'limit'
    assert e.logger.lines[-2:] == ['1000', 'INSTRUCTION_COUNT_LIMIT_EXCEEDED']
