"""Jateknezet kepernyokepei a valodi Qt-alkalmazasbol."""
import os
from pathlib import Path
import sys
import time

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtCore import QSettings
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow


def main() -> None:
    app = QApplication([])
    for filename in ['segoeui.ttf', 'segoeuib.ttf', 'consola.ttf']:
        font_path = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / filename
        if font_path.exists():
            QFontDatabase.addApplicationFont(str(font_path))
    app.setStyle('Fusion')
    app.setFont(QFont('Segoe UI', 10))
    output = ROOT / '.work/screenshots'
    output.mkdir(parents=True, exist_ok=True)
    settings = QSettings(str(output / 'capture_game.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', output / 'game_log.txt', settings_store=settings)
    window.show()
    window.focus_code()
    window.toggle_game(True)

    def capture(filename):
        QTest.qWait(360)
        window.grab().save(str(output / filename))

    for width, height in [(1440, 900), (1920, 1080), (1000, 680)]:
        window.resize(width, height)
        capture(f'game_{width}.png')
    window.resize(1440, 900)
    window.start(True)
    for _ in range(18):
        window.controller.advance()
    capture('game_debug.png')
    while window.controller.active:
        window.controller.advance()
    window.game.inspector.setCurrentIndex(1)
    capture('game_completed.png')
    window.manual('left')
    capture('game_turn.png')
    window.editor_tabs.setCurrentWidget(window.block_page)
    capture('game_blocks.png')
    window.resize(1000, 680)
    capture('game_blocks_1000.png')
    window.source.replace_source('set count to\n')
    capture('game_error_1000.png')
    window.source.replace_source(window.saved_source)
    window.resize(1440, 900)
    window.toggle_game(False)
    capture('game_return.png')
    started = time.perf_counter()
    for _ in range(10):
        window.game.camera.render_world(560, 320)
    print(f'560x320 render, 10 frame atlaga: {(time.perf_counter() - started) * 100:.1f} ms')
    window.close()
    print(output)


if __name__ == '__main__':
    main()
