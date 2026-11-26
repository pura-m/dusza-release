"""Valós mentési, futási és hibajelzések képernyőképei, elkülönített beállításokkal."""
import argparse
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dpi', type=float, default=1.)
    args = parser.parse_args()
    os.environ['QT_QPA_PLATFORM'] = 'offscreen'
    os.environ['QT_SCALE_FACTOR'] = str(args.dpi)
    from PySide6.QtCore import QRectF, QSettings
    from PySide6.QtGui import QFontDatabase
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from gui.main_window import MainWindow

    app = QApplication([])
    app.setStyle('Fusion')
    for name in ('segoeui.ttf', 'consola.ttf'):
        QFontDatabase.addApplicationFont(str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / name))
    folder = ROOT / f'.work/notifications/dpi{int(args.dpi * 100)}'
    folder.mkdir(parents=True, exist_ok=True)
    input_path = folder / 'robotprogram.txt'
    shutil.copyfile(ROOT / 'examples/input_video_complete.txt', input_path)
    settings = QSettings(str(folder / 'settings.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = MainWindow(input_path, folder / 'output.txt', settings_store=settings)
    window.set_reduced_motion(True)
    window.show()
    center = window.game.notifications
    now = [100.]
    center.clock = lambda: now[0]

    def capture(name):
        now[0] += .5
        QTest.qWait(80)
        for _, rect, _ in center.cards:
            assert QRectF(center.rect()).contains(rect)
        window.grab().save(str(folder / f'{name}.png'))

    for width, height in [(960, 540), (1366, 768), (1920, 1080), (3440, 1440), (3840, 2160)]:
        window.resize(width, height)
        center.clear()
        window.save_file()
        capture(f'saved_{width}')
    window.resize(1440, 900)
    window.start(True)
    while window.controller.active:
        window.step()
    window.save_file()
    window.manual('mine')
    window.manual('mine')
    capture('stack')
    window.set_accent('#a855f7')
    capture('accent')
    center.clear()
    window.controller.output_path = folder / 'missing' / 'output.txt'
    window.start(True)
    capture('error')
    window.game.toggle_hud()
    capture('hidden_hud')
    window.close()
    print(f'9 Qt-kepernyokep, DPI={args.dpi}: {folder}')


if __name__ == '__main__':
    main()
