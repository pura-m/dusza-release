"""Valódi fájlokra injektált írási, flush-, lezárási és cserehibák."""
from pathlib import Path

import pytest
from PySide6.QtWidgets import QFileDialog

from core.logger import RunLogger
from core.maze import parse_input
from core.parser import parse
from gui.main_window import MainWindow
from services import file_store
from services.execution_controller import ExecutionController


class BrokenStream:
    def __init__(self, stream, failure, terminal_only=False, close_also=False):
        self.stream = stream
        self.failure = failure
        self.terminal_only = terminal_only
        self.close_also = close_also
        self.last = ''
        self.close_count = 0

    def write(self, text):
        self.last = text
        if self.failure == 'write' and (not self.terminal_only or text == 'EOR\n'):
            raise OSError('write failed')
        return self.stream.write(text)

    def flush(self):
        if self.failure == 'flush' and (not self.terminal_only or self.last == 'EOR\n'):
            raise OSError('flush failed')
        self.stream.flush()

    def close(self):
        self.close_count += 1
        self.stream.close()
        if self.failure == 'close' or self.close_also:
            raise OSError('close failed')


@pytest.mark.parametrize('failure,terminal,action,close_also', [
    ('write', False, 'advance', False), ('flush', False, 'advance', False),
    ('write', False, 'advance', True), ('flush', False, 'advance', True),
    ('write', True, 'advance', True), ('flush', True, 'advance', False),
    ('close', True, 'advance', False), ('close', False, 'stop', False),
])
def test_log_failure_stops_once_and_next_run_recovers(app, tmp_path, failure, terminal, action, close_also):
    output = tmp_path / 'output.txt'
    controller = ExecutionController(parse_input('1 1\n>\n').maze, output)
    controller.start(parse('print 1\n' if terminal else 'print 1\nprint 2\n'), debug=True)
    stream = BrokenStream(controller.engine.logger.stream, failure, terminal, close_also)
    controller.engine.logger.stream = stream
    messages = []
    controller.message.connect(messages.append)
    getattr(controller, action)()
    assert controller.state == controller.engine.reason == 'error'
    assert not controller.active and not controller.timer.isActive()
    assert controller.engine.logger.closed and stream.stream.closed and stream.close_count == 1
    assert len(messages) == 1 and f'{failure} failed' in messages[0]
    if failure in ('write', 'flush'):
        assert controller.engine.logger.lines == (['1 print 1'] if terminal else [])
    controller.advance()
    controller.stop()
    assert len(messages) == 1 and stream.close_count == 1
    controller.start(parse('print 3\n'), debug=True)
    assert output.read_bytes() == b''
    controller.advance()
    assert controller.state == 'completed' and output.read_bytes() == b'1 print 3\nEOR\n'


def test_empty_program_start_failure_closes_stream_and_has_error_state(app, tmp_path, monkeypatch):
    logger = RunLogger(tmp_path / 'output.txt')
    stream = BrokenStream(logger.stream, 'write', close_also=True)
    logger.stream = stream
    monkeypatch.setattr('services.execution_controller.RunLogger', lambda _path: logger)
    controller = ExecutionController(parse_input('1 1\n>\n').maze, tmp_path / 'output.txt')
    with pytest.raises(OSError, match='write failed'):
        controller.start(parse(''), debug=True)
    assert controller.state == 'error' and not controller.active and not controller.timer.isActive()
    assert logger.closed and stream.stream.closed and stream.close_count == 1


def test_gui_log_error_unlocks_editors_without_success_notification(app, tmp_path):
    input_path = tmp_path / 'input.txt'
    input_path.write_text('1 1\n>\nprint 1\n', encoding='utf-8')
    window = MainWindow(input_path, tmp_path / 'output.txt')
    try:
        window.start(True)
        engine = window.controller.engine
        engine.logger.stream = BrokenStream(engine.logger.stream, 'write', terminal_only=True, close_also=True)
        window.step_action.trigger()
        assert window.controller.state == 'error' and not window.source.isReadOnly()
        assert window.editor.isEnabled() and not window.stop_action.isEnabled()
        assert window._notified_completion is not engine
        assert window.log_view.toPlainText() == '1 print 1'
        assert window.output_path.read_bytes() == b'1 print 1\n'
        assert window.game.notifications.visible[-1].kind == 'error'
    finally:
        window.close()


@pytest.mark.parametrize('exists', [False, True])
@pytest.mark.parametrize('failure', ['write', 'fsync', 'replace'])
def test_failed_save_preserves_original_and_cleans_temporary_file(tmp_path, monkeypatch, exists, failure):
    target = tmp_path / 'program.txt'
    if exists:
        target.write_bytes(b'original\n')

    def fail(*args):
        raise OSError('save failed')

    if failure == 'write':
        original = file_store.NamedTemporaryFile

        class PartialFile:
            def __init__(self, *args, **kwargs):
                self.stream = original(*args, **kwargs)
                self.name = self.stream.name

            def __enter__(self):
                return self

            def __exit__(self, *args):
                self.stream.close()

            def write(self, text):
                self.stream.write(text[:3])
                fail()

        monkeypatch.setattr(file_store, 'NamedTemporaryFile', PartialFile)
    else:
        monkeypatch.setattr(file_store.os, failure, fail)
    with pytest.raises(OSError, match='save failed'):
        file_store.save_text(target, 'replacement\n')
    assert target.exists() == exists
    if exists:
        assert target.read_bytes() == b'original\n'
    assert list(tmp_path.glob('.*.tmp')) == []


def test_atomic_save_uses_same_directory_and_preserves_utf8_lf(tmp_path, monkeypatch):
    target = tmp_path / 'saját program.txt'
    target.write_bytes(b'old')
    replace = file_store.os.replace
    replacements = []

    def inspect(source, destination):
        assert Path(source).parent == target.parent and Path(destination) == target
        assert target.read_bytes() == b'old'
        replacements.append(Path(source).read_bytes())
        replace(source, destination)

    monkeypatch.setattr(file_store.os, 'replace', inspect)
    file_store.save_text(target, 'Őű\nprint 7\n')
    assert replacements == [target.read_bytes()] == ['Őű\nprint 7\n'.encode('utf-8')]
    assert list(tmp_path.iterdir()) == [target]


@pytest.mark.parametrize('save_as', [False, True])
def test_gui_failed_save_keeps_dirty_source_path_and_original(app, tmp_path, monkeypatch, save_as):
    input_path = tmp_path / 'input.txt'
    original = b'1 1\n>\nprint 1\n'
    input_path.write_bytes(original)
    other = tmp_path / 'other.txt'
    other.write_bytes(b'existing target')
    window = MainWindow(input_path, tmp_path / 'output.txt')
    try:
        window.source.replace_source('print 2\n')
        monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *_: (str(other), ''))

        def fail(*_):
            raise PermissionError('target is locked')

        monkeypatch.setattr(file_store.os, 'replace', fail)
        assert not window.save_file(save_as)
        assert window.input_path == input_path and window.saved_source == 'print 1\n'
        assert window.isWindowModified() and window.source.toPlainText() == 'print 2\n'
        assert input_path.read_bytes() == original and other.read_bytes() == b'existing target'
        assert list(tmp_path.glob('.*.tmp')) == []
    finally:
        window.saved_source = window.source.toPlainText()
        window.close()
