"""Valódi egérhúzás, panel-visszahozás és elrendezésmentés a Qt-ablakban."""
from copy import deepcopy
import pytest
from PySide6.QtCore import QPoint, QRect, QSettings, Qt
from PySide6.QtTest import QTest

from gui.main_window import MainWindow


@pytest.fixture
def window(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 5\n>.@.#\nprint 1\nwhile true\n', encoding='utf-8')
    settings = QSettings(str(tmp_path / 'layout.ini'), QSettings.Format.IniFormat)
    instance = MainWindow(path, tmp_path / 'output.txt', settings_store=settings)
    instance.show()
    app.processEvents()
    yield instance
    instance.saved_source = instance.source.toPlainText()
    instance.close()
    instance.deleteLater()
    app.processEvents()


def drag(widget, delta):
    start = widget.rect().center()
    target = widget.mapToGlobal(start) + delta
    QTest.mousePress(widget, Qt.MouseButton.LeftButton, pos=start)
    QTest.mouseMove(widget, widget.mapFromGlobal(target))
    QTest.mouseRelease(widget, Qt.MouseButton.LeftButton, pos=widget.mapFromGlobal(target))


def test_startup_is_game_with_blocks_and_persistent_recovery_button(window):
    assert window.game_action.isChecked() and window.game.immersive
    assert window.game.camera.isVisible() and window.maze_view.compact
    assert window.editor_tabs.currentWidget() is window.block_page
    assert window.game.panel_button.isVisible()


def test_mouse_move_resize_and_hide_preserve_active_program(window, app):
    window.start(True)
    window.step()
    engine = window.controller.engine
    robot, log, source = deepcopy(engine.robot.__dict__), window.output_path.read_bytes(), window.source.toPlainText()
    cursor = window.source.textCursor().position()
    panel = window.game.map_panel
    before = panel.geometry()
    drag(panel.title, QPoint(-180, 60))
    assert panel.pos() == before.topLeft() + QPoint(-180, 60)
    before = panel.geometry()
    drag(panel.resize_handle, QPoint(100, 50))
    assert panel.geometry() == QRect(before.x(), before.y(), before.width() + 100, before.height() + 50)
    QTest.mouseClick(panel.close_button, Qt.MouseButton.LeftButton)
    assert not panel.isVisible()
    window.game.panel_actions['map'].trigger()
    assert panel.isVisible()
    assert window.controller.engine is engine and engine.count == 1
    assert engine.robot.__dict__ == robot and window.output_path.read_bytes() == log
    assert window.source.toPlainText() == source and window.source.textCursor().position() == cursor


@pytest.mark.parametrize('name', ['header', 'editor', 'map', 'inspector'])
def test_each_panel_can_move_resize_hide_and_be_restored(window, name):
    panel = window.game.panels[name]
    handle = window.filename if name == 'header' else panel.title
    initial = panel.pos()
    delta = QPoint(-35, 25) if name == 'map' else QPoint(25, -25)
    drag(handle, delta)
    assert panel.pos() != initial
    drag(panel.resize_handle, QPoint(-2000, -2000))
    minimum = panel.minimumSize().expandedTo(panel.minimumSizeHint())
    assert panel.width() >= minimum.width() and panel.height() >= minimum.height()
    window.game.panel_actions[name].trigger()
    assert not panel.isVisible() and window.game.panel_button.isVisible()
    window.game.panel_actions[name].trigger()
    assert panel.isVisible()


def test_saved_layout_reopens_in_game_and_keeps_modes_separate(window, app):
    workspace = window.game
    drag(workspace.editor_panel.title, QPoint(40, -80))
    geometry = workspace.editor_panel.geometry()
    workspace.set_panel_visible('map', False)
    window.toggle_game(False)
    assert workspace.map_panel.isVisible()
    assert workspace.editor_panel.geometry() != geometry
    window.toggle_game(True)
    assert workspace.editor_panel.geometry() == geometry and not workspace.map_panel.isVisible()
    reopened = MainWindow(window.input_path, window.output_path, settings_store=window.settings)
    reopened.show()
    app.processEvents()
    assert reopened.game.immersive
    assert reopened.game.editor_panel.geometry() == geometry
    assert not reopened.game.map_panel.isVisible()
    assert reopened.game.panel_button.isVisible()
    reopened.close()
    reopened.deleteLater()


def test_hidden_ui_can_be_recovered_by_shortcuts_and_menu(window, app):
    workspace = window.game
    window.hide_ui_action.trigger()
    assert all(not panel.isVisible() for panel in workspace.panels.values())
    assert workspace.panel_button.isVisible()
    window.panels_action.trigger()
    app.processEvents()
    assert workspace.panel_menu.isVisible()
    workspace.panel_menu.close()
    QTest.keyClick(workspace.camera, Qt.Key.Key_Escape)
    assert workspace.editor_panel.isVisible() and window.source.isVisible()
    workspace.set_panel_visible('inspector', False)
    window.log_action.trigger()
    assert workspace.inspector_panel.isVisible() and window.log_view.isVisible()
    workspace.toggle_hud()
    window.hide_ui_action.trigger()
    assert workspace.editor_panel.isVisible()


def test_reset_restores_every_panel_and_does_not_reset_robot(window):
    workspace = window.game
    default = {name: panel.geometry() for name, panel in workspace.panels.items()}
    window.manual('forward')
    robot = deepcopy(window.controller.robot.__dict__)
    drag(workspace.map_panel.title, QPoint(-150, 70))
    for name in workspace.panels:
        workspace.set_panel_visible(name, False)
    workspace.reset_layout()
    assert all(panel.isVisible() and panel.geometry() == default[name] for name, panel in workspace.panels.items())
    assert window.controller.robot.__dict__ == robot
    assert workspace.custom['game'] == {} and not workspace.hidden['game']


def test_window_shrink_clamps_panels_without_overwriting_saved_layout(window, app):
    workspace = window.game
    drag(workspace.map_panel.title, QPoint(-140, 50))
    drag(workspace.map_panel.resize_handle, QPoint(100, 100))
    saved = deepcopy(workspace.custom)
    before = workspace.map_panel.geometry()
    window.resize(1000, 680)
    app.processEvents()
    assert all(workspace.rect().contains(panel.geometry()) for panel in workspace.panels.values())
    assert workspace.custom == saved and workspace.panel_button.isVisible()
    window.resize(1440, 900)
    app.processEvents()
    assert workspace.map_panel.geometry() == before


@pytest.mark.parametrize('raw', ['not json', 'null', '{"game":{"geometry":{"map":[0,0,0,1],"editor":[1,2,3,4]},"hidden":[{},"unknown"]}}'])
def test_invalid_saved_layout_falls_back_to_usable_panels(window, app, raw):
    window.settings.setValue(window.game.SETTINGS_KEY, raw)
    reopened = MainWindow(window.input_path, window.output_path, settings_store=window.settings)
    reopened.show()
    app.processEvents()
    assert reopened.game.immersive and reopened.game.custom['game'] == {}
    assert all(panel.isVisible() and reopened.game.rect().contains(panel.geometry()) for panel in reopened.game.panels.values())
    reopened.close()
    reopened.deleteLater()
