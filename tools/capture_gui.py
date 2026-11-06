"""Valódi Qt-felületek pillanatképei, kézi és automatizált ellenőrzéshez."""
from pathlib import Path
import os
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
from PySide6.QtGui import QFontDatabase, QFont
from PySide6.QtTest import QTest
from gui.main_window import MainWindow


def main() -> None:
    app = QApplication([])
    # A Windows offscreen Qt-platform nem tölti be a rendszer betűkészleteit.
    for filename in ['segoeui.ttf', 'segoeuib.ttf', 'consola.ttf']:
        font_path = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / filename
        if font_path.exists():
            QFontDatabase.addApplicationFont(str(font_path))
    app.setStyle('Fusion')
    app.setFont(QFont('Segoe UI', 10))
    output = ROOT / '.work/screenshots'
    output.mkdir(parents=True, exist_ok=True)
    settings = QSettings(str(output / 'capture_gui.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', output / 'capture_log.txt', settings_store=settings)
    window.show()
    window.toggle_game(False)
    window.focus_code()

    def capture(filename: str) -> None:
        # A tablak kesleltetett oszlopszelesseg-szamitasa es festese is fejezodjon be.
        QTest.qWait(50)
        window.grab().save(str(output / filename))

    for width, height in [(1440, 900), (1920, 1080), (1080, 720), (1000, 680)]:
        window.resize(width, height)
        capture(f'editor_{width}.png')
    window.resize(1440, 900)
    window.start(True)
    for _ in range(18):
        window.controller.advance()
    capture('debug_1440.png')
    window.editor_tabs.setCurrentWidget(window.block_page)
    capture('debug_blocks_1440.png')
    window.focus_code()
    while window.controller.active:
        window.controller.advance()
    capture('completed_1440.png')
    window.editor_tabs.setCurrentWidget(window.block_page)
    capture('blocks_1440.png')
    window.resize(1000, 680)
    capture('blocks_1000.png')
    window.source.replace_source('set count to\n')
    capture('error_1000.png')
    window.source.replace_source('')
    window.reset()
    capture('empty_1000.png')
    window.show_syntax_help()
    QTest.qWait(50)
    window.syntax_help.grab().save(str(output / 'syntax_help.png'))
    window.syntax_help.resize(700, 460)
    window.syntax_help.search.setText('E_BAD_ARG')
    window.syntax_help.topics.setCurrentRow(window.syntax_help.topics.count() - 1)
    QTest.qWait(50)
    window.syntax_help.grab().save(str(output / 'syntax_help_small.png'))
    window.syntax_help.close()
    window.source.replace_source(window.saved_source)
    window.close()
    print(output)


if __name__ == '__main__':
    main()
