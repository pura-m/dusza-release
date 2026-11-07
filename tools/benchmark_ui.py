"""Helyi megjelenítési költségek; nem teljes alkalmazás-FPS mérés."""
import json
import os
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication
from core.maze import parse_input
from core.robot import Robot
from gui.game_view import GameView
from gui.main_window import MainWindow


def main():
    app = QApplication([])
    results = {}
    with TemporaryDirectory(prefix='minescript-benchmark-') as folder:
        temp = Path(folder)
        window = MainWindow(ROOT / 'examples/input_video.txt', temp / 'output.txt',
                            settings_store=QSettings(str(temp / 'settings.ini'), QSettings.Format.IniFormat))
        try:
            window.source.replace_source('while true\n')
            window.start(True)
            # Csak a megjelenítés mintája; a motor nem futtatja ezeket a sorokat.
            window.controller.engine.logger.lines[:] = [f'{i} print {i}' for i in range(1000)]
            window.controller.engine.runtime.variables = {f'x{i}': i for i in range(100)}
            window.refresh(follow=False)
            times = []
            for _ in range(20):
                started = perf_counter()
                window.refresh(follow=False)
                times.append((perf_counter() - started) * 1000)
            results['unchanged_refresh_ms'] = round(median(times), 3)
        finally:
            window.saved_source = window.source.toPlainText()
            window.close()

    camera = GameView(Robot(parse_input('15 15\n>' + '.' * 14 + '\n' + ('.' * 15 + '\n') * 14).maze))
    camera.resize(1440, 900)
    try:
        for quality in ('normal', 'economy'):
            camera.set_quality(quality)
            render, blur = [], []
            for index in range(24):
                camera.camera = (.5, .5, (index % 12) * .05)
                started = perf_counter()
                camera.world_frame()
                render.append((perf_counter() - started) * 1000)
                started = perf_counter()
                camera.glass_frame()
                blur.append((perf_counter() - started) * 1000)
            results[quality] = {'render_ms': round(median(render), 3), 'blur_ms': round(median(blur), 3)}
    finally:
        camera.close()
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
