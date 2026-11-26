from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QFileDialog, QMessageBox

from core.maze import read_input
from core.parser import parse
from gui.main_window import MainWindow
from gui.source_view import SourceView

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def window(app, tmp_path):
    input_file = tmp_path / 'input.txt'
    input_file.write_text('1 3\n>@.\n', encoding='utf-8')
    widget = MainWindow(input_file, tmp_path / 'output.txt')
    widget.show()
    app.processEvents()
    yield widget
    widget.saved_source = widget.source.toPlainText()
    widget.close()


def test_default_blocks_and_optional_text_editor_typing_and_first_step(window):
    assert window.editor_tabs.currentWidget() is window.block_page
    assert window.editor.isVisible()
    tabs = window.editor_tabs.tabBar()
    QTest.mouseClick(tabs, Qt.MouseButton.LeftButton, pos=tabs.tabRect(1).center())
    assert window.editor_tabs.currentWidget() is window.source
    assert not window.source.isReadOnly()
    QTest.keyClicks(window.source, 'print 7')
    assert window.document.source == 'print 7'
    assert window.editor.tree.topLevelItem(0).text(1) == 'print 7'
    window.step_action.trigger()
    assert window.console.toPlainText() == '7'
    assert window.output_path.read_bytes() == b'1 print 7\nEOR\n'


@pytest.mark.parametrize('invalid', ['print', 'set while to 1', 'print 101', 'if true\n  if true\n    if true\n      if true'])
def test_invalid_buffer_never_runs_previous_valid_program(window, invalid):
    window.source.replace_source('print 7\n')
    window.step()
    previous_log = window.output_path.read_bytes()
    window.source.replace_source(invalid)
    assert window.syntax_error is not None
    assert not window.run_action.isEnabled()
    assert not window.editor_tabs.isTabEnabled(window.editor_tabs.indexOf(window.block_page))
    assert window.editor_tabs.currentWidget() is window.source
    assert not window.start(False)
    assert window.output_path.read_bytes() == previous_log
    assert window.source.toPlainText() == invalid
    window.source.replace_source('print 8\n')
    assert window.syntax_error is None
    assert window.editor_tabs.isTabEnabled(window.editor_tabs.indexOf(window.block_page))
    window.step()
    assert window.console.toPlainText() == '8'
    assert window.output_path.read_bytes() == b'1 print 8\nEOR\n'


def test_partial_source_saves_reopens_and_requires_discard_confirmation(window, monkeypatch):
    text = 'set count to\n'
    window.source.replace_source(text)
    assert window.isWindowModified()
    monkeypatch.setattr(QMessageBox, 'exec', lambda dialog: 0)
    assert not window.can_discard()
    assert window.save_file()
    assert not window.isWindowModified()
    assert read_input(window.input_path).source == text
    assert window.input_path.read_text(encoding='utf-8').startswith('1 3\n>@.\n')
    reopened = MainWindow(window.input_path, window.output_path)
    assert reopened.source.toPlainText() == text
    assert reopened.syntax_error is not None
    assert reopened.editor_tabs.currentWidget() is reopened.source
    assert reopened.can_discard()
    reopened.close()


