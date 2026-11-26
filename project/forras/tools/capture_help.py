"""A közös súgó és a választómezős blokkablak tényleges Qt-képei."""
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
from gui.block_widgets import BlockDialog
from gui.main_window import MainWindow
from gui.value_choice import variable_names


def main():
    app = QApplication([])
    app.setStyle('Fusion')
    for name in ('segoeui.ttf', 'consola.ttf'):
        QFontDatabase.addApplicationFont(str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / name))
    folder = ROOT / '.work/helper/screens'
    folder.mkdir(parents=True, exist_ok=True)
    settings = QSettings(str(folder / 'settings.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = MainWindow(ROOT / 'examples/input_video_complete.txt', folder / 'output.txt', settings_store=settings)
    window.resize(1280, 720)
    window.show()
    window.show_help()
    helper = window.syntax_help

    def capture(widget, name):
        QTest.qWait(60)
        assert widget.grab().save(str(folder / name))

    capture(helper, 'guide.png')
    helper.open_topic('isThere')
    capture(helper, 'syntax.png')
    helper.category.setCurrentText('Példák')
    capture(helper, 'examples.png')
    helper.resize(700, 460)
    capture(helper, 'help_small.png')
    helper.search.setText('nincsilyen')
    capture(helper, 'empty_search.png')
    helper.close()
    dialog = BlockDialog('set', parent=window, variables=variable_names(window.document.program))
    dialog.target.setText('arany')
    dialog.operator.setCurrentIndex(dialog.operator.findData('isThere'))
    dialog.first.setCurrentIndex(dialog.first.findData('2'))
    dialog.show()
    capture(dialog, 'sensor_block.png')
    dialog.first.showPopup()
    capture(dialog.first.view().window(), 'sensor_choices.png')
    dialog.first.hidePopup()
    dialog.kind_combo.setCurrentIndex(dialog.kind_combo.findData('turn'))
    dialog.first.setCurrentIndex(dialog.first.findData('3'))
    capture(dialog, 'turn_block.png')
    dialog.reject()
    window.close()
    print(f'8 Qt-kepernyokep: {folder}')


if __name__ == '__main__':
    main()
