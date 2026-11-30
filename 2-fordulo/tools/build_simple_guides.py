"""Qt-képernyőképek és a második forduló dokumentációja PDF-ben.

Futtatás a projektből: .venv/Scripts/python.exe tools/build_simple_guides.py
A dokumentáció Markdown-forrásait nem írja át. Csak PySide6 szükséges.
"""
import os
from contextlib import redirect_stderr
from pathlib import Path
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QMarginsF, QPoint, QRectF, QSettings, Qt, QUrl
from PySide6.QtGui import QFont, QFontDatabase, QImage, QPainter, QPdfWriter, QPageSize, QTextCursor, QTextDocument
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QToolButton

from core.maze import read_input
from gui import main_window
from gui.block_widgets import BlockDialog
from gui.mining_dialog import MiningDialog

IMAGES = ROOT / 'docs/images/kezikonyv'
WORK = ROOT / '.work/guide-capture'


def capture(widget, filename):
    QApplication.processEvents()
    QTest.qWait(60)
    if not widget.grab().save(str(IMAGES / filename)):
        raise RuntimeError(f'Nem menthető a kép: {filename}')


def make_window(filename, settings_name='normal'):
    settings = QSettings(str(WORK / f'{settings_name}.ini'), QSettings.Format.IniFormat)
    settings.clear()
    window = main_window.MainWindow(ROOT / 'examples' / filename, WORK / 'output.txt', settings_store=settings)
    window.reduced_motion = True
    window.game.camera.reduced_motion = True
    window.resize(1280, 800)
    window.show()
    QApplication.processEvents()
    return window


def close_window(window):
    window.saved_source = window.source.toPlainText()
    window.saved_maze = window.input_document.maze
    window.close()
    window.deleteLater()
    QApplication.processEvents()


def screenshots():
    IMAGES.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    window = make_window('input_large_mine.txt')
    window.output_tabs.setCurrentWidget(window.mining_manual)
    capture(window, '01-banya.png')
    window.game.inspector_panel.move(40, 150)
    window.game.inspector_panel.resize(470, 240)
    capture(window.game.inspector_panel, '02-kezi.png')
    close_window(window)

    window = make_window('input_lists.txt')
    window.start(True)
    for _ in range(6):
        window.step()
    window.output_tabs.setCurrentWidget(window.variables_panel)
    window.game.inspector_panel.move(40, 150)
    window.game.inspector_panel.resize(530, 300)
    capture(window.game.inspector_panel, '03-lista.png')
    window.controller.stop()

    dialog = BlockDialog('list.append', parent=window, variables=['adatok'])
    dialog.target.setText('adatok')
    dialog.first.setText('7')
    dialog.show()
    dialog.adjustSize()
    capture(dialog, '04-listablokk.png')
    dialog.close()
    dialog = BlockDialog('set', parent=window, variables=['biztonsagos'])
    dialog.target.setText('biztonsagos')
    dialog.operator.setCurrentIndex(dialog.operator.findData('mine.safe'))
    dialog.show()
    dialog.adjustSize()
    capture(dialog, '05-erzekeloblokk.png')
    dialog.close()
    close_window(window)

    window = make_window('input_support.txt')
    dialog = MiningDialog(window.controller.maze, window)
    dialog.resize(680, 560)
    dialog.show()
    capture(dialog, '06-beallitasok.png')
    dialog.close()
    window.start(True)
    while window.controller.active:
        window.step()
    assert window.controller.state == 'completed'
    assert window.controller.robot.energy == 84
    assert window.console.toPlainText() == 'true'
    assert window.output_path.read_text(encoding='utf-8') == (
        '1 mine.support 95\n2 mine.safe true\n3 print true\n4 mine.drill 84\nEOR\n')
    window.game.notifications.clear()
    window.game.map_panel.move(40, 150)
    window.game.map_panel.resize(450, 340)
    capture(window.game.map_panel, '07-tamasz.png')
    window.open_log()
    window.game.inspector_panel.move(40, 150)
    window.game.inspector_panel.resize(620, 340)
    window.log_view.verticalScrollBar().setValue(0)
    capture(window.game.inspector_panel, '08-naplo.png')
    close_window(window)

    # Valódi végzetes leállás és helyreállítási fájl, elkülönített beállításokkal.
    original_recovery = main_window.recovery_directory
    main_window.recovery_directory = lambda: WORK / 'recovery'
    try:
        window = make_window('input_collapse.txt', 'recovery')
        window.source.replace_source('mine.drill\nprint 7\n')
        with (WORK / 'fatal-capture.txt').open('w', encoding='utf-8') as error_log, redirect_stderr(error_log):
            window.manual('drill')
        assert window.exit_code == 1 and not window.isVisible()
        assert window.recovery_path.is_file()
        settings = window.settings
        window.deleteLater()
        QApplication.processEvents()
        window = main_window.MainWindow(ROOT / 'examples/input_large_mine.txt', WORK / 'reopened-output.txt', settings_store=settings)
        window.resize(1280, 800)
        window.show()
        more = next(button for button in window.findChildren(QToolButton)
                    if button.accessibleName() == 'További műveletek')
        menu = more.menu()
        menu.popup(more.mapToGlobal(QPoint(0, more.height())))
        menu.setActiveAction(window.recovery_action)
        assert window.recovery_action.isEnabled()
        capture(menu, '09-helyreallitas.png')
        menu.hide()
        close_window(window)
    finally:
        main_window.recovery_directory = original_recovery


