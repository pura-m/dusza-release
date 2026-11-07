from copy import deepcopy
from pathlib import Path
import time

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QDesktopServices
from PySide6.QtTest import QTest

from core.maze import parse_input
from core.robot import Robot
from gui.game_view import GameView
from gui.main_window import MainWindow
from gui.raycast import cast_ray
from services.application_controller import run_quiet

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def game_window(app, tmp_path):
    source = tmp_path / 'input.txt'
    source.write_text('1 4\n>@.#\n', encoding='utf-8')
    window = MainWindow(source, tmp_path / 'output.txt')
    window.show()
    app.processEvents()
    yield window
    window.saved_source = window.source.toPlainText()
    window.close()


@pytest.mark.parametrize('direction,expected', [
    ((1, 0), (1, 2)), ((-1, 0), (1, 0)),
    ((0, 1), (2, 1)), ((0, -1), (0, 1)),
])
def test_rays_stop_at_nearest_wall_in_all_four_directions(direction, expected):
    cells = ['###', '#.#', '###']
    hit = cast_ray(cells, 1.5, 1.5, *direction)
    assert (hit.row, hit.col) == expected
    assert hit.distance == pytest.approx(.5)
    assert not hit.boundary and 0 <= hit.texture_u <= 1


def test_ray_treats_gold_as_passable_and_map_edge_as_wall():
    hit = cast_ray(['.@.'], .5, .5, 1, 0)
    assert hit.col == 3 and hit.boundary
    assert hit.distance == pytest.approx(2.5)
    diagonal = cast_ray(['..', '..'], .5, .5, 1, 1)
    assert diagonal.boundary and diagonal.distance == pytest.approx(1.5)
    with pytest.raises(ValueError):
        cast_ray(['.'], .5, .5, 0, 0)


def test_render_has_no_robot_side_effects_and_gold_is_occluded_by_walls(app):
    robot = Robot(parse_input('1 4\n>#@.\n').maze)
    view = GameView(robot)
    before = deepcopy(robot.__dict__)
    hidden = view.render_world(320, 200)
    assert robot.__dict__ == before
    robot.cells[0][2] = '.'
    assert view.render_world(320, 200) == hidden
    robot.cells[0][1], robot.cells[0][2] = '.', '@'
    visible = view.render_world(320, 200)
    robot.cells[0][2] = '.'
    assert view.render_world(320, 200) != visible
    view.close()


def test_frame_cache_reuses_unchanged_world_and_animation_stops_when_hidden(app):
    robot = Robot(parse_input('1 4\n>..#\n').maze)
    view = GameView(robot)
    view.resize(640, 400)
    view.show()
    QTest.qWait(20)
    view.grab()
    key = view.cached_frame.cacheKey()
    view.set_robot(robot)
    view.grab()
    assert view.cached_frame.cacheKey() == key
    robot.step_forward(1)
    view.set_robot(robot)
    assert view.animation.isActive()
    view.hide()
    assert not view.animation.isActive()
    view.show()
    assert view.camera == view.pose(robot)
    view.close()


def test_toggle_preserves_live_execution_buffer_history_and_widgets(game_window, app):
    window = game_window
    assert window.game.immersive
    window.toggle_game(False)
    window.source.replace_source('print 7\nwhile true\n')
    window.start(True)
    window.step()
    engine = window.controller.engine
    state = deepcopy(engine.robot.__dict__)
    code = window.source.toPlainText()
    cursor = window.source.textCursor().position()
    log = window.output_path.read_bytes()
    parents = [widget.parentWidget() for widget in (window.editor_tabs, window.maze_view, window.variables_panel)]
    for _ in range(3):
        window.game_action.trigger()
        app.processEvents()
        assert window.game.immersive and window.game.camera.isVisible()
        assert window.game.camera.robot is window.maze_view.robot is engine.robot
        assert window.source.isReadOnly() and window.source.textCursor().position() == cursor
        assert window.source.toPlainText() == code and window.isWindowModified()
        assert window.controller.engine is engine and engine.count == 1
        assert engine.robot.__dict__ == state and window.output_path.read_bytes() == log
        window.game_action.trigger()
        app.processEvents()
        assert window.variables_panel.isVisible() and window.maze_view.isVisible()
        assert not window.game.immersive and not window.game.camera.isVisible()
        assert [widget.parentWidget() for widget in (window.editor_tabs, window.maze_view, window.variables_panel)] == parents
        assert window.output_tabs.indexOf(window.console) >= 0
        assert window.output_tabs.indexOf(window.log_page) >= 0
        assert window.output_path.read_bytes() == log
    window.controller.stop()
    window.undo()
    assert window.source.toPlainText() == ''


