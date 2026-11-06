"""A háttér valóban elmosott, közös és gyorsítótárazott; a robot változatlan."""
from copy import deepcopy

import pytest
from PySide6.QtCore import QPoint, QSettings
from PySide6.QtGui import QColor, QImage, QPainter

from gui.glass import blur_image
from gui.main_window import MainWindow
from gui.workspace_panel import WorkspacePanel


@pytest.fixture
def window(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 5\n>.@.#\nprint 1\nwhile true\n', encoding='utf-8')
    settings = QSettings(str(tmp_path / 'glass.ini'), QSettings.Format.IniFormat)
    instance = MainWindow(path, tmp_path / 'output.txt', settings_store=settings)
    instance.set_reduced_motion(True)
    instance.show()
    app.processEvents()
    yield instance
    instance.saved_source = instance.source.toPlainText()
    instance.close()
    instance.deleteLater()


def test_blur_softens_edges_without_destroying_image_or_darkening_edges(app):
    source = QImage(100, 60, QImage.Format.Format_RGB32)
    source.fill(QColor('black'))
    painter = QPainter(source)
    painter.fillRect(50, 0, 50, 60, QColor('white'))
    painter.end()
    result = blur_image(source, 5)
    assert 0 < result.pixelColor(49, 30).red() < result.pixelColor(50, 30).red() < 255
    assert result.pixelColor(10, 30).red() < 5
    assert result.pixelColor(90, 30).red() > 250
    source.fill(QColor(90, 120, 150))
    result = blur_image(source, 5)
    for x, y in [(0, 0), (99, 59), (50, 30)]:
        assert all(abs(a - b) <= 2 for a, b in zip(result.pixelColor(x, y).getRgb(), (90, 120, 150, 255)))


def test_all_panels_share_one_blur_and_moving_or_ui_edits_reuse_it(window, monkeypatch):
    from gui import game_view
    original = game_view.blur_image
    calls = []
    def counted(image, radius):
        calls.append(radius)
        return original(image, radius)
    monkeypatch.setattr(game_view, 'blur_image', counted)
    window.manual('forward')
    camera = window.game.camera
    blurred = camera.glass_frame()
    assert len(calls) == 1
    for panel in window.game.panels.values():
        panel.grab()
    window.game.map_panel.move(window.game.map_panel.pos() - QPoint(60, 0))
    window.game.map_panel.grab()
    window.console.setPlainText('UI content must stay outside the blurred world.')
    window.game.inspector_panel.grab()
    assert camera.glass_frame().cacheKey() == blurred.cacheKey()
    assert len(calls) == 1
    window.manual('left')
    assert camera.glass_frame().cacheKey() != blurred.cacheKey()
    assert len(calls) == 2


def test_panel_samples_background_at_its_current_position(window, monkeypatch):
    workspace = window.game
    background = QImage(workspace.size(), QImage.Format.Format_RGB32)
    background.fill(QColor('red'))
    painter = QPainter(background)
    painter.fillRect(workspace.width() // 2, 0, workspace.width(), workspace.height(), QColor('blue'))
    painter.end()
    monkeypatch.setattr(workspace.camera, 'glass_frame', lambda: background)
    probe = WorkspacePanel('glassProbe', workspace)
    probe.setGeometry(100, 200, 150, 100)
    probe.show()
    left = probe.grab().toImage().pixelColor(50, 50)
    probe.move(1000, 200)
    right = probe.grab().toImage().pixelColor(50, 50)
    assert left.red() > left.blue() + 40
    assert right.blue() > right.red() + 40
    assert max(left.getRgb()[:3]) < 160  # Sötét üveg, olvasható fehér feliratokkal.
    probe.close()
    probe.deleteLater()


def test_hidden_panels_do_not_compute_blur_and_reveal_uses_latest_world(window, app, monkeypatch):
    from gui import game_view
    original = game_view.blur_image
    calls = []
    def counted(image, radius):
        calls.append(radius)
        return original(image, radius)
    monkeypatch.setattr(game_view, 'blur_image', counted)
    window.game.toggle_hud()
    window.manual('forward')
    window.game.camera.grab()
    app.processEvents()
    assert calls == []
    window.game.toggle_hud()
    window.grab()
    assert len(calls) == 1


def test_glass_repaints_do_not_change_live_execution_or_log(window, app):
    window.start(True)
    window.step()
    engine = window.controller.engine
    robot = deepcopy(engine.robot.__dict__)
    log, source = window.output_path.read_bytes(), window.source.toPlainText()
    for _ in range(3):
        window.grab()
        window.game.camera.glass_frame()
        app.processEvents()
    assert window.controller.engine is engine and engine.count == 1
    assert engine.robot.__dict__ == robot and window.output_path.read_bytes() == log
    assert window.source.toPlainText() == source
