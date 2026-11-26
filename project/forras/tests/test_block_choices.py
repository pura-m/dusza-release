"""A listás mezők megőrzik a PDF szerinti teljes nyelvtant és nem lineáris építést."""
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings, QTimer, Qt, QUrl
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QDialog

from core.interpreter import Interpreter
from core.maze import parse_input, read_input
from core.parser import parse
from gui.block_widgets import BlockDialog
from gui.main_window import MainWindow
from gui.value_choice import variable_names

ROOT = Path(__file__).resolve().parents[1]


def choose(combo, value):
    index = combo.findData(value)
    assert index >= 0, value
    combo.setCurrentIndex(index)
    assert combo.currentData() == value


def test_mouse_selection_uses_token_not_description_and_keeps_runtime_validation(app):
    dialog = BlockDialog('set', variables=['arany'])
    dialog.show()
    choose(dialog.target, 'arany')
    choose(dialog.operator, 'isThere')
    for _ in range(2):
        dialog.first.showPopup()
        index = dialog.first.model().index(dialog.first.findData('2'), 0)
        QTest.mouseClick(dialog.first.view().viewport(), Qt.MouseButton.LeftButton,
                         pos=dialog.first.view().visualRect(index).center())
        assert dialog.first.text() == '2'
    assert dialog.preview.text() == 'set arany to isThere 2'
    assert dialog.save_button.isEnabled()
    engine = Interpreter(parse(dialog.preview.text()), parse_input('1 3\n>@#\n').maze)
    engine.run()
    assert engine.error is None and engine.runtime.variables['arany'] is True
    # A PDF hivatalos naplópéldájában isThere 3 szerepel; szerkeszthetőnek kell maradnia.
    choose(dialog.first, '3')
    assert dialog.save_button.isEnabled()
    engine = Interpreter(parse(dialog.preview.text()), parse_input('1 3\n>@#\n').maze)
    engine.run()
    assert engine.error.code == 'E_BAD_ARG'
    dialog.close()


@pytest.mark.parametrize('kind,operator,token', [('turn', 'value', '100'), ('if', 'value', '1'),
                                              ('set', 'not', '100'), ('set', '+', 'true')])
def test_lists_do_not_restrict_syntactically_valid_runtime_error_cases(app, kind, operator, token):
    dialog = BlockDialog(kind, variables=['Future', 'future'])
    choose(dialog.operator, operator)
    for field in (dialog.first, dialog.second):
        tokens = {field.itemData(i) for i in range(field.count())}
        assert {*(str(n) for n in range(101)), 'true', 'false', 'Future', 'future'} <= tokens
    choose(dialog.first, token)
    assert dialog.save_button.isEnabled() and token in dialog.preview.text()
    dialog.kind_combo.setCurrentIndex(dialog.kind_combo.findData('print'))
    assert dialog.first.text() == token
    dialog.close()


def test_names_include_future_references_branches_and_case_distinctions():
    program = parse('while Future\n  if flag\n    print count\n  else\n    set Count to count + 1\nset flag to true\n')
    assert variable_names(program) == ['Count', 'count', 'flag', 'Future']


