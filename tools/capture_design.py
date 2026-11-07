"""A natív redesign tényleges Qt-ablakai, elkülönített megjelenítési beállításokkal."""
import os
from pathlib import Path
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QPoint, QSettings, Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from gui.block_widgets import BlockDialog
from gui.main_window import MainWindow


def main():
    app = QApplication([])
    app.setStyle('Fusion')
    for filename in ('segoeui.ttf', 'consola.ttf'):
        path = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / filename
        if path.exists():
            QFontDatabase.addApplicationFont(str(path))
    folder = ROOT / '.work/redesign/after'
    folder.mkdir(parents=True, exist_ok=True)
    settings = QSettings(str(folder / 'appearance.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', folder / 'output.txt', settings_store=settings)
    window.show()

    def capture(name, widget=window):
        QTest.qWait(80)
        widget.grab().save(str(folder / name))

    for width, height in [(1000, 680), (1440, 900), (1920, 1080), (3440, 1440)]:
        window.resize(width, height)
        for immersive, mode in [(False, 'workspace'), (True, 'game')]:
            window.toggle_game(immersive)
            window.editor_tabs.setCurrentWidget(window.block_page)
            capture(f'{mode}_blocks_{width}.png')
            window.focus_code()
            capture(f'{mode}_code_{width}.png')
    window.resize(1440, 900)
    window.toggle_game(False)
    window.start(True)
    for _ in range(18):
        window.step()
    capture('debug.png')
    window.editor_tabs.setCurrentWidget(window.block_page)
    capture('debug_blocks.png')
    window.focus_code()
    while window.controller.active:
        window.step()
    window.output_tabs.setCurrentWidget(window.console)
    capture('completed.png')
    window.show_syntax_help()
    capture('help.png', window.syntax_help)
    window.syntax_help.resize(700, 460)
    window.syntax_help.search.setText('E_BAD_ARG')
    capture('help_small.png', window.syntax_help)
    window.syntax_help.close()
    dialog = BlockDialog('set', parent=window)
    dialog.show()
    capture('block_dialog.png', dialog)
    dialog.close()
    window.show_appearance()
    capture('appearance.png', window.appearance)
    window.set_accent('#a855f7')
    window.appearance.sync(window.theme.raw)
    capture('appearance_purple.png', window.appearance)
    window.appearance.close()
    capture('accent.png')
    window.set_accent('#ffffff')
    window.source.replace_source('set count to\n')
    window.resize(1000, 680)
    capture('syntax_error.png')
    window.source.replace_source('')
    window.reset()
    capture('empty.png')
    window.source.replace_source(window.saved_source)
    window.resize(1440, 900)
    window.toggle_game(True)
    window.editor_tabs.setCurrentWidget(window.block_page)

    def drag(widget, delta):
        start = widget.rect().center()
        target = widget.mapToGlobal(start) + delta
        QTest.mousePress(widget, Qt.MouseButton.LeftButton, pos=start)
        QTest.mouseMove(widget, widget.mapFromGlobal(target))
        QTest.mouseRelease(widget, Qt.MouseButton.LeftButton, pos=widget.mapFromGlobal(target))

    drag(window.game.editor_panel.title, QPoint(20, -100))
    drag(window.game.editor_panel.resize_handle, QPoint(-190, -40))
    drag(window.game.map_panel.title, QPoint(-200, 75))
    drag(window.game.map_panel.resize_handle, QPoint(60, 70))
    window.game.set_panel_visible('inspector', False)
    capture('custom_layout.png')
    window.game.show_panel_menu()
    capture('panels_menu.png', window.game.panel_menu)
    window.game.panel_menu.close()
    window.game.toggle_hud()
    capture('hidden_ui.png')
    for fov in (70, 110):
        window.set_fov(fov)
        capture(f'fov_{fov}.png')
    window.set_fov(95)
    window.game.reset_layout()
    window.set_accent('#a855f7')
    capture('glass_purple.png')
    window.set_accent('#ffffff')
    window.close()
    print(folder)


if __name__ == '__main__':
    main()
