from copy import deepcopy

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtTest import QTest

from core.interpreter import Interpreter
from core.maze import parse_input
from core.parser import parse
from gui.main_window import MainWindow
from gui.syntax_help import TOPICS


@pytest.mark.parametrize('title,expected', [
    ('Gyors áttekintés', ['5']),
    ('Értékek és változónevek', ['-1', '101', 'true']),
    ('Sorok és behúzás', ['1', '2']),
    ('set — értékadás', ['14']),
    ('step forward — mozgás', []),
    ('turn by — fordulás', []),
    ('mine here — bányászás', []),
    ('isThere — szenzor', ['false']),
    ('print — kiírás', ['42', 'true', '42']),
    ('if / else — elágazás', ['true']),
    ('while — ismétlés', ['0', '1', '2']),
    ('+ - * — aritmetika', ['10', '-6', '16']),
    ('= <> < <= > >= — összehasonlítás', ['true', 'true']),
    ('and or not — logika', ['false', 'true', 'false']),
    ('Teljes példa — aranygyűjtés', ['1']),
])
def test_help_examples_run_and_produce_explained_results(title, expected):
    topic = next(topic for topic in TOPICS if topic.title == title)
    engine = Interpreter(parse(topic.example), parse_input('1 5\n>.@.#\n').maze)
    engine.run()
    assert engine.reason == 'completed' and engine.error is None
    assert engine.runtime.console == expected
    if title.startswith('Teljes példa'):
        assert engine.robot.gold == 1 and engine.robot.col == 3
    if title.startswith('turn by'):
        assert engine.robot.direction == engine.robot.maze.start_direction


@pytest.fixture
def window(app, tmp_path):
    input_file = tmp_path / 'input.txt'
    input_file.write_text('1 3\n>@.\n', encoding='utf-8')
    window = MainWindow(input_file, tmp_path / 'output.txt')
    window.show()
    app.processEvents()
    yield window
    window.saved_source = window.source.toPlainText()
    window.close()
    window.deleteLater()
    app.processEvents()


def test_search_handles_accents_case_errors_and_no_results(window):
    window.syntax_help_action.trigger()
    helper = window.syntax_help
    assert helper.isVisible() and not helper.isModal()
    helper.search.setText('VALTOZONEVEK')
    assert helper.topics.count() == 1
    assert 'Értékek és változónevek' in helper.browser.toPlainText()
    helper.search.setText('e_bad_arg')
    assert helper.topics.count() >= 2
    assert 'E_BAD_ARG' in helper.browser.toPlainText()
    helper.search.setText('nincsilyenparancs')
    assert helper.topics.count() == 0 and not helper.copy_button.isEnabled()
    assert 'Nincs találat' in helper.browser.toPlainText()
    helper.search.clear()
    assert helper.topics.count() == len(TOPICS)


def test_copy_paste_preserves_exact_code_and_updates_blocks(window, app):
    window.show_syntax_help()
    helper = window.syntax_help
    helper.search.setText('Teljes példa')
    example = helper.topic.example
    QTest.mouseClick(helper.copy_button, Qt.MouseButton.LeftButton)
    assert app.clipboard().text() == example
    assert window.source.toPlainText() == ''
    # A nyitott segéd mellett is szerkeszthető a forrás.
    window.focus_code()
    window.source.paste()
    assert helper.isVisible()
    assert window.source.toPlainText() == example
    assert window.syntax_error is None
    assert window.editor.tree.topLevelItemCount() == 5
    window.undo()
    assert window.source.toPlainText() == ''
    window.redo()
    window.start(True)
    while window.controller.active:
        window.step()
    assert window.console.toPlainText() == '1'
    assert window.controller.robot.gold == 1


def test_help_reopens_without_changing_debug_session_or_editor(window, app):
    window.source.replace_source('print 7\nwhile true\n')
    window.start(True)
    window.step()
    window.game_action.trigger()
    engine = window.controller.engine
    state = deepcopy(engine.robot.__dict__)
    log = window.output_path.read_bytes()
    source = window.source.toPlainText()
    selected_editor = window.editor_tabs.currentWidget()
    for _ in range(2):
        window.syntax_help_action.trigger()
        helper = window.syntax_help
        helper.search.setText('while')
        helper.close()
        window.syntax_help_action.trigger()
        app.processEvents()
        assert window.syntax_help is helper
        assert helper.search.text() == 'while'
        assert window.controller.engine is engine and engine.count == 1
        assert engine.robot.__dict__ == state and window.output_path.read_bytes() == log
        assert window.source.toPlainText() == source
        assert window.editor_tabs.currentWidget() is selected_editor
    helper.close()


def test_formatted_examples_show_comparison_operators(window):
    window.show_syntax_help()
    helper = window.syntax_help
    helper.search.setText('összehasonlítás')
    helper.topics.setCurrentItem(helper.topics.findItems(
        '= <> < <= > >= — összehasonlítás', Qt.MatchFlag.MatchExactly,
    )[0])
    text = helper.browser.toPlainText()
    assert 'a < b' in text and 'a <> b' in text and 'a <= b' in text
    # Kijelölésből is lehessen kódot másolni, ne képként jelenjen meg.
    cursor = helper.browser.textCursor()
    cursor.select(QTextCursor.SelectionType.Document)
    assert 'set elter to true <> false' in cursor.selectedText()