def test_pdf_video_can_be_built_with_choices_and_only_new_names_typed(app, tmp_path):
    settings = QSettings(str(tmp_path / 'prefs.ini'), QSettings.Format.IniFormat)
    window = MainWindow(ROOT / 'examples/input_video.txt', tmp_path / 'out.txt', settings_store=settings)
    window.show()
    typed = []

    def insert(kind, first=None, *, target=None, op='value', second=None, anchor=None, where='end'):
        if anchor:
            line = next(i for i, text in enumerate(window.document.source.splitlines(), 1) if text.strip() == anchor)
            window.editor.tree.setCurrentItem(window.editor.tree.findItems(
                str(line), Qt.MatchFlag.MatchExactly | Qt.MatchFlag.MatchRecursive, 0)[0])
        window.editor.position.setCurrentIndex(window.editor.position.findData(where))
        errors = []

        def fill():
            dialog = app.activeModalWidget()
            try:
                assert isinstance(dialog, BlockDialog)
                choose(dialog.operator, op)
                for field, value in [(dialog.target, target), (dialog.first, first), (dialog.second, second)]:
                    if value is None:
                        continue
                    if field.findData(value) >= 0:
                        choose(field, value)
                    else:
                        typed.append(value)
                        field.setText(value)
                assert dialog.save_button.isEnabled(), dialog.error.text()
                QTest.mouseClick(dialog.save_button, Qt.MouseButton.LeftButton)
            except BaseException as exc:
                errors.append(exc)
                dialog.reject()

        QTimer.singleShot(0, fill)
        window.editor.add_dialog(kind)
        if errors:
            raise errors[0]

    try:
        insert('while', 'megy')
        insert('print', 'count', anchor='while megy', where='after')
        insert('ifelse', 'arany', anchor='while megy', where='body')
        insert('step', '1', anchor='if arany', where='body')
        insert('step', '1', anchor='if arany', where='else')
        insert('mine', anchor='step forward 1', where='after')
        insert('set', 'count', target='count', op='+', second='1', anchor='mine here', where='after')
        insert('set', '2', target='arany', op='isThere', anchor='if arany', where='before')
        insert('set', '1', target='fal', op='isThere', anchor='if arany', where='after')
        insert('set', 'fal', target='megy', op='not', anchor='set fal to isThere 1', where='after')
        insert('set', 'true', target='megy', anchor='while megy', where='before')
        insert('set', '0', target='count', anchor='set megy to true', where='before')
        expected = read_input(ROOT / 'examples/input_video_complete.txt').source
        assert window.source.toPlainText() == window.document.source == expected
        assert typed == ['megy', 'count', 'arany', 'fal']
        window.start(True)
        while window.controller.active:
            window.step()
        assert window.console.toPlainText() == '4' and window.controller.robot.gold == 4
        window.undo()
        assert window.document.source != expected
        window.redo()
        assert window.document.source == expected
    finally:
        window.saved_source = window.source.toPlainText()
        window.close()


def test_help_is_shared_searchable_and_internal_links_do_not_change_program(app, tmp_path):
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', tmp_path / 'out.txt')
    window.show()
    window.start(True)
    window.step()
    source, log, count = window.source.toPlainText(), window.output_path.read_bytes(), window.controller.engine.count
    window.help_action.trigger()
    helper = window.syntax_help
    assert not helper.isModal() and helper.topic.title == 'Első lépések'
    helper.category.setCurrentText('Használat')
    assert helper.topics.count() == 9
    helper.category.setCurrentText('Példák')
    assert helper.topics.count() == 15
    helper.search.setText('nincsilyen')
    assert helper.topics.count() == 0 and not helper.copy_button.isEnabled()
    helper.browser.anchorClicked.emit(QUrl('topic:isThere'))
    assert helper.topic.title == 'isThere — szenzor'
    helper.browser.anchorClicked.emit(QUrl('https://example.com/'))
    assert helper.topic.title == 'isThere — szenzor'
    helper.close()
    window.syntax_help_action.trigger()
    assert window.syntax_help is helper and helper.topic.title == 'isThere — szenzor'
    assert window.source.toPlainText() == source and window.output_path.read_bytes() == log
    assert window.controller.engine.count == count
    window.close()


def test_modal_block_context_help_is_usable_and_preserves_fields(app):
    dialog = BlockDialog('set', variables=['arany'])
    errors = []

    def interact():
        try:
            choose(dialog.target, 'arany')
            choose(dialog.operator, 'isThere')
            choose(dialog.first, '2')
            before = dialog.preview.text()
            QTest.mouseClick(dialog.help_button, Qt.MouseButton.LeftButton)
            helper = dialog.helper
            assert helper.isVisible() and helper.topic.title == 'isThere — szenzor'
            QTest.mouseClick(helper.copy_button, Qt.MouseButton.LeftButton)
            assert app.clipboard().text() == helper.topic.example
            assert dialog.preview.text() == before
            helper.close()
            assert dialog.save_button.isEnabled()
            dialog.show_help()
        except BaseException as exc:
            errors.append(exc)
        finally:
            dialog.reject()

    QTimer.singleShot(0, interact)
    assert dialog.exec() == QDialog.DialogCode.Rejected
    if errors:
        raise errors[0]
    assert not dialog.helper.isVisible()
