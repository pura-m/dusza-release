"""Növekményes kimenetfrissítés: kijelölés, görgetés és futásváltás."""
from PySide6.QtGui import QTextCursor

from gui.main_window import MainWindow, text_console


def test_output_append_preserves_document_selection_and_scroll(app):
    output = text_console('Napló')
    output.resize(300, 150)
    output.show()
    try:
        lines = [f'{i} print {i}' for i in range(100)]
        output.sync_lines(lines)
        app.processEvents()
        cursor = output.textCursor()
        cursor.setPosition(0)
        cursor.setPosition(9, QTextCursor.MoveMode.KeepAnchor)
        output.setTextCursor(cursor)
        bar = output.verticalScrollBar()
        bar.setValue(20)
        selection, scroll = output.textCursor().selectedText(), bar.value()
        old_length = output.document().characterCount() - 1
        changes = []
        output.document().contentsChange.connect(lambda *args: changes.append(args))
        lines.append('100 print 7')
        output.sync_lines(lines)
        assert changes == [(old_length, 0, len('\n100 print 7'))]
        assert output.toPlainText() == '\n'.join(lines)
        assert output.textCursor().selectedText() == selection and bar.value() == scroll
        changes.clear()
        output.sync_lines(lines)
        assert changes == []
        bar.setValue(bar.maximum())
        lines.extend(['101 print true', 'EOR'])
        output.sync_lines(lines)
        assert bar.value() == bar.maximum() and output.toPlainText().endswith('101 print true\nEOR')
    finally:
        output.close()


def test_output_resets_between_runs_and_recovers_after_clear(app):
    output = text_console('Napló')
    old = ['1 print 1', 'EOR']
    output.sync_lines(old)
    new = []
    output.sync_lines(new)
    assert output.toPlainText() == ''
    new.append('1 print false')
    output.sync_lines(new)
    assert output.toPlainText() == '1 print false'
    output.clear()
    output.sync_lines(new)
    assert output.toPlainText() == '1 print false'
    output.setPlainText('external content')
    output.sync_lines(new)
    assert output.toPlainText() == '1 print false'
    new.clear()
    output.sync_lines(new)
    assert output.toPlainText() == ''


def test_variable_refresh_changes_only_modified_cell_and_resets_between_runs(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 1\n>\nset x to 1\nset y to 2\nset x to 3\nprint x\n', encoding='utf-8')
    window = MainWindow(path, tmp_path / 'output.txt')
    try:
        window.start(True)
        window.step()
        window.step()
        items = [window.variables.item(row, col) for row in range(2) for col in range(3)]
        changes = []
        window.variables.model().dataChanged.connect(lambda first, *_: changes.append((first.row(), first.column())))
        window.refresh(follow=False)
        assert changes == []
        window.step()
        assert changes == [(0, 2)]
        assert items == [window.variables.item(row, col) for row in range(2) for col in range(3)]
        assert window.variables.item(0, 2).text() == '3'
        window.controller.stop()
        window.source.replace_source('set x to true\n')
        window.start(True)
        assert window.variables.rowCount() == 0
        window.step()
        assert [window.variables.item(0, col).text() for col in range(3)] == ['x', 'logikai', 'true']
        assert window.log_view.toPlainText() == '1\nEOR'
    finally:
        window.saved_source = window.source.toPlainText()
        window.close()
