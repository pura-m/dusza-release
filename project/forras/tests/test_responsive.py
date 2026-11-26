"""Ablakméret-váltások és letisztított blokkvezérlés valódi Qt-eseményekkel."""
from copy import deepcopy
from pathlib import Path

import pytest
from PySide6.QtCore import QPoint, QRect, QSettings, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from gui.block_widgets import BlockDialog
from gui.main_window import MainWindow

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def window(app, tmp_path):
    settings = QSettings(str(tmp_path / 'responsive.ini'), QSettings.Format.IniFormat)
    instance = MainWindow(ROOT / 'examples/input_video_complete.txt', tmp_path / 'output.txt', settings_store=settings)
    instance.show()
    app.processEvents()
    yield instance
    instance.saved_source = instance.source.toPlainText()
    instance.close()


def test_resize_cycle_scales_content_and_keeps_program_and_custom_layout(window):
    workspace = window.game
    workspace.map_panel.move(workspace.map_panel.x() - 20, workspace.map_panel.y() + 20)
    workspace.remember_geometry('map')
    saved = deepcopy(workspace.custom)
    baseline = workspace.map_panel.geometry()
    font_size = window.source.font().pixelSize()
    window.start(True)
    window.step()
    engine = window.controller.engine
    model, log = deepcopy(engine.robot.__dict__), window.output_path.read_bytes()
    source = window.source.toPlainText()
    cursor = window.source.textCursor().position()
    for size in ((960, 540), (2560, 1440), (3440, 1440), (3840, 2160)):
        window.resize(*size)
        QTest.qWait(60)
        for button in [*window.execution_bar.buttons, window.speed]:
            rect = QRect(button.mapTo(workspace.editor_panel, QPoint(0, 0)), button.size())
            assert workspace.editor_panel.rect().contains(rect)
    assert workspace.editor_panel.width() > 1500 and workspace.editor_panel.height() > 900
    assert window.source.font().pixelSize() > 2 * font_size
    assert window.controller.engine is engine and engine.count == 1
    assert engine.robot.__dict__ == model and window.output_path.read_bytes() == log
    assert window.source.toPlainText() == source and window.source.textCursor().position() == cursor
    assert workspace.custom == saved
    window.resize(1440, 900)
    QTest.qWait(60)
    assert workspace.map_panel.geometry() == baseline
    assert window.source.font().pixelSize() == font_size


@pytest.mark.parametrize('size', [(960, 540), (1366, 768), (1920, 1080), (3840, 2160)])
def test_editor_controls_and_block_rows_fit_panel(window, size):
    window.resize(*size)
    QTest.qWait(60)
    panel = window.game.editor_panel
    for widget in [window.editor.add_button, window.editor.position, window.editor.tree,
                   window.editor_tabs.tabBar(), *window.execution_bar.buttons, window.speed]:
        bounds = QRect(widget.mapTo(panel, QPoint(0, 0)), widget.size())
        assert panel.rect().contains(bounds)
    assert window.editor.tree.viewport().height() >= 4 * window.editor.tree.sizeHintForRow(0)
    assert window.source.isHidden()  # A második forrásnézet a Kód fülön elérhető.
    window.focus_code()
    assert window.source.isVisible() and window.source.toPlainText() == window.document.source


def test_block_delete_and_undo_work_from_keyboard(window):
    window.source.replace_source('while true\n  print 1\nprint 2\n')
    tree = window.editor.tree
    tree.setCurrentItem(tree.topLevelItem(0))
    window.activateWindow()
    tree.setFocus()
    QTest.qWait(20)
    QTest.keyClick(tree, Qt.Key.Key_Delete)
    assert window.source.toPlainText() == 'print 2\n'
    window.undo_action.trigger()
    assert window.source.toPlainText() == 'while true\n  print 1\nprint 2\n'


def test_enter_opens_real_block_dialog_and_updates_source(window):
    window.source.replace_source('print 1\n')
    tree = window.editor.tree
    tree.setCurrentItem(tree.topLevelItem(0))
    window.activateWindow()
    tree.setFocus()
    QTest.qWait(20)
    opened = []

    def edit():
        dialog = QApplication.activeModalWidget()
        assert isinstance(dialog, BlockDialog)
        opened.append(dialog.kind_combo.currentData())
        dialog.first.setText('42')
        dialog.accept()

    QTimer.singleShot(0, edit)
    QTest.keyClick(tree, Qt.Key.Key_Return)
    assert opened == ['print']
    assert window.source.toPlainText() == 'print 42\n'


def test_block_debugger_marks_else_line_without_changing_selection(window):
    window.source.replace_source('if false\n  print 1\nelse\n  print 2\n')
    tree = window.editor.tree
    tree.setCurrentItem(tree.topLevelItem(0))
    selected = window.editor.selected_line()
    window.start(True)
    window.step()
    assert window.controller.engine.next_line == 3
    assert window.editor.highlighted_line == 3
    assert window.editor.line_items(3)[0].text(1) == 'else'
    QTest.qWait(20)
    row = tree.visualItemRect(window.editor.line_items(3)[0])
    # A megjelenített képpont változzon, ne csak a modellben tárolt szín.
    probe = row.topRight() + QPoint(-20, row.height() // 2)
    highlighted = tree.viewport().grab().toImage().pixelColor(probe)
    assert window.editor.selected_line() == selected
    window.step()
    assert window.editor.highlighted_line == 4
    QTest.qWait(20)
    cleared = tree.viewport().grab().toImage().pixelColor(probe)
    assert highlighted.lightness() > cleared.lightness() + 15
    window.controller.stop()
    # Újraépítés kiemelt, majd törölt elemekkel is biztonságos marad.
    for _ in range(3):
        window.editor.rebuild()
    window.source.replace_source('print 9\n')
    assert window.editor.line_items(3) == []
