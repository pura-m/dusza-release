"""Végzetes bányahibák: tényleges folyamatkilépés, napló és mentetlen forrás megőrzése."""
from pathlib import Path
import os
import subprocess
import sys

import pytest
from PySide6.QtCore import QSettings

from core.maze import parse_input, read_input
from core.mining import MiningRules
from core.parser import parse
from gui.main_window import MainWindow
from services.execution_controller import ExecutionController

ROOT = Path(__file__).resolve().parents[1]


def input_text(kind):
    if kind == 'collapse':
        return MiningRules().header() + '\n3 3\n..#\n>r.\n..#\nmine.drill\nprint 99\n'
    return MiningRules(energy=1).header() + '\n1 2\n>.\nturn by 1\nprint 99\n'


@pytest.mark.parametrize('kind,code', [('collapse', 'E_COLLAPSE'), ('energy', 'E_NO_ENERGY')])
@pytest.mark.parametrize('mode', ['running', 'debug', 'manual'])
def test_actual_gui_process_exits_with_code_one_and_keeps_log(tmp_path, kind, code, mode):
    source = tmp_path / 'input.txt'
    source.write_text(input_text(kind), encoding='utf-8')
    output = tmp_path / 'output.txt'
    output.write_text('previous log\n', encoding='utf-8')
    script = '''
from pathlib import Path
import sys
from PySide6.QtCore import QSettings, QTimer
from gui import main_window
from main import main
base = main_window.MainWindow
class AutoWindow(base):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        QTimer.singleShot(0, self.exercise)
    def exercise(self):
        mode, kind = sys.argv[3:5]
        if mode == 'manual':
            self.manual('drill' if kind == 'collapse' else 'left')
        elif mode == 'debug':
            self.start(True)
            self.step()
        else:
            self.controller.timer.setInterval(1)
            self.start(False)
    def can_discard(self):
        raise AssertionError('Fatal shutdown must not wait for a dialog.')
main_window.MainWindow = AutoWindow
main_window.QSettings = lambda *_: QSettings(str(Path(sys.argv[1]).with_suffix('.ini')), QSettings.Format.IniFormat)
main_window.recovery_directory = lambda: Path(sys.argv[1]).parent / 'recovery'
raise SystemExit(main(sys.argv[1:3]))
'''
    result = subprocess.run([sys.executable, '-X', 'utf8', '-c', script, str(source), str(output), mode, kind],
                            cwd=ROOT, env={**os.environ, 'QT_QPA_PLATFORM': 'offscreen'},
                            capture_output=True, timeout=25)
    assert result.returncode == 1, result.stderr.decode('utf-8', errors='replace')
    assert code.encode() in result.stderr
    assert source.read_text(encoding='utf-8') == input_text(kind)
    if mode == 'manual':
        assert output.read_text() == 'previous log\n'
    else:
        expected = '1 mine.drill collapsed=2:2 E_COLLAPSE\nEOR\n' if kind == 'collapse' else '1 turn by 1 E_NO_ENERGY\nEOR\n'
        assert output.read_text() == expected


@pytest.mark.parametrize('kind,code', [('collapse', 'E_COLLAPSE'), ('energy', 'E_NO_ENERGY')])
def test_quiet_fatal_exit_code_and_silent_log(tmp_path, kind, code):
    source, output = tmp_path / 'input.txt', tmp_path / 'output.txt'
    source.write_text(input_text(kind), encoding='utf-8')
    result = subprocess.run([sys.executable, str(ROOT / 'main.py'), '-q', str(source), str(output)],
                            capture_output=True, timeout=15)
    assert result.returncode == 1 and result.stdout == result.stderr == b''
    assert output.read_text().endswith(code + '\nEOR\n')
    assert 'print' not in output.read_text()


def test_fatal_signal_arrives_after_log_has_closed(app, tmp_path):
    document = parse_input(input_text('collapse'))
    output = tmp_path / 'output.txt'
    controller = ExecutionController(document.maze, output)
    controller.start(parse(document.source), debug=True)
    observed = []
    controller.fatal_error.connect(lambda message: observed.append(
        (message, controller.engine.logger.closed, output.read_text())))
    controller.advance()
    assert len(observed) == 1 and observed[0][1]
    assert observed[0][2] == '1 mine.drill collapsed=2:2 E_COLLAPSE\nEOR\n'
    controller.advance()
    assert len(observed) == 1