def test_game_keys_use_manual_api_and_editor_typing_does_not_move_robot(game_window):
    window = game_window
    window.source.replace_source('print 1\nwhile true\n')
    window.start(True)
    window.step()
    window.toggle_game(True)
    camera = window.game.camera
    QTest.keyClick(camera, Qt.Key.Key_W)
    assert window.controller.state == 'manual' and window.controller.robot.col == 1
    QTest.keyClick(camera, Qt.Key.Key_E)
    assert window.controller.robot.gold == 1 and window.controller.robot.cells[0][1] == '.'
    log = window.output_path.read_bytes()
    assert log == b'1 print 1\nEOR\n'
    QTest.keyClick(camera, Qt.Key.Key_D)
    QTest.keyClick(camera, Qt.Key.Key_W)
    assert window.controller.robot.col == 1 and window.controller.robot.row == 0
    assert 'fal' in window.game.notifications.visible[-1].text
    assert window.output_path.read_bytes() == log
    state = deepcopy(window.controller.robot.__dict__)
    QTest.keyClick(camera, Qt.Key.Key_Escape)
    assert window.editor_tabs.currentWidget() is window.source
    QTest.keyClicks(window.source, 'wasd e')
    assert window.controller.robot.__dict__ == state
    assert window.output_path.read_bytes() == log


def test_text_and_blocks_edit_same_buffer_in_game_mode(game_window):
    from core.parser import parse
    window = game_window
    window.toggle_game(True)
    assert window.editor_tabs.currentWidget() is window.block_page
    window.focus_code()
    QTest.keyClicks(window.source, 'print 1')
    window.editor_tabs.setCurrentWidget(window.block_page)
    window.editor.apply(lambda: window.document.insert(parse('print 2').statements[0]))
    assert window.source.toPlainText() == 'print 1\nprint 2\n'
    window.undo()
    assert window.source.toPlainText() == 'print 1'
    window.redo()
    window.start(True)
    assert window.editor_tabs.currentWidget() is window.block_page
    while window.controller.active:
        window.step()
    assert window.console.toPlainText() == '1\n2'


def test_game_program_and_log_match_quiet_mode_through_view_switches(app, tmp_path):
    source = ROOT / 'examples/input_video_complete.txt'
    output, expected = tmp_path / 'gui.txt', tmp_path / 'quiet.txt'
    run_quiet(source, expected)
    window = MainWindow(source, output)
    window.show()
    window.start(True)
    while window.controller.active:
        if window.controller.engine.count % 7 == 0:
            window.game_action.trigger()
        window.step()
    assert output.read_bytes() == expected.read_bytes()
    assert window.controller.robot.gold == 4 and len(window.controller.robot.discovered) == 10
    assert window.controller.engine.count == 64
    window.close()


def test_game_mode_automatic_instruction_limit_remains_exact(game_window, app):
    window = game_window
    window.source.replace_source('while true\n')
    window.toggle_game(True)
    window.speed.setCurrentIndex(0)
    window.start(False)
    deadline = time.monotonic() + 20
    while window.controller.active and time.monotonic() < deadline:
        app.processEvents()
    assert window.controller.state == 'limit'
    assert window.output_path.read_bytes() == b'1\n' * 1000 + b'INSTRUCTION_COUNT_LIMIT_EXCEEDED\n'
    assert 'INSTRUCTION_COUNT_LIMIT_EXCEEDED' in window.game.notifications.visible[-1].text


def test_game_log_and_reset_stay_available(game_window, monkeypatch):
    window = game_window
    window.toggle_game(True)
    window.source.replace_source('step forward 1\nmine here\n')
    window.start(True)
    window.step()
    opened = []
    monkeypatch.setattr(QDesktopServices, 'openUrl', lambda url: opened.append(url.toLocalFile()) or True)
    window.open_log()
    assert opened == []  # A szervezői pontosítás szerint nem indulhat külső alkalmazás.
    assert window.game.inspector.currentWidget() is window.log_page
    window.reset()
    assert window.game.camera.robot is window.controller.robot
    assert window.game.camera.camera == window.game.camera.pose(window.controller.robot)
    assert window.controller.robot.col == 0 and window.variables.rowCount() == 0


@pytest.mark.parametrize('size', [(1000, 680), (1440, 900), (1920, 1080)])
@pytest.mark.parametrize('text_mode', [False, True])
def test_game_panels_fit_and_required_widgets_are_visible(game_window, app, size, text_mode):
    window = game_window
    window.source.replace_source('print 1\n' * 8)
    if text_mode:
        window.focus_code()
    window.resize(*size)
    window.toggle_game(True)
    app.processEvents()
    for panel in [window.game.editor_panel, window.game.map_panel, window.game.inspector_panel]:
        assert window.game.rect().contains(panel.geometry())
        assert panel.isVisible()
    assert not window.game.editor_panel.geometry().intersects(window.game.inspector_panel.geometry())
    assert not window.game.map_panel.geometry().intersects(window.game.inspector_panel.geometry())
    assert (window.source if text_mode else window.editor).isVisible()
    if not text_mode:
        assert window.editor.tree.viewport().height() >= 3 * window.editor.tree.sizeHintForRow(0)
        assert window.editor.tree.viewport().height() >= 5 * window.editor.tree.sizeHintForRow(0)
    assert window.maze_view.isVisible()
    assert all(button.isVisible() for button in window.manual_buttons.values())
    assert window.maze_view.compact