def size_images(document, base_path, available_width):
    changes = []
    block = document.begin()
    while block.isValid():
        iterator = block.begin()
        while not iterator.atEnd():
            fragment = iterator.fragment()
            if fragment.isValid() and fragment.charFormat().isImageFormat():
                fmt = fragment.charFormat().toImageFormat()
                source = base_path / fmt.name()
                image = QImage(str(source))
                if image.isNull():
                    raise ValueError(f'Hiányzó dokumentációs kép: {source}')
                # A blokkablakok természetes méretben is olvashatók; a főablak zsugorodik.
                width = min(image.width(), available_width)
                if '01-banya' in fmt.name():
                    width = min(width, 610)
                elif any(name in fmt.name() for name in ('04-listablokk', '05-erzekeloblokk')):
                    width = min(width, 390)
                elif '06-beallitasok' in fmt.name():
                    width = min(width, 560)
                elif '07-tamasz' in fmt.name():
                    width = min(width, 360)
                elif '09-helyreallitas' in fmt.name():
                    width = min(width, 320)
                fmt.setWidth(width)
                fmt.setHeight(width * image.height() / image.width())
                changes.append((fragment.position(), fragment.length(), fmt))
            iterator += 1
        block = block.next()
    for position, length, fmt in changes:
        cursor = QTextCursor(document)
        cursor.setPosition(position)
        cursor.setPosition(position + length, QTextCursor.MoveMode.KeepAnchor)
        cursor.setCharFormat(fmt)


def pdf_from_markdown(name):
    source = ROOT / 'docs' / f'{name}.md'
    pages = source.read_text(encoding='utf-8').split('<!-- oldaltörés -->')
    writer = QPdfWriter(str(ROOT / f'{name}.pdf'))
    writer.setResolution(96)
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    writer.setPageMargins(QMarginsF(17, 15, 17, 17))
    title = {'felhasznaloi_kezikonyv': 'Felhasználói kézikönyv',
             'megrendeloi_funkcio': 'Megrendelői funkció',
             'kiterjesztes': 'A MineScript listaműveletei'}[name]
    writer.setTitle(f'MineScript – {title}')
    writer.setCreator('MineScript dokumentáció')
    painter = QPainter(writer)
    try:
        for index, page in enumerate(pages):
            if index:
                writer.newPage()
            doc = QTextDocument()
            doc.documentLayout().setPaintDevice(writer)
            doc.setDefaultFont(QFont('Segoe UI', 10))
            doc.setDocumentMargin(0)
            doc.setBaseUrl(QUrl.fromLocalFile(str(source.parent) + '/'))
            doc.setMarkdown(page.strip())
            doc.setTextWidth(writer.width())
            size_images(doc, source.parent, writer.width())
            height = doc.size().height()
            available = writer.height() - 35
            if height > available:
                raise ValueError(f'{name}, {index + 1}. oldal túl hosszú: {height:.0f} > {available}')
            doc.drawContents(painter, QRectF(0, 0, writer.width(), available))
            painter.setFont(QFont('Segoe UI', 8))
            painter.setPen(Qt.GlobalColor.darkGray)
            painter.drawText(QRectF(0, writer.height() - 22, writer.width(), 22),
                             Qt.AlignmentFlag.AlignRight, f'MineScript · {index + 1} / {len(pages)}')
            print(f'{name}: {index + 1}. oldal, {height:.0f}/{available} képpont')
    finally:
        painter.end()


def main():
    app = QApplication([])
    app.setStyle('Fusion')
    app.setQuitOnLastWindowClosed(False)
    for filename in ('segoeui.ttf', 'segoeuib.ttf', 'consola.ttf'):
        QFontDatabase.addApplicationFont(str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / filename))
    if '--pdf-only' not in sys.argv:
        screenshots()
    for name in ('felhasznaloi_kezikonyv', 'megrendeloi_funkcio', 'kiterjesztes'):
        pdf_from_markdown(name)


if __name__ == '__main__':
    main()
