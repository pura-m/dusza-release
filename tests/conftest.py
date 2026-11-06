import os
from pathlib import Path
import pytest

from core.interpreter import Interpreter
from core.maze import parse_input
from core.parser import parse

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')


@pytest.fixture(autouse=True)
def isolated_gui_preferences(request, monkeypatch, tmp_path):
    if 'app' in request.fixturenames:
        from PySide6.QtCore import QSettings
        from gui import main_window
        monkeypatch.setattr(main_window, 'QSettings', lambda *_args:
                            QSettings(str(tmp_path / 'ui.ini'), QSettings.Format.IniFormat))


@pytest.fixture
def run():
    def execute(source: str, map_text: str = '1 5\n>.@.#\n') -> Interpreter:
        engine = Interpreter(parse(source), parse_input(map_text).maze)
        engine.run()
        return engine
    return execute


@pytest.fixture(scope='session')
def app():
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFontDatabase
    application = QApplication.instance() or QApplication([])
    for filename in ['segoeui.ttf', 'segoeuib.ttf', 'consola.ttf']:
        path = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / filename
        if path.exists():
            QFontDatabase.addApplicationFont(str(path))
    yield application
