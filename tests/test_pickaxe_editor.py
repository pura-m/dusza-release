"""A csákány beállítása nem módosíthatja a futó robotprogramot."""
from copy import deepcopy
from dataclasses import replace
import json

import pytest
from PySide6.QtCore import QPoint, QPointF, QSettings, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog

from gui.main_window import MainWindow
from gui.pickaxe import SETTINGS_KEY, PickaxeProfile, renderer


@pytest.fixture
def window(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 3\n>@#\nprint 7\nwhile true\n', encoding='utf-8')
    settings = QSettings(str(tmp_path / 'pickaxe.ini'), QSettings.Format.IniFormat)
    instance = MainWindow(path, tmp_path / 'output.txt', settings_store=settings)
    instance.show()
    app.processEvents()
    yield instance
    instance.saved_source = instance.source.toPlainText()
    instance.close()
    instance.deleteLater()


def test_native_renderer_changes_real_projection_and_reuses_cached_image(app):
    engine = renderer()
    first = engine.image(PickaxeProfile(yaw=-45, pitch=25, roll=-10))
    second = engine.image(PickaxeProfile(yaw=70, pitch=-20, roll=60))
    assert first != second
    assert first.hasAlphaChannel() and first.pixelColor(0, 0).alpha() == 0
    assert sum(first.pixelColor(x, y).alpha() > 0 for x in range(0, 512, 8) for y in range(0, 512, 8)) > 100
    assert engine.image(PickaxeProfile(yaw=-45, pitch=25, roll=-10)).cacheKey() == first.cacheKey()
    assert engine.image(PickaxeProfile()).cacheKey() == engine.original.cacheKey()


def test_mouse_drag_rotate_and_wheel_update_actual_game_without_touching_program(window):
    window.start(True)
    window.step()
    model = deepcopy(window.controller.robot.__dict__)
    log, source = window.output_path.read_bytes(), window.source.toPlainText()
    window.show_pickaxe_editor()
    tool = window.pickaxe_editor
    tool.resize(1100, 680)
    QTest.qWait(30)
    preview = tool.preview
    start = preview.viewport_rect().center().toPoint()
    before = tool.profile
    QTest.mousePress(preview, Qt.MouseButton.LeftButton, pos=start)
    QTest.mouseMove(preview, start + QPoint(-50, -30))
    QTest.mouseRelease(preview, Qt.MouseButton.LeftButton, pos=start + QPoint(-50, -30))
    assert tool.profile.x < before.x and tool.profile.y < before.y
    QTest.mousePress(preview, Qt.MouseButton.RightButton, pos=start)
    QTest.mouseMove(preview, start + QPoint(30, 20))
    QTest.mouseRelease(preview, Qt.MouseButton.RightButton, pos=start + QPoint(30, 20))
    QTest.qWait(100)
    assert tool.profile.yaw == before.yaw + 15 and tool.profile.pitch == before.pitch + 10
    wheel = QWheelEvent(QPointF(start), QPointF(preview.mapToGlobal(start)), QPoint(), QPoint(0, 120),
                        Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.ScrollUpdate, False)
    QApplication.sendEvent(preview, wheel)
    assert tool.profile.scale == before.scale + 5
    assert window.game.camera.pickaxe_profile == tool.profile
    assert window.game.camera.pickaxe.cacheKey() == tool.image.cacheKey()
    assert window.controller.robot.__dict__ == model
    assert window.output_path.read_bytes() == log and window.source.toPlainText() == source
    assert window.controller.engine.count == 1 and window.controller.state == 'debug'


def test_cancel_rolls_back_live_preview_and_pending_render(window):
    original = window.game.camera.pickaxe_profile
    original_image = window.game.camera.pickaxe.cacheKey()
    window.show_pickaxe_editor()
    tool = window.pickaxe_editor
    tool.adjust({'x': 85, 'yaw': -30})
    assert tool.render_timer.isActive()
    QTest.keyClick(tool, Qt.Key.Key_Escape)
    QTest.qWait(100)
    assert window.pickaxe_editor is None
    assert window.game.camera.pickaxe_profile == original
    assert window.game.camera.pickaxe.cacheKey() == original_image
    assert window.settings.value(SETTINGS_KEY) is None


def test_save_flushes_pending_render_and_profile_survives_reopen(window):
    window.show_pickaxe_editor()
    tool = window.pickaxe_editor
    tool.adjust({'x': 87.5, 'y': 33, 'scale': 110, 'yaw': -55, 'pitch': 15, 'roll': 25})
    expected = tool.profile
    QTest.mouseClick(tool.save_button, Qt.MouseButton.LeftButton)
    assert tool.result() == QDialog.DialogCode.Accepted
    assert PickaxeProfile.load(window.settings) == expected
    assert window.game.camera.pickaxe.cacheKey() == renderer().image(expected).cacheKey()
    reopened = MainWindow(window.input_path, window.output_path, settings_store=window.settings)
    assert reopened.game.camera.pickaxe_profile == expected
    assert reopened.game.camera.pickaxe == renderer().image(expected)
    reopened.close()
    reopened.deleteLater()


def test_profile_export_import_validation_and_reset_are_transactional(window, tmp_path):
    window.show_pickaxe_editor()
    tool = window.pickaxe_editor
    tool.adjust({'x': 93.2, 'roll': -35})
    expected = tool.profile
    path = tmp_path / 'profil.json'
    assert tool.export_profile(path)
    QTest.mouseClick(tool.reset_button, Qt.MouseButton.LeftButton)
    assert tool.profile == PickaxeProfile()
    assert tool.import_profile(path)
    assert tool.profile == expected
    path.write_text('{"version": 1, "x": "rossz"}', encoding='utf-8')
    assert not tool.import_profile(path)
    assert tool.profile == expected and tool.message.isVisible()
    assert not tool.export_profile(tmp_path / 'missing' / 'profile.json')
    assert tool.profile == expected
    tool.reject()
    assert window.game.camera.pickaxe_profile == PickaxeProfile()


@pytest.mark.parametrize('key,value', [('yaw', float('nan')), ('x', 151), ('scale', 0), ('pitch', True), ('roll', '90')])
def test_malformed_stored_profile_falls_back_safely(window, key, value):
    data = json.loads(PickaxeProfile().to_json())
    data[key] = value
    window.settings.setValue(SETTINGS_KEY, json.dumps(data))
    assert PickaxeProfile.load(window.settings) == PickaxeProfile()


@pytest.mark.parametrize('size', [(860, 500), (1120, 700)])
def test_tool_controls_and_preview_fit_and_aspect_changes(window, size):
    window.show_pickaxe_editor()
    tool = window.pickaxe_editor
    tool.resize(*size)
    QTest.qWait(30)
    assert tool.rect().contains(tool.save_button.geometry().translated(tool.save_button.parentWidget().mapTo(tool, QPoint())))
    for index in range(tool.aspect.count()):
        tool.aspect.setCurrentIndex(index)
        rect = tool.preview.viewport_rect()
        assert rect.width() / rect.height() == pytest.approx(tool.aspect.currentData())
        assert tool.preview.rect().contains(rect.toAlignedRect())


def test_pose_changes_invalidate_world_and_glass_but_fov_keeps_tool_scale(window):
    camera = window.game.camera
    original = camera.glass_frame().cacheKey()
    profile = replace(camera.pickaxe_profile, x=80, scale=125)
    camera.set_pickaxe(profile)
    assert camera.glass_frame().cacheKey() != original
    rectangle = profile.rectangle(camera.width(), camera.height())
    for fov in (70, 95, 110):
        camera.set_fov(fov)
        assert camera.pickaxe_profile.rectangle(camera.width(), camera.height()) == rectangle
