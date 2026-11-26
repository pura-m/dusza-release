"""Valós műveletek, értesítési életciklus és a passzív réteg ellenőrzése."""
from copy import deepcopy

import pytest
from PySide6.QtCore import QPoint, QRectF, Qt
from PySide6.QtTest import QTest

from gui.main_window import MainWindow


@pytest.fixture
def window(app, tmp_path):
    path = tmp_path / 'input.txt'
    path.write_text('1 3\n>@#\nprint 1\n', encoding='utf-8')
    widget = MainWindow(path, tmp_path / 'out.txt')
    widget.show()
    app.processEvents()
    widget.set_reduced_motion(True)
    yield widget
    widget.saved_source = widget.source.toPlainText()
    widget.close()
    widget.deleteLater()


def test_real_save_completion_and_manual_warning_are_not_repeated_by_refresh(window):
    center = window.game.notifications
    assert window.save_file()
    assert center.visible[-1].title == 'PROGRAM MENTVE'
    window.start(True)
    window.step()
    assert center.visible[-1].title == 'FUTÁS BEFEJEZVE'
    for _ in range(3):
        window.refresh()
    assert len(center.visible) == 1 and center.visible[0].count == 1
    window.manual('left')
    window.manual('forward')
    assert center.visible[-1].kind == 'warning'
    assert 'fal' in center.visible[-1].text
    window.manual('forward')
    assert center.visible[-1].count == 2


def test_queue_dedup_error_priority_expiry_and_idle_timer(window):
    center = window.game.notifications
    now = [100.]
    center.clock = lambda: now[0]
    center.post('Azonos üzenet')
    now[0] += 1
    center.post('Azonos üzenet')
    assert len(center.visible) == 1 and center.visible[0].count == 2
    assert center.visible[0].expires == 106.
    for i in range(30):
        center.post(f'Üzenet {i}')
    assert len(center.visible) == 3 and len(center.pending) == 12
    center.post('Sikertelen mentés', 'error')
    assert center.visible[-1].kind == 'error'
    assert len(center.visible) == 3 and len(center.pending) <= 12
    pending = center.pending[0]
    now[0] += 20
    center.tick()
    assert pending in center.visible and pending.expires == now[0] + pending.duration
    for _ in range(6):
        now[0] += 20
        center.tick()
    assert not center.visible and not center.pending
    assert center.isHidden() and not center.timer.isActive()


@pytest.mark.parametrize('size', [(960, 540), (1366, 768), (1920, 1080), (3440, 1440), (3840, 2160)])
def test_top_center_stack_wraps_long_plain_text_and_fits_after_resize(window, size):
    center = window.game.notifications
    for kind in ('info', 'warning', 'error'):
        center.post('<b>Őrzött</b> fájl: ' + 'hosszúelérésiút' * 40, kind)
    window.resize(*size)
    QTest.qWait(30)
    assert len(center.cards) == 3
    for _, rect, layout in center.cards:
        assert QRectF(center.rect()).contains(rect)
        assert abs(rect.center().x() - center.width() / 2) < 1
        assert layout.lineCount() <= 3 and layout.text().endswith('…')
    assert center.cards[0][1].top() < center.height() * .25
    assert not center.cards[0][1].intersects(center.cards[1][1])
    assert '<b>Őrzött</b>' in center.accessibleName()


def test_notifications_do_not_take_focus_block_clicks_or_change_execution(window, app):
    window.focus_code()
    window.start(True)
    robot = deepcopy(window.controller.robot.__dict__)
    source = window.source.toPlainText()
    log = window.output_path.read_bytes()
    focus = app.focusWidget()
    center = window.game.notifications
    center.post('A program készen áll.', 'system')
    QTest.qWait(150)
    assert app.focusWidget() is focus
    point = center.cards[0][1].center().toPoint()
    assert window.game.childAt(point) is not center
    # A teljes képernyős réteg alatt valódi mentésgomb is elérhető marad.
    button = window.header_buttons[1]
    target = window.game.childAt(button.mapTo(window.game, button.rect().center()))
    assert target is button
    QTest.mouseClick(target, Qt.MouseButton.LeftButton)
    assert center.visible[-1].title == 'PROGRAM MENTVE'
    assert window.controller.robot.__dict__ == robot
    assert window.source.toPlainText() == source and window.output_path.read_bytes() == log
    window.game.toggle_hud()
    assert center.isVisible()
    window.game.reveal_panel('editor')
    assert center.isVisible()


def test_header_has_no_painted_backdrop_or_blur(window, monkeypatch):
    workspace = window.game
    for key in ('editor', 'map', 'inspector'):
        workspace.set_panel_visible(key, False)
    workspace.header.resize_handle.hide()
    calls = []
    monkeypatch.setattr(workspace.camera, 'glass_frame', lambda: calls.append(True))
    # A fejléc alsó, tartalom nélküli pontján pontosan a kamerakép látszik.
    point = workspace.header.pos() + QPoint(workspace.header.width() // 2, workspace.header.height() - 8)
    image = workspace.grab().toImage()
    background = workspace.camera.grab().toImage()
    assert image.pixelColor(point) == background.pixelColor(point)
    assert not calls


def test_accent_and_reduced_motion_update_existing_notice(window):
    center = window.game.notifications
    now = [100.]
    center.clock = lambda: now[0]
    center.post('Őrzött érték: ű', 'info')
    now[0] += .5
    rect = center.cards[0][1]
    point = (rect.topLeft() + QPoint(1, 12)).toPoint()
    first = center.grab().toImage().pixelColor(point)
    window.set_accent('#22c55e')
    second = center.grab().toImage().pixelColor(point)
    assert first != second and second.green() > second.red()
    assert center.reduced_motion
    window.set_reduced_motion(False)
    assert not center.reduced_motion
    window.reset()
    assert center.isHidden()
