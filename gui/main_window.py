from pathlib import Path
import sys

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QFont, QColor
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QCheckBox, QComboBox, QDialog, QFileDialog,
    QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMessageBox, QPlainTextEdit,
    QPushButton, QScrollArea, QSplitter, QTableWidget, QTableWidgetItem, QTabWidget, QTextBrowser,
    QToolBar, QVBoxLayout, QWidget,
)

from core.editor import BlockDocument
from core.maze import InputDocument, read_input
from core.runtime import value_text
from gui.block_editor import BlockEditor
from gui.maze_widget import MazeWidget
from gui.source_view import SourceView
from services.execution_controller import ExecutionController

ROOT = Path(__file__).resolve().parents[1]
STATE_NAMES = {
    'ready': 'Futtatásra kész', 'running': 'Program fut', 'debug': 'Nyomkövetés',
    'paused': 'Szüneteltetve', 'stopped': 'Megszakítva', 'completed': 'Futás befejezve',
    'error': 'Futási hiba', 'limit': 'Utasításszám-limit', 'manual': 'Kézi vezérlés',
}


def title(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName('sectionTitle')
    return label


def text_console(placeholder: str) -> QPlainTextEdit:
    widget = QPlainTextEdit()
    widget.setReadOnly(True)
    widget.setFont(QFont('Consolas', 11))
    widget.setPlaceholderText(placeholder)
    return widget


class MainWindow(QMainWindow):
    def __init__(self, input_path: Path | None = None, output_path: Path | None = None) -> None:
        super().__init__()
        self.input_path = input_path or ROOT / 'examples/input_demo.txt'
        self.output_path = output_path or Path.cwd() / 'output.txt'
        self.input_document = read_input(self.input_path)
        self.document = BlockDocument(self.input_document.source)
        self.saved_source = self.document.source
        self.previous_variables: dict[str, int | bool] = {}
        self.controller = ExecutionController(self.input_document.maze, self.output_path, self)
        self.setWindowTitle('MineScript — fejlesztői környezet és robotszimulátor')
        self.resize(1440, 940)
        self.setMinimumSize(1080, 720)
        self.setStyleSheet((Path(__file__).parent / 'styles.qss').read_text(encoding='utf-8'))
        self._create_actions()
        self._create_layout()
        self.controller.changed.connect(self.refresh)
        self.controller.message.connect(self.show_message)
        self.editor.changed.connect(self.document_changed)
        self.editor.message.connect(self.show_message)
        self.document_changed()
        self.refresh()

    def action(self, label: str, callback, shortcut: str = '') -> QAction:
        action = QAction(label, self)
        action.triggered.connect(callback)
        if shortcut:
            action.setShortcut(shortcut)
        return action

    def _create_actions(self) -> None:
        self.open_action = self.action('Bemenet megnyitása…', self.open_file, 'Ctrl+O')
        self.save_action = self.action('Mentés', self.save_file, 'Ctrl+S')
        self.save_as_action = self.action('Mentés másként…', lambda: self.save_file(True), 'Ctrl+Shift+S')
        self.log_action = self.action('Napló megnyitása', self.open_log, 'Ctrl+L')
        self.run_action = self.action('Futtatás', lambda: self.start(False), 'F5')
        self.debug_action = self.action('Nyomkövetés', lambda: self.start(True), 'F6')
        self.step_action = self.action('Következő lépés', self.controller.advance, 'F10')
        self.pause_action = self.action('Szünet', self.controller.pause, 'F8')
        self.stop_action = self.action('Leállítás', self.controller.stop, 'Shift+F5')
        self.reset_action = self.action('Alaphelyzet', self.reset, 'Ctrl+R')
        self.undo_action = self.action('Visszavonás', self.undo, 'Ctrl+Z')
        self.redo_action = self.action('Újraalkalmazás', self.redo, 'Ctrl+Y')
        self.clear_action = self.action('Program törlése', self.clear_program)
        self.help_action = self.action('Használati útmutató', self.show_help, 'F1')
        file_menu = self.menuBar().addMenu('Fájl')
        file_menu.addActions([self.open_action, self.save_action, self.save_as_action, self.log_action])
        file_menu.addSeparator()
        file_menu.addAction(self.action('Kilépés', self.close, 'Alt+F4'))
        edit_menu = self.menuBar().addMenu('Szerkesztés')
        edit_menu.addActions([self.undo_action, self.redo_action, self.clear_action])
        run_menu = self.menuBar().addMenu('Futtatás')
        run_menu.addActions([self.run_action, self.debug_action, self.step_action, self.pause_action, self.stop_action, self.reset_action])
        self.menuBar().addMenu('Súgó').addAction(self.help_action)
        toolbar = QToolBar('Futtatási vezérlők', self)
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.addToolBar(toolbar)
        toolbar.addActions([self.run_action, self.debug_action, self.step_action, self.pause_action, self.stop_action, self.reset_action])
        toolbar.widgetForAction(self.run_action).setObjectName('runButton')
        toolbar.addSeparator()
        toolbar.addWidget(QLabel('Lépésköz  '))
        self.speed = QComboBox()
        self.speed.setAccessibleName('Futtatási sebesség')
        for label, interval in [('Azonnal', 0), ('50 ms', 50), ('200 ms', 200), ('500 ms', 500), ('1 s', 1000)]:
            self.speed.addItem(label, interval)
        self.speed.setCurrentIndex(2)
        self.speed.currentIndexChanged.connect(lambda: self.controller.timer.setInterval(self.speed.currentData()))
        toolbar.addWidget(self.speed)

    def _create_layout(self) -> None:
        root = QWidget()
        root.setObjectName('workspace')
        outer = QVBoxLayout(root)
        outer.setContentsMargins(18, 10, 18, 10)
        outer.setSpacing(12)
        heading = QHBoxLayout()
        product = QLabel('MineScript')
        product.setObjectName('productTitle')
        heading.addWidget(product)
        self.scope = QLabel()
        self.scope.setObjectName('scopeText')
        heading.addWidget(self.scope, 1)
        self.log_button = QPushButton('Napló megnyitása')
        self.log_button.clicked.connect(self.open_log)
        heading.addWidget(self.log_button)
        outer.addLayout(heading)
        self.banner = QLabel()
        self.banner.setObjectName('errorBanner')
        self.banner.setWordWrap(True)
        self.banner.setTextFormat(Qt.TextFormat.PlainText)
        self.banner.hide()
        outer.addWidget(self.banner)
        vertical = QSplitter(Qt.Orientation.Vertical)
        vertical.setChildrenCollapsible(False)
        top = QSplitter(Qt.Orientation.Horizontal)
        top.setChildrenCollapsible(False)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(12, 8, 12, 10)
        self.editor_tabs = QTabWidget()
        block_page = QWidget()
        block_layout = QVBoxLayout(block_page)
        block_layout.setContentsMargins(0, 10, 0, 0)
        self.editor = BlockEditor(self.document)
        self.block_split = QSplitter(Qt.Orientation.Vertical)
        self.block_split.addWidget(self.editor)
        source_panel = QWidget()
        preview_layout = QVBoxLayout(source_panel)
        preview_layout.setContentsMargins(0, 4, 0, 0)
        preview_layout.addWidget(title('Élő forráskód'))
        self.source_preview = SourceView()
        preview_layout.addWidget(self.source_preview)
        self.block_split.addWidget(source_panel)
        self.block_split.setSizes([360, 200])
        block_layout.addWidget(self.block_split)
        self.editor_tabs.addTab(block_page, 'Blokkszerkesztő')
        self.source = SourceView()
        self.editor_tabs.addTab(self.source, 'Forráskód és nyomkövetés')
        left_layout.addWidget(self.editor_tabs)
        top.addWidget(left)
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(16, 16, 16, 16)
        right_layout.setSpacing(8)
        sim_heading = QHBoxLayout()
        sim_heading.addWidget(title('Robotszimulátor'), 1)
        self.dimensions = QLabel()
        self.dimensions.setObjectName('mutedText')
        sim_heading.addWidget(self.dimensions)
        right_layout.addLayout(sim_heading)
        stats = QHBoxLayout()
        self.gold_label = QLabel()
        self.sensor_label = QLabel()
        for caption, value in [('Kibányászott arany', self.gold_label), ('Szenzor · közvetlenül előtte', self.sensor_label)]:
            group = QVBoxLayout()
            group.setSpacing(4)
            label = QLabel(caption)
            label.setObjectName('mutedText')
            value.setObjectName('statValue')
            group.addWidget(label)
            group.addWidget(value)
            stats.addLayout(group, 1)
        right_layout.addLayout(stats)
        self.maze_view = MazeWidget(self.controller.robot)
        right_layout.addWidget(self.maze_view, 1)
        self.robot_details = QLabel()
        self.robot_details.setObjectName('mutedText')
        right_layout.addWidget(self.robot_details)
        legend = QLabel('Rombusz: arany · Téglalap: fal · Pont: felfedezett\nSzaggatott keret: ismeretlen mező')
        legend.setObjectName('mutedText')
        legend.setWordWrap(True)
        right_layout.addWidget(legend)
        self.fog = QCheckBox('Ismeretlen mezők tartalmának fedése')
        self.fog.toggled.connect(self.toggle_fog)
        right_layout.addWidget(self.fog)
        right_layout.addWidget(title('Kézi irányítás'))
        controls = QHBoxLayout()
        self.manual_buttons: dict[str, QPushButton] = {}
        for name, label in [('left', 'Balra'), ('forward', 'Előre'), ('right', 'Jobbra'), ('mine', 'Bányászás')]:
            button = QPushButton(label)
            button.setToolTip('A programfutást megszakítja. A kézi művelet nem kerül a naplóba.')
            button.clicked.connect(lambda checked=False, action=name: self.manual(action))
            controls.addWidget(button)
            self.manual_buttons[name] = button
        right_layout.addLayout(controls)
        simulation_scroll = QScrollArea()
        simulation_scroll.setWidgetResizable(True)
        simulation_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        simulation_scroll.setWidget(right)
        simulation_scroll.setMinimumWidth(350)
        top.addWidget(simulation_scroll)
        top.setSizes([770, 620])
        top.setStretchFactor(0, 5)
        top.setStretchFactor(1, 4)
        vertical.addWidget(top)
        bottom = QSplitter(Qt.Orientation.Horizontal)
        bottom.setChildrenCollapsible(False)
        bottom.setMinimumHeight(180)
        self.output_tabs = QTabWidget()
        self.console = text_console('A print utasítások eredménye itt jelenik meg.')
        self.log_view = text_console('A napló az első futtatáskor jön létre.')
        self.messages = text_console('A szerkesztési és futási üzenetek itt jelennek meg.')
        self.output_tabs.addTab(self.console, 'Konzol')
        self.output_tabs.addTab(self.log_view, 'Futási napló')
        self.output_tabs.addTab(self.messages, 'Üzenetek')
        bottom.addWidget(self.output_tabs)
        variables_panel = QWidget()
        variables_layout = QVBoxLayout(variables_panel)
        variables_layout.setContentsMargins(12, 10, 12, 8)
        variables_layout.addWidget(title('Változók'))
        self.variables = QTableWidget(0, 3)
        self.variables.setHorizontalHeaderLabels(['Név', 'Típus', 'Érték'])
        self.variables.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.variables.verticalHeader().hide()
        self.variables.verticalHeader().setDefaultSectionSize(26)
        self.variables.horizontalHeader().setFixedHeight(28)
        self.variables.setShowGrid(False)
        self.variables.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.variables.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.variables.setFont(QFont('Consolas', 10))
        variables_layout.addWidget(self.variables)
        bottom.addWidget(variables_panel)
        bottom.setSizes([930, 430])
        vertical.addWidget(bottom)
        vertical.setSizes([650, 230])
        outer.addWidget(vertical, 1)
        self.setCentralWidget(root)
        self.status = QLabel()
        self.statusBar().addWidget(self.status, 1)

    def document_changed(self) -> None:
        for source in (self.source, self.source_preview):
            source.setPlainText(self.document.source)
            source.highlight_line(None)
        self.scope.setText(f'  /  {self.input_path.name}' + ('  ·  nem mentett módosítás' if self.document.source != self.saved_source else ''))
        self.setWindowModified(self.document.source != self.saved_source)
        self.undo_action.setEnabled(bool(self.document.undo_stack) and not self.controller.active)
        self.redo_action.setEnabled(bool(self.document.redo_stack) and not self.controller.active)

    def show_message(self, text: str) -> None:
        self.banner.setText(text)
        self.banner.show()
        self.messages.appendPlainText(text)

    def refresh(self) -> None:
        controller = self.controller
        robot, engine = controller.robot, controller.engine
        self.maze_view.robot = robot
        self.maze_view.update()
        self.gold_label.setText(f'{robot.gold} / {robot.maze.gold_count} rög')
        self.sensor_label.setText(['Üres kamra', 'Fal', 'Aranyrög'][robot.sensor])
        self.dimensions.setText(f'{robot.maze.rows} × {robot.maze.cols} mező')
        direction = ['Észak', 'Nyugat', 'Dél', 'Kelet'][robot.direction]
        self.robot_details.setText(f'{robot.row + 1}. sor, {robot.col + 1}. oszlop  ·  {direction}  ·  {len(robot.discovered)} felfedezett mező')
        self.editor.setEnabled(not controller.active)
        self.clear_action.setEnabled(not controller.active)
        self.undo_action.setEnabled(bool(self.document.undo_stack) and not controller.active)
        self.redo_action.setEnabled(bool(self.document.redo_stack) and not controller.active)
        self.step_action.setEnabled(controller.active and controller.state != 'running')
        self.pause_action.setEnabled(controller.active)
        self.pause_action.setText('Szünet' if controller.state == 'running' else 'Folytatás')
        self.stop_action.setEnabled(controller.active)
        count = engine.count if engine else 0
        next_line = engine.next_line if engine else None
        suffix = f'  ·  Következő sor: {next_line}' if next_line is not None else ''
        self.status.setText(f'{STATE_NAMES[controller.state]}  ·  {count} / 1000 feldolgozott sor{suffix}')
        if engine:
            self._set_output(self.console, '\n'.join(engine.runtime.console))
            self._set_output(self.log_view, engine.logger.text)
        else:
            self.console.clear()
        values = engine.runtime.variables if engine else {}
        self.variables.setRowCount(len(values))
        for row, (name, value) in enumerate(values.items()):
            for col, text in enumerate([name, 'logikai' if type(value) is bool else 'egész', value_text(value)]):
                item = QTableWidgetItem(text)
                if col == 2:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    if self.previous_variables.get(name) != value or name not in self.previous_variables:
                        item.setForeground(QColor('#f2b33d'))
                self.variables.setItem(row, col, item)
        self.previous_variables = dict(values)
        line = (engine.next_line or engine.current_line) if engine and controller.state != 'manual' else None
        for source in (self.source, self.source_preview):
            source.highlight_line(line, bool(engine and engine.error))

    @staticmethod
    def _set_output(widget: QPlainTextEdit, content: str) -> None:
        if widget.toPlainText() != content.rstrip('\n'):
            widget.setPlainText(content.rstrip('\n'))
            widget.verticalScrollBar().setValue(widget.verticalScrollBar().maximum())

    def start(self, debug: bool) -> None:
        self.banner.hide()
        self.previous_variables.clear()
        try:
            self.controller.start(self.document.program, debug)
            if debug:
                self.editor_tabs.setCurrentIndex(1)
        except OSError as exc:
            self.show_message(f'A naplófájl nem hozható létre: {exc}')

    def reset(self) -> None:
        self.banner.hide()
        self.controller.reset()

    def manual(self, action: str) -> None:
        self.banner.hide()
        self.controller.manual(action)

    def toggle_fog(self, checked: bool) -> None:
        self.maze_view.hide_unknown = checked
        self.maze_view.update()

    def undo(self) -> None:
        if not self.controller.active:
            self.document.undo()
            self.editor.rebuild()
            self.document_changed()

    def redo(self) -> None:
        if not self.controller.active:
            self.document.redo()
            self.editor.rebuild()
            self.document_changed()

    def clear_program(self) -> None:
        if not self.controller.active:
            self.editor.apply(self.document.clear)

    def can_discard(self) -> bool:
        if self.document.source == self.saved_source:
            return True
        dialog = QMessageBox(self)
        dialog.setWindowTitle('Nem mentett program')
        dialog.setText('A program módosításai még nincsenek elmentve.')
        save = dialog.addButton('Mentés', QMessageBox.ButtonRole.AcceptRole)
        discard = dialog.addButton('Elvetés', QMessageBox.ButtonRole.DestructiveRole)
        dialog.addButton('Mégse', QMessageBox.ButtonRole.RejectRole)
        dialog.exec()
        if dialog.clickedButton() is save:
            return self.save_file()
        return dialog.clickedButton() is discard

    def open_file(self) -> None:
        if not self.can_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, 'Bemenet megnyitása', str(self.input_path.parent), 'Szövegfájlok (*.txt);;Minden fájl (*)')
        if path:
            try:
                candidate = Path(path)
                if candidate.resolve() == self.output_path.resolve():
                    raise ValueError('A bemenet és a naplófájl nem lehet azonos.')
                input_document = read_input(candidate)
                document = BlockDocument(input_document.source)
                self.controller.stop()
                self.input_path, self.input_document, self.document = candidate, input_document, document
                self.saved_source = document.source
                self.editor.document = document
                self.editor.rebuild()
                self.controller.maze = input_document.maze
                self.controller.reset()
                self.banner.hide()
                self.log_view.clear()
                self.messages.clear()
                self.document_changed()
            except (OSError, ValueError) as exc:
                self.show_message(str(exc))

    def save_file(self, save_as: bool = False) -> bool:
        path = self.input_path
        if save_as:
            filename, _ = QFileDialog.getSaveFileName(self, 'Bemenet mentése', str(path), 'Szövegfájlok (*.txt)')
            if not filename:
                return False
            path = Path(filename)
        try:
            if path.resolve() == self.output_path.resolve():
                raise ValueError('A bemenet és a naplófájl nem lehet azonos.')
            text = InputDocument(self.input_document.maze, self.document.source).to_text()
            path.write_text(text, encoding='utf-8', newline='\n')
            self.input_path, self.saved_source = path, self.document.source
            self.document_changed()
            self.statusBar().showMessage('A térkép és a program mentve.', 4000)
            return True
        except (OSError, ValueError) as exc:
            self.show_message(f'A mentés nem sikerült: {exc}')
            return False

    def open_log(self) -> None:
        self.output_tabs.setCurrentIndex(1)
        if self.output_path.exists():
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.output_path.resolve()))):
                self.show_message('A külső szerkesztő nem nyitható meg. A napló a Futási napló fülön olvasható.')
        else:
            self.show_message('A napló az első futtatás vagy nyomkövetés elindításakor jön létre.')

    def show_help(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle('MineScript — használati útmutató')
        dialog.resize(730, 640)
        layout = QVBoxLayout(dialog)
        browser = QTextBrowser()
        browser.setHtml('''<h2>Programozd be a bányászrobotot</h2>
        <p>Nyiss meg egy térképet és programot tartalmazó bemeneti fájlt a <b>Fájl</b> menüből.
        A <b>Mentés</b> az eredeti térképet és a szerkesztett programot együtt tárolja.</p>
        <h3>Blokkszerkesztő</h3><p>Az <b>Új blokk</b> menüben válassz utasítást.
        A beszúrás helye lehet a program vége, a kijelölt blokk elé/mögé, a törzs vagy az else ág vége.
        A blokk paramétereit dupla kattintással módosíthatod. A set értékblokkját a párbeszédablak menüjéből válaszd ki.
        A Törlés a teljes részfát törli; <b>Ctrl+Z</b> visszavonja, <b>Ctrl+Y</b> újraalkalmazza.</p>
        <p>A változó angol betűvel kezdődik, csak betűket és számjegyeket tartalmazhat.
        Kulcsszó egyik kis- vagy nagybetűs változata sem lehet változónév. Számliterál: 0–100.
        Legfeljebb három vezérlőblokk ágyazható egymásba. Nem szükséges előre értéket adni minden változónak.</p>
        <h3>Futtatás és nyomkövetés</h3><p><b>F5</b>: futtatás az eredeti térképről.
        <b>F6</b>: új nyomkövetés, <b>F10</b>: egy programsor végrehajtása. A kiemelés a következő sort mutatja;
        hibánál a hibás sort. <b>F8</b>: szünet vagy folytatás. <b>Shift+F5</b>: leállítás.
        A lépésköz állítható, az „Azonnal” a limit bemutatásához is használható.</p>
        <p>A while minden feltételvizsgálata és a végrehajtott else külön lépés.
        Minden új futás törli a változókat és felülírja a naplót; a napló minden lépés után frissül.
        A futás 1000 feldolgozott sor után megszakad, ha további sor következne.</p>
        <h3>Térkép és kézi irányítás</h3><p>A kör a robot és iránya, a rombusz arany, a négyzet fal.
        A sötétebb, szaggatott keretű mező ismeretlen. Felfedezés: odalépés vagy isThere hívás.
        A szenzor kijelzése önmagában nem fedez fel mezőt. A Bányászás az aktuális mezőn dolgozik.</p>
        <p>Bármely kézi vezérlő megszakítja a programot, a kézi lépések nem kerülnek a naplóba.
        Falnál a robot megáll. <b>Ctrl+R</b>: térkép és robot alaphelyzetbe állítása.</p>
        <h3>Csendes mód</h3><pre>robot.exe -q input_001.txt output_001.txt</pre>
        <p>Grafikus felület nélkül futtat, naplót ír, majd kilép.</p>''')
        layout.addWidget(browser)
        close = QPushButton('Bezárás')
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec()

    def closeEvent(self, event) -> None:
        if self.can_discard():
            self.controller.stop()
            event.accept()
        else:
            event.ignore()


def launch(input_path: str | None, output_path: str | None) -> int:
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName('MineScript')
    app.setOrganizationName('MineScript')
    app.setStyle('Fusion')
    app.setFont(QFont('Segoe UI', 10))
    window = MainWindow(Path(input_path) if input_path else None, Path(output_path) if output_path else None)
    window.show()
    return app.exec()