def test_text_block_roundtrip_and_shared_undo_preserve_original_line_numbers(window):
    raw = 'set x to 1\nif true\n    print x\n'
    window.source.replace_source(raw)
    assert window.document.program.statements[1].body[0].line == 3
    window.start(True)
    while window.controller.active:
        window.step()
    assert window.output_path.read_bytes() == b'1\n2\n3 print 1\nEOR\n'
    window.editor_tabs.setCurrentWidget(window.block_page)
    window.editor.apply(lambda: window.document.insert(parse('print 2').statements[0]))
    canonical = window.source.toPlainText()
    assert canonical == 'set x to 1\nif true\n  print x\nprint 2\n'
    assert window.document.source == canonical
    window.undo_action.trigger()
    assert window.source.toPlainText() == raw
    assert window.document.program.statements[1].body[0].line == 3
    window.redo_action.trigger()
    assert window.source.toPlainText() == canonical
    window.focus_code()
    QTest.keyClick(window.source, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert window.source.toPlainText() == raw


def test_typing_keeps_cursor_and_invalid_undo_redo(window):
    window.focus_code()
    QTest.keyClicks(window.source, 'print 1')
    cursor = window.source.textCursor()
    cursor.setPosition(2)
    window.source.setTextCursor(cursor)
    QTest.keyClicks(window.source, 'x')
    assert window.source.toPlainText() == 'prxint 1'
    assert window.source.textCursor().position() == 3
    assert window.syntax_error is not None
    window.undo()
    assert window.source.toPlainText() == 'print 1'
    assert window.syntax_error is None
    window.redo()
    assert window.source.toPlainText() == 'prxint 1'
    assert window.syntax_error is not None


def test_sensor_typed_character_by_character_then_switched_to_blocks(window, app):
    window.activateWindow()
    window.focus_code()
    QTest.qWait(20)
    text = 'set arany to isThere'
    for length, char in enumerate(text, 1):
        assert app.focusWidget() is window.source
        QTest.keyClicks(app.focusWidget(), char)
        app.processEvents()
        assert window.source.toPlainText() == text[:length]
        assert window.source.textCursor().position() == length
    assert window.syntax_error is not None
    assert 'paraméter' in window.banner.text()
    assert 'változónév' not in window.banner.text()
    assert not window.run_action.isEnabled()
    QTest.keyClicks(window.source, ' 2')
    assert window.syntax_error is None
    assert window.document.program.statements[0].expression.operator == 'isThere'
    assert window.editor.tree.topLevelItem(0).text(1) == 'set arany to isThere 2'
    window.editor_tabs.setCurrentWidget(window.block_page)
    window.editor.tree.setCurrentItem(window.editor.tree.topLevelItem(0))
    errors = []

    def inspect():
        dialog = app.activeModalWidget()
        try:
            assert dialog.target.text() == 'arany'
            assert dialog.operator.currentData() == 'isThere'
            assert dialog.first.text() == '2'
        except BaseException as exc:
            errors.append(exc)
        finally:
            dialog.reject()

    from PySide6.QtCore import QTimer
    QTimer.singleShot(0, inspect)
    window.editor.edit_dialog()
    if errors:
        raise errors[0]
    window.step()
    assert window.controller.engine.runtime.variables['arany'] is True
    assert window.output_path.read_bytes() == b'1 isThere 2 true\nEOR\n'


def test_autoindent_selection_indent_and_undo(app):
    editor = SourceView(editable=True)
    editor.show()
    QTest.keyClicks(editor, 'if true')
    QTest.keyClick(editor, Qt.Key.Key_Return)
    QTest.keyClicks(editor, 'print 1')
    QTest.keyClick(editor, Qt.Key.Key_Return)
    QTest.keyClick(editor, Qt.Key.Key_Backtab)
    QTest.keyClicks(editor, 'else')
    QTest.keyClick(editor, Qt.Key.Key_Return)
    QTest.keyClicks(editor, 'print 2')
    original = 'if true\n  print 1\nelse\n  print 2'
    assert editor.toPlainText() == original
    assert len(parse(original).statements[0].otherwise) == 1
    editor.selectAll()
    QTest.keyClick(editor, Qt.Key.Key_Tab)
    assert editor.toPlainText() == '  if true\n    print 1\n  else\n    print 2'
    QTest.keyClick(editor, Qt.Key.Key_Backtab)
    assert editor.toPlainText() == original
    editor.undo()
    assert editor.toPlainText().startswith('  if true')
    editor.close()


def test_execution_locks_both_editors_and_manual_control_unlocks(window):
    window.source.replace_source('step forward 1\nmine here\n')
    window.start(True)
    assert window.source.isReadOnly() and not window.editor.isEnabled()
    assert not window.undo_action.isEnabled()
    QTest.keyClicks(window.source, 'print 2')
    assert window.source.toPlainText() == 'step forward 1\nmine here\n'
    window.step()
    assert window.controller.robot.col == 1
    window.manual('mine')
    assert window.controller.robot.gold == 1
    assert not window.source.isReadOnly() and window.editor.isEnabled()
    assert window.output_path.read_bytes() == b'1 step forward 1\n'


def test_open_invalid_source_resets_undo_and_uses_new_map(window, tmp_path, monkeypatch):
    filename = tmp_path / 'new.txt'
    filename.write_text('2 2\n>.\n.@\nprint\n', encoding='utf-8')
    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *args: (str(filename), ''))
    window.open_file()
    assert window.source.toPlainText() == 'print\n'
    assert window.syntax_error is not None
    assert not window.undo_action.isEnabled()
    assert window.controller.maze.rows == 2
    assert not window.isWindowModified()


def test_source_clear_is_undoable_and_does_not_reset_cursor_on_save(window):
    window.source.replace_source('print 3\nprint 4\n')
    cursor = window.source.textCursor()
    cursor.setPosition(3)
    window.source.setTextCursor(cursor)
    assert window.save_file()
    assert window.source.textCursor().position() == 3
    window.clear_program()
    assert window.source.toPlainText() == ''
    window.undo()
    assert window.source.toPlainText() == 'print 3\nprint 4\n'


def test_block_video_program_still_runs_through_gui(window):
    # A PDF nem linearis epitese: eloszor a while, majd a mogotte allo print.
    def add(code, selected=None, position='end'):
        window.editor.apply(lambda: window.document.insert(parse(code).statements[0], selected, position))
        assert window.source.toPlainText() == window.document.source
        assert window.editor.document.source == window.document.source

    add('while megy')
    add('print count', 1, 'after')
    add('if arany\nelse', 1, 'body')
    add('step forward 1', 2, 'body')
    add('step forward 1', 2, 'else')
    add('mine here', 3, 'after')
    add('set count to count + 1', 4, 'after')
    add('set arany to isThere 2', 2, 'before')
    add('set fal to isThere 1', 3, 'after')
    add('set megy to not fal', 9, 'after')
    add('set megy to true', 1, 'before')
    add('set count to 0', 1, 'before')
    expected = read_input(ROOT / 'examples/input_video_complete.txt')
    assert window.source.toPlainText() == expected.source
    window.controller.maze = expected.maze
    window.start(True)
    assert window.editor_tabs.currentWidget() is window.block_page
    while window.controller.active:
        window.step()
    assert window.console.toPlainText() == '4'
    assert window.controller.robot.gold == 4
    assert window.controller.engine.count == 64
