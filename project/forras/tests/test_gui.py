from pathlib import Path
import time
import pytest

from PySide6.QtCore import QTimer, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QDialog, QFileDialog

from core.editor import locate
from core.parser import parse
from gui.block_widgets import BlockDialog
from gui.main_window import MainWindow

ROOT = Path(__file__).resolve().parents[1]


def close_clean(window):
    window.saved_source = window.document.source
    window.close()


def test_dialog_validates_keywords_operands_and_unknown_variables(app):
    d = BlockDialog('set')
    for invalid in ['while', '9lives', 'IsThErE', 'a_b', 'aranyé']:
        d.target.setText(invalid)
        assert not d.save_button.isEnabled()
    d.target.setText('megy')
    d.operator.setCurrentIndex(d.operator.findData('not'))
    d.first.setText('fal')
    assert d.save_button.isEnabled() and d.result_node.expression.operands == ('fal',)
    d.first.setText('101')
    assert not d.save_button.isEnabled()
    d.first.setText('100')
    assert d.save_button.isEnabled()  # runtime catches non-boolean, not the editor
    d.close()


def test_dialog_single_token_fields_cannot_inject_expression_or_lines(app):
    dialog = BlockDialog('set')
    for token in ['1 + 2', '1\nprint 2', 'isThere 1']:
        dialog.first.setText(token)
        assert not dialog.save_button.isEnabled()
    dialog.first.setText('1')
    dialog.target.setText('x to 1\nprint 2\nset y')
    assert not dialog.save_button.isEnabled()
    dialog.close()


def test_real_dialog_add_edit_delete_sync_undo(app, tmp_path):
    window = MainWindow(ROOT / 'examples/input_video.txt', tmp_path / 'output.txt')
    window.show()
    app.processEvents()

    def fill_while():
        dialog = app.activeModalWidget()
        assert isinstance(dialog, BlockDialog)
        dialog.first.setText('megy')
        QTest.mouseClick(dialog.save_button, Qt.MouseButton.LeftButton)

    QTimer.singleShot(0, fill_while)
    window.editor.add_dialog('while')
    assert window.document.source == 'while megy\n'
    assert window.source.toPlainText() == 'while megy\n'
    window.editor.tree.setCurrentItem(window.editor.tree.topLevelItem(0))
    window.editor.position.setCurrentIndex(window.editor.position.findData('before'))

    def fill_set():
        dialog = app.activeModalWidget()
        dialog.target.setText('megy')
        dialog.first.setText('true')
        QTest.mouseClick(dialog.save_button, Qt.MouseButton.LeftButton)

    QTimer.singleShot(0, fill_set)
    window.editor.add_dialog('set')
    assert window.document.source == 'set megy to true\nwhile megy\n'
    window.editor.tree.setCurrentItem(window.editor.tree.topLevelItem(0))
    window.editor.delete_selected()
    assert window.document.source == 'while megy\n'
    window.undo()
    assert window.document.source.startswith('set megy')
    window.redo()
    assert window.document.source == 'while megy\n'
    close_clean(window)


def test_debug_live_log_sensor_manual_and_reset(app, tmp_path):
    output = tmp_path / 'out.txt'
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', output)
    window.show()
    window.debug_action.trigger()
    assert window.controller.state == 'debug'
    assert window.source.extraSelections()[0].cursor.blockNumber() == 0
    window.step_action.trigger()
    assert output.read_bytes() == b'1\n'
    assert window.variables.item(0, 0).text() == 'count'
    assert window.variables.item(0, 2).text() == '0'
    assert not window.editor.isEnabled()
    robot = window.controller.robot
    known = set(robot.discovered)
    window.refresh()
    assert robot.discovered == known
    QTest.mouseClick(window.manual_buttons['forward'], Qt.MouseButton.LeftButton)
    assert window.controller.state == 'manual' and robot.col == 1
    assert output.read_bytes() == b'1\n'
    QTest.mouseClick(window.manual_buttons['forward'], Qt.MouseButton.LeftButton)
    assert robot.col == 2 and output.read_bytes() == b'1\n'
    window.reset_action.trigger()
    assert window.controller.robot.col == 0 and window.variables.rowCount() == 0
    window.close()


def test_timer_execution_pause_resume_repeat_and_limit(app, tmp_path):
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', tmp_path / 'o')
    window.show()
    window.speed.setCurrentIndex(0)
    window.run_action.trigger()
    window.pause_action.trigger()
    assert window.controller.state == 'paused' and window.step_action.isEnabled()
    window.step_action.trigger()
    assert window.controller.engine.count == 1
    window.pause_action.trigger()
    deadline = time.monotonic() + 10
    while window.controller.active and time.monotonic() < deadline:
        app.processEvents()
    assert window.controller.state == 'completed'
    assert window.console.toPlainText() == '4'
    assert window.controller.robot.gold == 4
    log = window.controller.engine.logger.text
    window.debug_action.trigger()
    assert window.controller.robot.gold == 0 and window.controller.engine.runtime.variables == {}
    while window.controller.active:
        window.step_action.trigger()
    assert window.controller.engine.logger.text == log
    window.document.insert(parse('while true\n  print 1\n').statements[0])
    window.editor.rebuild()
    window.document_changed()
    window.start(False)
    deadline = time.monotonic() + 20
    while window.controller.active and time.monotonic() < deadline:
        app.processEvents()
    assert window.controller.state == 'limit'
    assert 'INSTRUCTION_COUNT_LIMIT_EXCEEDED' in window.game.notifications.visible[-1].text
    close_clean(window)