def test_dirty_source_is_recovered_and_can_be_opened_after_restart(app, tmp_path, monkeypatch):
    source = tmp_path / 'input.txt'
    original = input_text('collapse')
    source.write_text(original, encoding='utf-8')
    settings = QSettings(str(tmp_path / 'state.ini'), QSettings.Format.IniFormat)
    exits = []
    monkeypatch.setattr('gui.main_window.QApplication.exit', exits.append)
    monkeypatch.setattr('gui.main_window.recovery_directory', lambda: tmp_path / 'recovery')
    window = MainWindow(source, tmp_path / 'output.txt', settings_store=settings)
    window.show()
    window.source.replace_source('mine.drill\nprint 42\n')
    monkeypatch.setattr(window, 'can_discard', lambda: pytest.fail('Unexpected save dialog'))
    window.start(True)
    window.step()
    recovered = window.recovery_path
    assert exits == [1] and not window.isVisible()
    assert source.read_text(encoding='utf-8') == original
    assert read_input(recovered).source == 'mine.drill\nprint 42\n'
    assert read_input(recovered).maze == read_input(source).maze
    window.shutdown_on_fatal_error('duplicate')
    assert exits == [1] and len(list((tmp_path / 'recovery').glob('*.txt'))) == 1
    reopened = MainWindow(source, tmp_path / 'next-log.txt', settings_store=settings)
    try:
        assert reopened.recovery_action.isEnabled()
        reopened.recovery_action.trigger()
        assert reopened.input_path == recovered
        assert reopened.source.toPlainText() == 'mine.drill\nprint 42\n'
    finally:
        reopened.close()
        window.close()


def test_recovery_write_failure_still_exits_and_reports_problem(app, tmp_path, monkeypatch, capsys):
    source = tmp_path / 'input.txt'
    source.write_text(input_text('energy'), encoding='utf-8')
    exits = []
    monkeypatch.setattr('gui.main_window.QApplication.exit', exits.append)
    monkeypatch.setattr('gui.main_window.recovery_directory', lambda: source)  # Existing file, not a directory.
    window = MainWindow(source, tmp_path / 'output.txt')
    window.show()
    window.source.replace_source('turn by 1\nprint 42\n')
    window.manual('left')
    assert exits == [1] and not window.isVisible()
    assert window.recovery_path is None
    assert 'mentése sikertelen' in capsys.readouterr().err
    assert source.read_text(encoding='utf-8') == input_text('energy')
    window.close()


def test_nonfatal_runtime_error_keeps_ide_open(app, tmp_path, monkeypatch):
    source = tmp_path / 'input.txt'
    source.write_text('1 1\n>\nstep forward 1\n', encoding='utf-8')
    monkeypatch.setattr('gui.main_window.QApplication.exit', lambda _: pytest.fail('Unexpected exit'))
    window = MainWindow(source, tmp_path / 'output.txt')
    window.show()
    try:
        window.start(True)
        window.step()
        assert window.isVisible() and window.exit_code == 0
        assert window.controller.engine.error.code == 'E_BEDROCK_HIT'
    finally:
        window.close()


def test_fatal_shutdown_still_happens_when_terminal_log_write_fails(app, tmp_path, monkeypatch, capsys):
    source = tmp_path / 'input.txt'
    source.write_text(input_text('collapse'), encoding='utf-8')
    exits = []
    monkeypatch.setattr('gui.main_window.QApplication.exit', exits.append)
    window = MainWindow(source, tmp_path / 'output.txt')
    window.show()
    window.start(True)
    logger = window.controller.engine.logger
    write = logger.write

    def fail_at_end(line):
        if line == 'EOR':
            raise OSError('disk failure')
        write(line)

    monkeypatch.setattr(logger, 'write', fail_at_end)
    window.step()
    assert exits == [1] and not window.isVisible()
    assert logger.closed and not window.controller.timer.isActive()
    assert (tmp_path / 'output.txt').read_text() == '1 mine.drill collapsed=2:2 E_COLLAPSE\n'
    error = capsys.readouterr().err
    assert 'E_COLLAPSE' in error and 'disk failure' in error
    window.close()
