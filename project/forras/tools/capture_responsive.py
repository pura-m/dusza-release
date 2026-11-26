"""Natív ablakok laptop-, monitor- és TV-méretben, külön DPI-folyamatokhoz is."""
import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dpi', type=float, default=1.)
    parser.add_argument('--output', type=Path, default=ROOT / '.work/responsive/after')
    args = parser.parse_args()
    os.environ['QT_QPA_PLATFORM'] = 'offscreen'
    os.environ['QT_SCALE_FACTOR'] = str(args.dpi)
    from PySide6.QtCore import QPoint, QRect, QSettings
    from PySide6.QtGui import QFontDatabase
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from gui.block_widgets import BlockDialog
    from gui.main_window import MainWindow

    app = QApplication([])
    app.setStyle('Fusion')
    for name in ('segoeui.ttf', 'consola.ttf'):
        QFontDatabase.addApplicationFont(str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / name))
    args.output.mkdir(parents=True, exist_ok=True)
    settings = QSettings(str(args.output / 'settings.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', args.output / 'log.txt', settings_store=settings)
    window.show()
    sizes = [(960, 540), (1000, 680), (1280, 720), (1366, 768), (1440, 900),
             (1920, 1080), (2560, 1440), (3440, 1440), (3840, 2160)]
    if args.dpi != 1:
        sizes = [(1280, 720), (1920, 1080)]
    report = []
    for width, height in sizes:
        window.resize(width, height)
        for immersive in (True, False):
            window.toggle_game(immersive)
            for blocks in (True, False):
                window.editor_tabs.setCurrentWidget(window.block_page if blocks else window.source)
                QTest.qWait(100)
                panels = list(window.game.panels.values())
                assert all(window.game.rect().contains(panel.geometry()) for panel in panels)
                assert all(not a.geometry().intersects(b.geometry()) for i, a in enumerate(panels) for b in panels[i + 1:])
                for control in [*window.execution_bar.buttons, window.speed]:
                    rect = QRect(control.mapTo(window.game.editor_panel, QPoint(0, 0)), control.size())
                    assert window.game.editor_panel.rect().contains(rect), (width, height, immersive, blocks,
                        control.objectName(), rect.getRect(), window.game.editor_panel.rect().getRect())
                name = f'{"game" if immersive else "editor"}_{"blocks" if blocks else "code"}_{width}x{height}.png'
                screenshot = window.grab()
                screenshot.save(str(args.output / name))
                report.append({'image': name, 'logical': [width, height], 'physical': list(screenshot.size().toTuple()),
                               'dpi': window.devicePixelRatioF(), 'ui_scale': window.ui_scale,
                               'font_pixels': window.source.font().pixelSize(),
                               'panels': {key: list(panel.geometry().getRect()) for key, panel in window.game.panels.items()}})
    window.show_appearance()
    QTest.qWait(80)
    window.appearance.grab().save(str(args.output / 'appearance.png'))
    window.appearance.close()
    dialog = BlockDialog('set', parent=window)
    dialog.show()
    QTest.qWait(80)
    dialog.grab().save(str(args.output / 'block_dialog.png'))
    dialog.close()
    (args.output / 'geometry.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    window.close()
    print(f'{len(report) + 2} Qt-kepernyokep, DPI={args.dpi}: {args.output}')


if __name__ == '__main__':
    main()
