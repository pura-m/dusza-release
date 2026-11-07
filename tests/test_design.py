"""A natív redesign használhatósága és a megjelenítés elkülönítése a motortól."""
from copy import deepcopy
from pathlib import Path

import pytest
from PySide6.QtCore import QPoint, QRect, QSettings, Qt
from PySide6.QtGui import QColor, QFont, QFontInfo, QRawFont
from PySide6.QtTest import QTest

from gui.appearance import PRESETS
from gui.main_window import MainWindow
from gui.theme import Theme, contrast


@pytest.fixture
def window(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 5\n>.@.#\nprint 1\nwhile true\n', encoding='utf-8')
    settings = QSettings(str(tmp_path / 'appearance.ini'), QSettings.Format.IniFormat)
    instance = MainWindow(path, tmp_path / 'output.txt', settings_store=settings)
    instance.show()
    app.processEvents()
    yield instance
    instance.saved_source = instance.source.toPlainText()
    instance.close()
    instance.deleteLater()
    app.processEvents()


@pytest.mark.parametrize('raw', [color for _, color in PRESETS] + ['#000000', '#080808', '#010020', '#600006'])
def test_accent_keeps_preference_and_readable_primary_colors(raw):
    theme = Theme(raw)
    assert theme.raw == raw
    assert contrast(QColor(theme.accent), QColor('#141414')) >= 3
    assert contrast(QColor(theme.text), QColor('#141414')) >= 4.5
    assert contrast(QColor(theme.inverse), QColor(theme.accent)) >= 4.5


def test_bundled_font_is_loaded_with_hungarian_glyphs(window):
    font = QFont('Montserrat', 14)
    assert QFontInfo(font).family() == 'Montserrat'
    raw = QRawFont.fromFont(font)
    assert all(raw.supportsCharacter(ord(char)) for char in 'ŐŰőűÁÉÍÓÖÜ')


def test_settings_form_persists_custom_color_and_rejects_bad_input(window, app):
    window.show_appearance()
    dialog = window.appearance
    dialog.value.setText('#010020')
    dialog.commit_color()
    assert window.theme.raw == '#010020'
    assert window.settings.value('appearance/accent') == '#010020'
    dialog.value.setText('bad')
    dialog.commit_color()
    assert window.theme.raw == '#010020' and dialog.error.isVisible()
    dialog.motion.setChecked(True)
    assert window.settings.value('appearance/reducedMotion', type=bool)
    reopened = MainWindow(window.input_path, window.output_path, settings_store=window.settings)
    assert reopened.theme.raw == '#010020' and reopened.game.camera.reduced_motion
    reopened.close()
    reopened.deleteLater()
    QTest.mouseClick(dialog.presets[0], Qt.MouseButton.LeftButton)
    assert window.theme.raw == '#ffffff' and not dialog.error.isVisible()


def test_appearance_change_preserves_debugger_buffer_cursor_and_log(window):
    window.focus_code()
    window.start(True)
    window.step()
    engine = window.controller.engine
    robot = deepcopy(engine.robot.__dict__)
    log = window.output_path.read_bytes()
    source = window.source.toPlainText()
    cursor = window.source.textCursor().position()
    selected = window.editor_tabs.currentWidget()
    window.show_syntax_help()
    window.syntax_help.search.setText('while')
    window.set_accent('#a855f7')
    window.set_reduced_motion(True)
    assert window.controller.engine is engine and engine.count == 1
    assert engine.robot.__dict__ == robot and window.output_path.read_bytes() == log
    assert window.source.toPlainText() == source and window.source.textCursor().position() == cursor
    assert window.editor_tabs.currentWidget() is selected
    assert window.syntax_help.search.text() == 'while'


def test_reduced_motion_moves_camera_immediately_without_changing_rules(window):
    window.toggle_game(True)
    window.set_reduced_motion(True)
    window.manual('forward')
    camera = window.game.camera
    assert camera.camera == camera.pose(window.controller.robot)
    assert not camera.animation.isActive()
    assert window.controller.robot.col == 1 and not window.output_path.exists()


@pytest.mark.parametrize('size', [(960,540), (1000,680), (1280,720), (1366,768),
                                  (1440,900), (1920,1080), (2560,1440), (3440,1440), (3840,2160)])
@pytest.mark.parametrize('immersive', [False, True])
def test_all_panels_header_and_run_controls_fit(window, app, size, immersive):
    window.resize(*size)
    window.toggle_game(immersive)
    QTest.qWait(50)
    workspace = window.game
    panels = [workspace.editor_panel, workspace.map_panel, workspace.inspector_panel]
    for panel in panels:
        assert workspace.rect().contains(panel.geometry())
        assert not panel.geometry().intersects(workspace.header.geometry())
    assert all(not a.geometry().intersects(b.geometry()) for i, a in enumerate(panels) for b in panels[i+1:])
    for widget in [*window.header_buttons, *window.execution_bar.buttons, window.speed, *window.manual_buttons.values()]:
        bounds = QRect(widget.mapTo(workspace, QPoint(0, 0)), widget.size())
        assert workspace.rect().contains(bounds), widget.text() if hasattr(widget, 'text') else widget.objectName()
        assert widget.isVisible()
    assert window.filename.text() == 'input.txt'
