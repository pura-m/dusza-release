from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest
from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QPushButton

from core.maze import read_input
from core.mining import MiningRules
from core.parser import parse
from core.serializer import statement_text
from gui.block_widgets import BlockDialog
from gui.main_window import MainWindow
from gui.mining_dialog import MiningDialog
from gui.value_choice import ValueChoice


@pytest.fixture
def window(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 3\n>@#\n', encoding='utf-8')
    window = MainWindow(path, tmp_path / 'output.txt')
    window.show()
    app.processEvents()
    yield window
    window.saved_source = window.source.toPlainText()
    window.saved_maze = window.input_document.maze
    window.close()
    window.deleteLater()
    app.processEvents()


@pytest.mark.parametrize('text', ['list.new adatok', 'list.append adatok true', 'list.set adatok 0 false',
                                  'list.remove adatok i', 'list.clear adatok', 'mine.drill', 'mine.support', 'mine.charge',
                                  'set n to list.length adatok', 'set x to list.get adatok i',
                                  'set x to mine.energy', 'set x to mine.scan', 'set x to mine.supports',
                                  'set x to mine.risk', 'set x to mine.safe', 'set x to mine.hasGold'])
def test_every_new_block_can_be_reopened_without_changing_text(app, text):
    node = parse(text).statements[0]
    dialog = BlockDialog(node.kind, node, variables=['adatok', 'i', 'n', 'x'])
    try:
        assert dialog.save_button.isEnabled(), dialog.error.text()
        assert statement_text(dialog.result_node) == text
        assert dialog.preview.text() == text
    finally:
        dialog.close()


def test_new_list_block_can_be_created_only_using_choices(app):
    dialog = BlockDialog('list.set', variables=['adatok'])
    try:
        for field, value in [(dialog.target, 'adatok'), (dialog.first, '0'), (dialog.second, '42')]:
            field.setCurrentIndex(field.findData(value))
        assert dialog.preview.text() == 'list.set adatok 0 42'
        assert dialog.save_button.isEnabled()
        dialog.kind_combo.setCurrentIndex(dialog.kind_combo.findData('set'))
        dialog.operator.setCurrentIndex(dialog.operator.findData('list.get'))
        dialog.target.setText('eredmeny')
        dialog.first.setCurrentIndex(dialog.first.findData('adatok'))
        dialog.second.setCurrentIndex(dialog.second.findData('0'))
        assert dialog.preview.text() == 'set eredmeny to list.get adatok 0'
        assert dialog.save_button.isEnabled()
    finally:
        dialog.close()


@pytest.mark.parametrize('context', ['value', 'boolean', 'sensor'])
def test_typing_new_identifier_is_not_overwritten_by_choice_labels(app, context):
    field = ValueChoice('', ['fal', 'adatok'])
    field.configure(context)
    field.show()
    field.setFocus()
    QTest.keyClicks(field.lineEdit(), 'arany')
    assert field.text() == 'arany'
    field.close()


def test_list_steps_update_inspector_and_live_output(window):
    window.source.replace_source('list.new a\nlist.append a 7\nlist.set a 0 8\nprint a\n')
    assert window.syntax_error is None
    assert window.editor.tree.topLevelItemCount() == 4
    assert window.start(True)
    window.step()
    assert window.variables.item(0, 2).text() == '[]'
    window.step()
    assert window.variables.item(0, 1).text() == 'lista · egész'
    assert window.variables.item(0, 2).text() == '[7]'
    assert window.output_path.read_text().splitlines() == ['1 list.new a', '2 list.append a 7']
    window.step()
    assert window.variables.item(0, 2).text() == '[8]'
    window.step()
    assert window.console.toPlainText() == '[8]'
    assert window.controller.state == 'completed'


def test_choose_output_defers_overwrite_and_rejects_input_collision(window, tmp_path, monkeypatch):
    target = tmp_path / 'chosen.txt'
    target.write_text('old log\n')
    monkeypatch.setattr('gui.main_window.QFileDialog.getSaveFileName', lambda *_: (str(target), ''))
    window.choose_output()
    assert target.read_text() == 'old log\n'
    assert window.output_path == window.controller.output_path == target
    window.source.replace_source('print 7\nprint 8\n')
    window.start(True)
    assert target.read_bytes() == b''
    window.step()
    assert target.read_bytes() == b'1 print 7\n'
    assert not window.output_action.isEnabled()
    window.choose_output()
    assert window.controller.active
    window.controller.stop()
    monkeypatch.setattr('gui.main_window.QFileDialog.getSaveFileName', lambda *_: (str(window.input_path), ''))
    window.choose_output()
    assert window.output_path == target
    assert target.read_bytes() == b'1 print 7\n'


def test_mining_settings_save_reload_and_dirty_state(window, tmp_path, monkeypatch):
    dialog = MiningDialog(window.input_document.maze, window)
    dialog.enabled.setChecked(True)
    dialog.map_edit.setPlainText('>rg@#')
    dialog.fields['energy'].setValue(70)
    dialog.fields['scan_cost'].setValue(2)
    assert dialog.apply_button.isEnabled()
    window.apply_maze(dialog.result_maze)
    dialog.close()
    assert window.is_dirty() and window.isWindowModified()
    assert window.output_tabs.isTabVisible(window.output_tabs.indexOf(window.mining_manual))
    target = tmp_path / 'saved.txt'
    monkeypatch.setattr('gui.main_window.QFileDialog.getSaveFileName', lambda *_: (str(target), ''))
    assert window.save_file(True)
    assert not window.is_dirty()
    loaded = read_input(target)
    assert loaded.maze.rules.energy == 70 and loaded.maze.rules.scan_cost == 2
    window.manual('drill')
    assert window.controller.robot.energy == 60
    assert not window.is_dirty()
    window.load_input(target)
    assert window.controller.robot.energy == 70 and window.controller.robot.cells[0][1] == 'r'


def test_invalid_map_cannot_be_applied_and_rules_are_disabled_in_legacy_mode(window):
    dialog = MiningDialog(window.input_document.maze, window)
    assert not dialog.fields['energy'].isEnabled()
    dialog.map_edit.setPlainText('>r')
    assert not dialog.apply_button.isEnabled()
    dialog.enabled.setChecked(True)
    assert dialog.apply_button.isEnabled()
    dialog.map_edit.setPlainText('>>')
    assert not dialog.apply_button.isEnabled()
    dialog.close()


def test_rule_change_is_blocked_during_trace_and_manual_action_uses_same_world(window):
    window.load_input(Path('examples/input_round2.txt'))
    window.source.replace_source('mine.drill\nstep forward 1\n')
    window.start(True)
    previous = window.controller.maze
    window.apply_maze(replace(previous, rules=MiningRules(energy=5)))
    assert window.controller.maze == previous
    assert not window.mining_action.isEnabled()
    window.step()
    assert window.controller.robot.energy == 90
    before = window.output_path.read_bytes()
    window.manual('support')
    assert window.controller.state == 'manual' and not window.controller.active
    assert window.controller.robot.energy == 85
    assert window.output_path.read_bytes() == before
    window.reset()
    assert window.controller.robot.energy == 100


def test_rendering_mining_world_and_support_is_read_only(window, app):
    window.load_input(Path('examples/input_round2.txt'))
    window.manual('support')
    window.manual('drill')
    robot = window.controller.robot
    snapshot = deepcopy(robot.__dict__)
    first = window.game.camera.render_world(320, 180)
    assert not first.isNull()
    window.maze_view.grab()
    window.game.camera.world_frame()
    app.processEvents()
    assert robot.__dict__ == snapshot
    assert 'Energia: 85/100' in window.mining_status


def test_new_help_is_searchable_and_contextual(window):
    window.show_syntax_help()
    helper = window.syntax_help
    helper.category.setCurrentText('II. forduló')
    assert helper.topics.count() == 3
    helper.search.setText('E_LIST_INDEX')
    assert helper.topics.count() == 1
    assert '0-tól' in helper.browser.toPlainText()
    dialog = BlockDialog('mine.drill', parent=window)
    dialog.show_help()
    assert dialog.helper.topic.title.startswith('Bányászat')
    dialog.close()


@pytest.mark.parametrize('size', [(960, 540), (1366, 768)])
def test_mining_controls_fit_small_windows_without_overlap(window, app, size):
    window.load_input(Path('examples/input_round2.txt'))
    window.resize(*size)
    window.output_tabs.setCurrentWidget(window.mining_manual)
    QTest.qWait(30)
    buttons = window.mining_manual.findChildren(QPushButton)
    assert len(buttons) == 7
    rectangles = [QRect(button.mapTo(window.mining_manual, QPoint()), button.size()) for button in buttons]
    for index, rect in enumerate(rectangles):
        assert window.mining_manual.rect().contains(rect)
        assert not any(rect.intersects(other) for other in rectangles[index + 1:])


def test_charging_button_and_fatal_exit(window, monkeypatch):
    exits = []
    monkeypatch.setattr('gui.main_window.QApplication.exit', exits.append)
    window.load_input(Path('examples/input_round2.txt'))
    window.manual('left')
    assert window.controller.robot.energy == 99
    window.mining_buttons['charge'].click()
    assert window.controller.robot.energy == 100
    assert 'Töltőállomás' in window.mining_status
    window.load_input(Path('examples/input_collapse.txt'))
    window.manual('drill')
    assert window.controller.robot.destroyed
    assert not any(button.isEnabled() for button in window.mining_buttons.values())
    assert not window.isVisible() and window.exit_code == 1 and exits == [1]


def test_depleted_robot_closes_with_recovery(window, tmp_path, monkeypatch):
    exits = []
    monkeypatch.setattr('gui.main_window.QApplication.exit', exits.append)
    monkeypatch.setattr('gui.main_window.recovery_directory', lambda: tmp_path / 'recovery')
    window.apply_maze(replace(window.controller.maze, rules=MiningRules(energy=1)))
    window.manual('left')
    assert window.controller.robot.depleted
    assert 'lemerült' in window.mining_status
    assert not any(button.isEnabled() for button in window.mining_buttons.values())
    assert not window.isVisible() and window.exit_code == 1 and exits == [1]
    assert read_input(window.recovery_path).maze.rules.energy == 1