def test_error_highlight_and_save_original_map(app, tmp_path):
    input_file = tmp_path / 'input.txt'
    input_file.write_text('1 3\n>@.\nstep forward 1\nmine here\nmine here\n', encoding='utf-8')
    window = MainWindow(input_file, tmp_path / 'out')
    window.start(True)
    for _ in range(3):
        window.controller.advance()
    assert 'E_NO_GOLD' in window.game.notifications.visible[-1].text
    assert window.source.extraSelections()[0].cursor.blockNumber() == 2
    assert window.save_file()
    assert input_file.read_text().startswith('1 3\n>@.\n')
    window.close()


def test_empty_program_and_unwritable_output(app, tmp_path):
    window = MainWindow(ROOT / 'examples/input_video.txt', tmp_path / 'missing' / 'out')
    window.start(True)
    assert 'nem hozható létre' in window.game.notifications.visible[-1].text
    window.controller.output_path = tmp_path / 'out'
    window.start(True)
    assert window.controller.state == 'completed'
    assert (tmp_path / 'out').read_bytes() == b'EOR\n'
    window.close()


@pytest.mark.parametrize('action', ['stop', 'reset', 'close', 'open'])
@pytest.mark.parametrize('steps', [0, 2])
def test_abandoned_debug_keeps_only_executed_lines(app, tmp_path, monkeypatch, action, steps):
    input_path, output = tmp_path / 'input.txt', tmp_path / 'output.txt'
    input_path.write_text('1 1\n>\nprint 0\nprint false\nprint 2\n', encoding='utf-8')
    output.write_bytes(b'previous run\nEOR\n')
    window = MainWindow(input_path, output)
    try:
        window.debug_action.trigger()
        engine = window.controller.engine
        assert output.read_bytes() == b''
        expected = b''
        for entry in [b'1 print 0\n', b'2 print false\n'][:steps]:
            window.step_action.trigger()
            expected += entry
            assert output.read_bytes() == expected
            assert window.log_view.toPlainText() == expected.decode().rstrip('\n')
        assert not engine.done and not engine.logger.closed
        if action == 'open':
            other = tmp_path / 'other.txt'
            other.write_text('1 1\n>\nprint 9\n', encoding='utf-8')
            monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *_: (str(other), ''))
            window.open_file()
            assert window.input_path == other
        elif action == 'close':
            window.close()
        else:
            getattr(window, action + '_action').trigger()
        app.processEvents()
        assert engine.done and engine.reason == 'stopped'
        assert engine.logger.closed and engine.logger.stream.closed
        assert engine.count == steps and not window.controller.timer.isActive()
        assert output.read_bytes() == expected
    finally:
        window.close()


@pytest.mark.parametrize('stop_first', [False, True])
def test_new_debug_run_overwrites_partial_log(app, tmp_path, stop_first):
    input_path, output = tmp_path / 'input.txt', tmp_path / 'output.txt'
    input_path.write_text('1 1\n>\nprint 0\nprint false\n', encoding='utf-8')
    window = MainWindow(input_path, output)
    try:
        window.debug_action.trigger()
        window.step_action.trigger()
        previous = window.controller.engine
        if stop_first:
            window.stop_action.trigger()
        assert output.read_bytes() == b'1 print 0\n'
        window.debug_action.trigger()
        assert output.read_bytes() == b'' and window.log_view.toPlainText() == ''
        assert previous.logger.text == '1 print 0\n' and previous.logger.stream.closed
        window.step_action.trigger()
        assert output.read_bytes() == b'1 print 0\n'
        window.step_action.trigger()
        assert output.read_bytes() == b'1 print 0\n2 print false\nEOR\n'
        assert window.controller.state == 'completed'
    finally:
        window.close()


def test_timer_log_is_readable_while_paused_and_resume_appends(app, tmp_path):
    input_path, output = tmp_path / 'input.txt', tmp_path / 'output.txt'
    input_path.write_text('1 1\n>\nprint 0\nprint false\nprint 2\n', encoding='utf-8')
    window = MainWindow(input_path, output)
    snapshots = []

    def inspect_step():
        engine = window.controller.engine
        if engine is not None and engine.count > len(snapshots):
            snapshots.append(output.read_bytes())
            if engine.count == 1:
                window.pause_action.trigger()

    def wait_until(predicate):
        deadline = time.monotonic() + 5
        while not predicate() and time.monotonic() < deadline:
            QTest.qWait(10)
        assert predicate()

    window.controller.changed.connect(inspect_step)
    try:
        window.controller.timer.setInterval(10)
        window.run_action.trigger()
        assert output.read_bytes() == b''
        wait_until(lambda: window.controller.state == 'paused')
        assert snapshots == [b'1 print 0\n']
        assert not window.controller.engine.logger.closed
        QTest.qWait(30)
        assert output.read_bytes() == b'1 print 0\n'
        window.pause_action.trigger()
        wait_until(lambda: window.controller.state == 'completed')
        assert snapshots == [b'1 print 0\n', b'1 print 0\n2 print false\n',
                             b'1 print 0\n2 print false\n3 print 2\nEOR\n']
    finally:
        window.close()
