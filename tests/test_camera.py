"""Kamerafordulás és látómező: folytonos megjelenítés, változatlan végrehajtás."""
from copy import deepcopy
from math import atan2, degrees, pi, radians

import pytest
from PySide6.QtCore import QSettings, Qt
from PySide6.QtTest import QTest

from core.maze import parse_input
from core.robot import Robot
from gui.game_view import GameView
from gui.main_window import MainWindow
from gui.raycast import cast_ray


@pytest.fixture
def camera(app):
    view = GameView(Robot(parse_input('3 5\n.....\n.>...\n.....\n').maze))
    view.resize(640, 400)
    view.show()
    app.processEvents()
    yield view
    view.close()


def test_turn_eases_at_both_ends_and_finishes_at_exact_model_pose(camera):
    camera.robot.turn_by(1)
    camera.set_robot(camera.robot)
    model = deepcopy(camera.robot.__dict__)
    duration = camera.motion_duration_ms
    angles = [camera.sample_camera(duration * i / 10)[2] for i in range(11)]
    steps = [abs(b - a) for a, b in zip(angles, angles[1:])]
    assert 280 <= duration <= 400
    assert angles[5] == pytest.approx(-pi / 4)
    assert all(b < a for a, b in zip(angles, angles[1:]))
    assert steps[0] < steps[4] / 5 and steps[-1] < steps[5] / 5
    assert camera.sample_camera(duration) == camera.pose(camera.robot)
    assert camera.robot.__dict__ == model


def test_retarget_between_frames_starts_at_current_interpolated_pose(camera):
    class Clock:
        def elapsed(self):
            return 123

        def start(self):
            pass

    camera.robot.turn_by(1)
    camera.set_robot(camera.robot)
    expected = camera.sample_camera(123)
    stale = camera.camera
    camera.clock = Clock()
    camera.robot.turn_by(1)
    camera.set_robot(camera.robot)
    assert expected != stale
    assert camera.camera == pytest.approx(expected)
    assert camera.sample_camera(0) == pytest.approx(expected)
    assert camera.sample_camera(camera.motion_duration_ms) == camera.pose(camera.robot)


def test_turn_crosses_angle_boundary_using_short_arc(camera):
    camera.origin = (1.5, 1.5, radians(170))
    camera.target = (1.5, 1.5, radians(-170))
    middle = camera.sample_camera(camera.motion_duration_ms / 2)
    assert degrees(middle[2]) == pytest.approx(180)
    assert camera.sample_camera(camera.motion_duration_ms) == camera.target


def test_wider_fov_renders_more_of_world_and_invalidates_glass_cache(camera, monkeypatch):
    rays = []

    def record(cells, x, y, dx, dy):
        rays.append(degrees(atan2(dy, dx)))
        return cast_ray(cells, x, y, dx, dy)

    monkeypatch.setattr('gui.game_view.cast_ray', record)
    spans, images = [], []
    for fov in (70, 95, 110):
        camera.set_fov(fov)
        rays.clear()
        images.append(camera.world_frame().copy())
        spans.append(max(rays) - min(rays))
    assert spans == pytest.approx([70, 95, 110], abs=.3)
    assert images[0] != images[1] != images[2]
    before = camera.glass_frame().cacheKey()
    camera.set_fov(70)
    assert camera.glass_frame().cacheKey() != before


def test_fov_control_persists_without_changing_live_debugger(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 3\n>.#\nprint 7\nwhile true\n', encoding='utf-8')
    settings = QSettings(str(tmp_path / 'camera.ini'), QSettings.Format.IniFormat)
    window = MainWindow(path, tmp_path / 'output.txt', settings_store=settings)
    window.show()
    assert window.game.camera.fov_degrees == 95
    window.start(True)
    window.step()
    engine = window.controller.engine
    before = deepcopy(engine.robot.__dict__)
    log = window.output_path.read_bytes()
    window.show_appearance()
    QTest.keyClick(window.appearance.fov, Qt.Key.Key_End)
    assert window.appearance.fov.value() == window.game.camera.fov_degrees == 110
    assert window.appearance.fov_value.text() == '110°'
    assert settings.value('camera/fov', type=int) == 110
    assert window.controller.engine is engine and engine.count == 1
    assert engine.robot.__dict__ == before and window.output_path.read_bytes() == log
    window.close()
    reopened = MainWindow(path, tmp_path / 'reopened.txt', settings_store=settings)
    reopened.show_appearance()
    assert reopened.game.camera.fov_degrees == reopened.appearance.fov.value() == 110
    QTest.keyClick(reopened.appearance.fov, Qt.Key.Key_Home)
    assert reopened.appearance.fov.value() == reopened.game.camera.fov_degrees == 70
    assert reopened.appearance.fov_value.text() == '70°'
    reopened.close()


@pytest.mark.parametrize('stored,expected', [('broken', 95), ('0', 70), ('999', 110)])
def test_invalid_saved_fov_recovers_to_usable_range(camera, stored, expected):
    camera.set_fov(stored)
    assert camera.fov_degrees == expected
    assert not camera.world_frame().isNull()


def test_economy_reduces_frame_and_blur_work_preserving_model_and_normal_image(camera):
    camera.resize(1440, 900)
    normal = camera.world_frame().copy()
    normal_glass = camera.glass_frame()
    model = deepcopy(camera.robot.__dict__)
    camera.set_quality('economy')
    smaller = camera.world_frame()
    smaller_glass = camera.glass_frame()
    assert smaller.width() == 360 < normal.width() == 560
    assert smaller_glass.width() == 360 and normal_glass.width() == 560
    assert smaller.width() / smaller.height() == normal.width() / normal.height()
    assert camera.animation.interval() == 34 and not camera.animation.isActive()
    assert camera.glass_frame().cacheKey() == smaller_glass.cacheKey()
    camera.set_quality('normal')
    assert camera.world_frame() == normal and camera.robot.__dict__ == model
    assert camera.animation.interval() == 16


def test_graphics_choice_persists_during_debug_and_keeps_animation_target(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 3\n>.#\nturn by 1\nprint 7\n', encoding='utf-8')
    settings = QSettings(str(tmp_path / 'graphics.ini'), QSettings.Format.IniFormat)
    window = MainWindow(path, tmp_path / 'output.txt', settings_store=settings)
    window.show()
    try:
        window.start(True)
        window.step()
        engine = window.controller.engine
        camera = window.game.camera
        target, origin = camera.target, camera.origin
        log = window.output_path.read_bytes()
        window.show_appearance()
        window.appearance.quality.setCurrentIndex(1)
        assert camera.quality == 'economy' and camera.animation.isActive()
        assert camera.target == target and camera.origin == origin
        assert window.controller.engine is engine and engine.count == 1
        assert window.output_path.read_bytes() == log
        assert settings.value('camera/quality') == 'economy'
    finally:
        window.close()
    reopened = MainWindow(path, tmp_path / 'reopened.txt', settings_store=settings)
    try:
        reopened.show_appearance()
        assert reopened.game.camera.quality == reopened.appearance.quality.currentData() == 'economy'
    finally:
        reopened.close()


@pytest.mark.parametrize('stored', ['broken', None, 99])
def test_invalid_graphics_quality_falls_back_to_normal(camera, stored):
    camera.set_quality(stored)
    assert camera.quality == 'normal' and camera.animation.interval() == 16
