"""A csákánybeállító tényleges Qt-képei és egy megosztható mintaprofil."""
import os
from pathlib import Path
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QSettings
from PySide6.QtGui import QFontDatabase
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow


def main():
    app = QApplication([])
    app.setStyle('Fusion')
    for name in ('segoeui.ttf', 'consola.ttf'):
        QFontDatabase.addApplicationFont(str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / name))
    folder = ROOT / '.work/pickaxe/editor'
    folder.mkdir(parents=True, exist_ok=True)
    settings = QSettings(str(folder / 'settings.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', folder / 'output.txt', settings_store=settings)
    window.resize(1440, 900)
    window.show()
    window.show_pickaxe_editor()
    tool = window.pickaxe_editor
    tool.resize(1120, 700)
    QTest.qWait(100)
    tool.grab().save(str(folder / 'default.png'))
    tool.adjust({'x': 94, 'y': 32, 'scale': 110, 'yaw': 25, 'pitch': -10, 'roll': -5})
    tool.render_preview()
    QTest.qWait(80)
    tool.grab().save(str(folder / 'custom.png'))
    tool.export_profile(folder / 'custom.json')
    tool.resize(860, 500)
    QTest.qWait(80)
    tool.grab().save(str(folder / 'small.png'))
    tool.accept()
    QTest.qWait(150)
    window.grab().save(str(folder / 'saved_in_game.png'))
    window.close()
    print(f'4 Qt-kepernyokep es profil: {folder}')


if __name__ == '__main__':
    main()
