from pathlib import Path
import sys

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QFont
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QDialog, QFileDialog,
    QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMessageBox, QPlainTextEdit,
    QPushButton, QSplitter, QStackedWidget, QTableWidget, QTableWidgetItem, QTabWidget,
    QTextBrowser, QToolBar, QVBoxLayout, QWidget,
)

from core.editor import BlockDocument
from core.errors import SyntaxIssue
from core.maze import InputDocument, read_input
from core.runtime import value_text
from gui.block_editor import BlockEditor
from gui.game_workspace import GameWorkspace
from gui.maze_widget import MazeWidget
from gui.source_view import SourceView
from gui.syntax_help import SyntaxHelpDialog
from services.execution_controller import ExecutionController

ROOT = Path(__file__).resolve().parents[1]
STATE_NAMES = {
    'ready': 'Futtatásra kész', 'running': 'Program fut', 'debug': 'Nyomkövetés',
    'paused': 'Szüneteltetve', 'stopped': 'Megszakítva', 'completed': 'Futás befejezve',
    'error': 'Futási hiba', 'limit': 'Utasításszám-limit', 'manual': 'Kézi vezérlés',
}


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
        self.document = BlockDocument()
        self.saved_source = self.input_document.source
        self.syntax_error: SyntaxIssue | None = None
        self.execution_source: str | None = None
        self.syntax_help: SyntaxHelpDialog | None = None
        self.controller = ExecutionController(self.input_document.maze, self.output_path, self)
        self.resize(1280, 800)
        self.setMinimumSize(1000, 680)
        self.setStyleSheet((Path(__file__).parent / 'styles.qss').read_text(encoding='utf-8'))
        self._create_actions()
        self._create_layout()
        self.controller.changed.connect(self.refresh)
        self.controller.message.connect(self.show_message)
        self.editor.changed.connect(self.document_changed)
        self.editor.message.connect(self.show_message)
        self.source.textChanged.connect(self.source_changed)
        self.source.undoAvailable.connect(self.update_edit_actions)
        self.source.redoAvailable.connect(self.update_edit_actions)
        self.source.setPlainText(self.input_document.source)
        self.source_changed()
        self.focus_editor()

    def action(self, label: str, callback, shortcut: str = '') -> QAction:
        action = QAction(label, self)
        action.triggered.connect(callback)
        if shortcut:
            action.setShortcut(shortcut)
        return action

    def _create_actions(self) -> None:
        self.open_action = self.action('Megnyitás…', self.open_file, 'Ctrl+O')
        self.save_action = self.action('Mentés', self.save_file, 'Ctrl+S')
        self.save_as_action = self.action('Mentés másként…', lambda: self.save_file(True), 'Ctrl+Shift+S')
        self.log_action = self.action('Naplófájl megnyitása', self.open_log, 'Ctrl+L')
        self.run_action = self.action('Futtatás', lambda: self.start(False), 'F5')
        self.debug_action = self.action('Nyomkövetés indítása', lambda: self.start(True), 'F6')
        self.step_action = self.action('Léptetés', self.step, 'F10')
        self.pause_action = self.action('Szünet', self.controller.pause, 'F8')
        self.stop_action = self.action('Leállítás', self.controller.stop, 'Shift+F5')
        self.reset_action = self.action('Alaphelyzet', self.reset, 'Ctrl+R')
        self.undo_action = self.action('Visszavonás', self.undo, 'Ctrl+Z')
        self.redo_action = self.action('Újraalkalmazás', self.redo, 'Ctrl+Y')
        self.clear_action = self.action('Program törlése', self.clear_program)
        self.game_action = self.action('Játéknézet', self.toggle_game, 'F9')
        self.game_action.setCheckable(True)
        self.game_action.setToolTip('Belső nézet be/ki (F9). A kód és a futás állapota megmarad.')
        self.help_action = self.action('Használati útmutató', self.show_help, 'F1')
        self.syntax_help_action = self.action('MineScript szintaxis', self.show_syntax_help, 'F2')
        file_menu = self.menuBar().addMenu('Fájl')
        file_menu.addActions([self.open_action, self.save_action, self.save_as_action, self.log_action])
        file_menu.addSeparator()
        file_menu.addAction(self.action('Kilépés', self.close, 'Alt+F4'))
        self.menuBar().addMenu('Szerkesztés').addActions([self.undo_action, self.redo_action, self.clear_action])
        self.menuBar().addMenu('Nézet').addAction(self.game_action)
        self.menuBar().addMenu('Futtatás').addActions([
            self.run_action, self.debug_action, self.step_action,
            self.pause_action, self.stop_action, self.reset_action,
        ])
        self.menuBar().addMenu('Súgó').addActions([self.help_action, self.syntax_help_action])
        toolbar = QToolBar('Vezérlők', self)
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.addToolBar(toolbar)
        toolbar.addActions([self.open_action, self.save_action])
        toolbar.addSeparator()
        toolbar.addActions([self.run_action, self.step_action, self.pause_action, self.stop_action, self.reset_action])
        toolbar.widgetForAction(self.run_action).setObjectName('runButton')
        toolbar.addSeparator()
        toolbar.addAction(self.game_action)
        toolbar.addSeparator()
        toolbar.addWidget(QLabel('Lépésköz '))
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
        outer.setContentsMargins(8, 6, 8, 4)
        outer.setSpacing(6)
        self.banner = QLabel()
        self.banner.setObjectName('errorBanner')
        self.banner.setWordWrap(True)
        self.banner.setTextFormat(Qt.TextFormat.PlainText)
        self.banner.hide()
        outer.addWidget(self.banner)
        vertical = QSplitter(Qt.Orientation.Vertical)
        self.normal_split = vertical
        vertical.setChildrenCollapsible(False)
        top = QSplitter(Qt.Orientation.Horizontal)
        self.top_split = top
        top.setChildrenCollapsible(False)

        self.editor_tabs = QTabWidget()
        self.editor_tabs.setMinimumWidth(460)
        self.source = SourceView(editable=True)
        block_page = self.block_page = QWidget()
        block_layout = QVBoxLayout(block_page)
        block_layout.setContentsMargins(6, 8, 6, 4)
        self.block_split = QSplitter(Qt.Orientation.Vertical)
        self.block_split.setChildrenCollapsible(False)
        self.editor = BlockEditor(self.document)
        self.block_split.addWidget(self.editor)
        self.source_preview = SourceView()
        self.source_preview.setMinimumHeight(90)
        self.block_split.addWidget(self.source_preview)
        self.block_split.setSizes([320, 150])
        block_layout.addWidget(self.block_split)
        self.editor_tabs.addTab(block_page, 'Blokkok')
        self.editor_tabs.addTab(self.source, 'Kód')
        self.editor_tabs.setTabToolTip(0, 'Program építése és módosítása blokkokból.')
        self.editor_tabs.setTabToolTip(1, 'Ugyanaz a program szövegesen. Szintaxissegéd: F2.')
        top.addWidget(self.editor_tabs)

        right = QWidget()
        right.setMinimumWidth(340)
        right_layout = QVBoxLayout(right)
        self.simulation_layout = right_layout
        right_layout.setContentsMargins(12, 8, 12, 8)
        right_layout.setSpacing(8)
        self.dimensions = QLabel()
        self.dimensions.setObjectName('sectionTitle')
        right_layout.addWidget(self.dimensions)
        stats = QHBoxLayout()
        self.gold_label = QLabel()
        self.sensor_label = QLabel()
        stats.addWidget(self.gold_label, 1)
        stats.addWidget(self.sensor_label, 1)
        right_layout.addLayout(stats)
        self.maze_view = MazeWidget(self.controller.robot)
        right_layout.addWidget(self.maze_view, 1)
        legend = QLabel('Rombusz: arany · Négyzet: fal · Halvány: ismeretlen')
        legend.setObjectName('mutedText')
        legend.setWordWrap(True)
        right_layout.addWidget(legend)
        self.manual_panel = QWidget()
        controls = QHBoxLayout(self.manual_panel)
        controls.setContentsMargins(0, 0, 0, 0)
        self.manual_buttons: dict[str, QPushButton] = {}
        for name, label in [('left', 'Balra'), ('forward', 'Előre'), ('right', 'Jobbra'), ('mine', 'Bányászás')]:
            button = QPushButton(label)
            button.setToolTip('Kézi vezérlés: megszakítja a programot, és nem ír a naplóba.')
            button.clicked.connect(lambda checked=False, action=name: self.manual(action))
            controls.addWidget(button)
            self.manual_buttons[name] = button
        right_layout.addWidget(self.manual_panel)
        top.addWidget(right)
        top.setSizes([650, 580])
        top.setStretchFactor(0, 1)
        top.setStretchFactor(1, 1)
        vertical.addWidget(top)

        bottom = QSplitter(Qt.Orientation.Horizontal)
        self.bottom_split = bottom
        bottom.setChildrenCollapsible(False)
        bottom.setMinimumHeight(150)
        self.output_tabs = QTabWidget()
        self.console = text_console('A print utasítások eredménye.')
        self.log_view = text_console('A futás naplója.')
        self.output_tabs.addTab(self.console, 'Konzol')
        log_page = QWidget()
        self.log_page = log_page
        log_layout = QVBoxLayout(log_page)
        log_layout.setContentsMargins(6, 4, 6, 4)
        log_button = QPushButton('Naplófájl megnyitása')
        log_button.clicked.connect(self.open_log)
        log_layout.addWidget(log_button, 0, Qt.AlignmentFlag.AlignLeft)
        log_layout.addWidget(self.log_view)
        self.output_tabs.addTab(log_page, 'Napló')
        bottom.addWidget(self.output_tabs)
        variables_panel = QWidget()
        self.variables_panel = variables_panel
        variables_panel.setMinimumWidth(260)
        variables_layout = QVBoxLayout(variables_panel)
        variables_layout.setContentsMargins(12, 8, 8, 4)
        self.variables_title = QLabel('Változók')
        variables_layout.addWidget(self.variables_title)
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
        bottom.setSizes([860, 370])
        vertical.addWidget(bottom)
        vertical.setSizes([510, 180])
        self.mode_stack = QStackedWidget()
        self.mode_stack.addWidget(vertical)
        self.game = GameWorkspace(self.controller.robot)
        self.editor_tabs.currentChanged.connect(
            lambda: self.game.set_block_mode(self.editor_tabs.currentWidget() is self.block_page)
        )
        self.game.set_block_mode(self.editor_tabs.currentWidget() is self.block_page)
        self.game.camera.manual_requested.connect(self.manual)
        self.game.camera.editor_requested.connect(self.focus_code)
        self.mode_stack.addWidget(self.game)
        outer.addWidget(self.mode_stack, 1)
        self.setCentralWidget(root)
        self.status = QLabel()
        self.statusBar().addWidget(self.status, 1)

    def focus_code(self) -> None:
        self.editor_tabs.setCurrentWidget(self.source)
        self.source.setFocus()

    def focus_editor(self) -> None:
        if self.editor_tabs.currentWidget() is self.source:
            self.source.setFocus()
        else:
            self.editor.tree.setFocus()

    def toggle_game(self, enabled: bool) -> None:
        # Ugyanazok a widgetek koltoznek at: nincs masodik puffer vagy masodik motor.
        if enabled == (self.mode_stack.currentWidget() is self.game):
            return
        self.game_action.setChecked(enabled)
        if enabled:
            self.normal_sizes = (self.normal_split.sizes(), self.top_split.sizes(), self.bottom_split.sizes())
            self.game.editor_layout.addWidget(self.editor_tabs, 1)
            self.maze_view.setMinimumSize(150, 135)
            self.maze_view.compact = True
            self.game.map_layout.addWidget(self.maze_view, 1)
            self.game.inspector_layout.insertWidget(1, self.manual_panel)
            self.output_tabs.removeTab(1)
            self.output_tabs.removeTab(0)
            self.game.inspector.addTab(self.variables_panel, 'Változók')
            self.variables_title.hide()
            self.game.inspector.addTab(self.console, 'Konzol')
            self.game.inspector.addTab(self.log_page, 'Napló')
            self.game.inspector.setCurrentIndex(0 if self.controller.active else 1)
            self.game.camera.set_robot(self.controller.robot)
            self.mode_stack.setCurrentWidget(self.game)
            self.game.camera.setFocus()
        else:
            self.top_split.insertWidget(0, self.editor_tabs)
            self.maze_view.setMinimumSize(260, 220)
            self.maze_view.compact = False
            self.simulation_layout.insertWidget(2, self.maze_view, 1)
            self.simulation_layout.addWidget(self.manual_panel)
            while self.game.inspector.count():
                self.game.inspector.removeTab(0)
            self.output_tabs.addTab(self.console, 'Konzol')
            self.output_tabs.addTab(self.log_page, 'Napló')
            self.bottom_split.addWidget(self.variables_panel)
            self.variables_title.show()
            self.variables_panel.show()
            self.mode_stack.setCurrentWidget(self.normal_split)
            for splitter, sizes in zip((self.normal_split, self.top_split, self.bottom_split), self.normal_sizes):
                splitter.setSizes(sizes)
            self.focus_editor()
        self.editor_tabs.show()
        self.maze_view.show()
        self.manual_panel.show()

    def update_edit_actions(self, *_args) -> None:
        editable = not self.controller.active
        self.undo_action.setEnabled(editable and self.source.document().isUndoAvailable())
        self.redo_action.setEnabled(editable and self.source.document().isRedoAvailable())

    def document_changed(self) -> None:
        self.source.replace_source(self.document.source)

    def source_changed(self) -> None:
        text = self.source.toPlainText()
        self.source_preview.setPlainText(text)
        self.banner.hide()
        try:
            document = BlockDocument(text)
        except SyntaxIssue as exc:
            self.syntax_error = exc
            self.banner.setText(str(exc))
            self.banner.show()
            self.editor_tabs.setCurrentWidget(self.source)
        else:
            self.syntax_error = None
            self.document = document
            self.editor.document = document
            self.editor.rebuild()
        self.editor_tabs.setTabEnabled(self.editor_tabs.indexOf(self.block_page), self.syntax_error is None)
        self.setWindowTitle(f'{self.input_path.name}[*] — MineScript')
        self.setWindowModified(text != self.saved_source)
        self.refresh(follow=False)

    def show_message(self, text: str) -> None:
        self.banner.setText(text)
        self.banner.show()

    def refresh(self, *, follow: bool = True) -> None:
        controller = self.controller
        robot, engine = controller.robot, controller.engine
        self.maze_view.robot = robot
        self.maze_view.update()
        self.game.camera.set_robot(robot)
        self.gold_label.setText(f'Arany: {robot.gold} / {robot.maze.gold_count}')
        self.sensor_label.setText('Előtte: ' + ['üres kamra', 'fal', 'arany'][robot.sensor])
        self.dimensions.setText(f'Térkép · {robot.maze.rows} × {robot.maze.cols}')
        self.source.setReadOnly(controller.active)
        self.editor.setEnabled(not controller.active and self.syntax_error is None)
        self.clear_action.setEnabled(not controller.active)
        self.update_edit_actions()
        valid = self.syntax_error is None
        self.run_action.setEnabled(valid)
        self.debug_action.setEnabled(valid)
        self.step_action.setEnabled(valid and controller.state != 'running')
        self.pause_action.setEnabled(controller.active)
        self.pause_action.setText('Folytatás' if controller.active and controller.state != 'running' else 'Szünet')
        self.stop_action.setEnabled(controller.active)
        count = engine.count if engine else 0
        next_line = engine.next_line if engine else None
        suffix = f' · Következő sor: {next_line}' if next_line is not None else ''
        state = STATE_NAMES[controller.state]
        if self.syntax_error is not None:
            state = 'Hibás forráskód'
        elif engine and self.execution_source != self.source.toPlainText():
            state = 'Program módosítva; indíts új futást'
        self.status.setText(f'{state} · {count} / 1000 sor{suffix}')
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
                self.variables.setItem(row, col, item)
        line = None
        error = False
        if self.syntax_error is not None:
            line, error, follow = self.syntax_error.line, True, False
        elif engine and self.execution_source == self.source.toPlainText() and controller.state != 'manual':
            line = engine.next_line or engine.current_line
            error = bool(engine.error)
        for source in (self.source, self.source_preview):
            source.highlight_line(line, error, follow=follow)

    @staticmethod
    def _set_output(widget: QPlainTextEdit, content: str) -> None:
        if widget.toPlainText() != content.rstrip('\n'):
            widget.setPlainText(content.rstrip('\n'))
            widget.verticalScrollBar().setValue(widget.verticalScrollBar().maximum())

    def start(self, debug: bool) -> bool:
        if self.syntax_error is not None:
            self.editor_tabs.setCurrentWidget(self.source)
            self.show_message(str(self.syntax_error))
            self.source.highlight_line(self.syntax_error.line, True)
            return False
        self.banner.hide()
        try:
            self.execution_source = self.source.toPlainText()
            self.controller.start(self.document.program, debug)
            if self.game_action.isChecked():
                self.game.inspector.setCurrentIndex(0 if debug else 1)
            return True
        except OSError as exc:
            self.show_message(f'A naplófájl nem hozható létre: {exc}')
            return False

    def step(self) -> None:
        if not self.controller.active and not self.start(True):
            return
        self.controller.advance()

    def reset(self) -> None:
        if self.syntax_error is None:
            self.banner.hide()
        self.controller.reset()

    def manual(self, action: str) -> None:
        if self.syntax_error is None:
            self.banner.hide()
        self.controller.manual(action)

    def undo(self) -> None:
        if not self.controller.active:
            self.source.undo()

    def redo(self) -> None:
        if not self.controller.active:
            self.source.redo()

    def clear_program(self) -> None:
        if not self.controller.active:
            self.source.replace_source('')

    def can_discard(self) -> bool:
        if self.source.toPlainText() == self.saved_source:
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
                self.controller.stop()
                self.input_path, self.input_document = candidate, input_document
                self.saved_source = input_document.source
                self.execution_source = None
                self.controller.maze = input_document.maze
                self.controller.reset()
                self.log_view.clear()
                self.source.setPlainText(input_document.source)
                self.source_changed()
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
            source = self.source.toPlainText()
            text = InputDocument(self.input_document.maze, source).to_text()
            path.write_text(text, encoding='utf-8', newline='\n')
            self.input_path, self.saved_source = path, source
            self.setWindowTitle(f'{path.name}[*] — MineScript')
            self.setWindowModified(False)
            self.statusBar().showMessage('A térkép és a program mentve.', 4000)
            return True
        except (OSError, ValueError) as exc:
            self.show_message(f'A mentés nem sikerült: {exc}')
            return False

    def open_log(self) -> None:
        if self.game_action.isChecked():
            self.game.inspector.setCurrentIndex(2)
        else:
            self.output_tabs.setCurrentIndex(1)
        if self.output_path.exists():
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.output_path.resolve()))):
                self.show_message('A külső szerkesztő nem nyitható meg. A napló a Napló fülön olvasható.')
        else:
            self.show_message('A napló az első futtatáskor jön létre.')

    def show_syntax_help(self) -> None:
        if self.syntax_help is None:
            self.syntax_help = SyntaxHelpDialog(self)
        self.syntax_help.show()
        self.syntax_help.raise_()
        self.syntax_help.activateWindow()

    def show_help(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle('MineScript — használati útmutató')
        dialog.resize(680, 580)
        layout = QVBoxLayout(dialog)
        browser = QTextBrowser()
        browser.setHtml('''<h2>MineScript</h2>
        <h3>Játéknézet</h3><p><b>F9</b> vagy a Játéknézet gomb: robotkamera be/ki.
        A kód bal alul, a térkép jobb felül, a kézi gombok és a futási panelek jobb alul maradnak.
        Kattints a kameraképre: <b>W / fel</b> előre, <b>A / bal</b> balfordulat,
        <b>D / jobb</b> jobbfordulat, <b>E / szóköz</b> bányászás. <b>Esc</b> vissza a kódhoz.
        A szerkesztőben gépelés nem mozgatja a robotot. A kézi billentyűk ugyanúgy megszakítják
        a programot, mint a kézi gombok. A nézetváltás nem változtat a program állapotán.</p>
        <p><b>Megnyitás</b>: térképet és programot tartalmazó bemenet betöltése.
        A <b>Mentés</b> az eredeti térképet és az aktuális programot együtt tárolja.</p>
        <h3>Szerkesztési módok</h3><p>Induláskor a <b>Blokkok</b> fül nyílik meg.
        A <b>Kód</b> fülön ugyanazt a programot szövegesen is szerkesztheted.
        A két nézet azonnal követi egymást, és közös visszavonási előzményt használ.
        A nyomkövetés megtartja a választott fület.</p>
        <h3>Kód</h3><p><b>F2 / Súgó → MineScript szintaxis</b>: kereshető nyelvi referencia,
        másolható példákkal; írás közben is nyitva maradhat.
        Írd vagy illeszd be a programot a Kód fülön. A Tab két szóközt szúr be,
        a Shift+Tab csökkenti a behúzást. Az Enter megtartja a behúzást, if/while/else után növeli.
        <b>Ctrl+Z / Ctrl+Y</b>: visszavonás / újraalkalmazás mindkét szerkesztési módban.
        A szintaktikai hibát a program soronként jelzi. Félkész kód is menthető,
        de futtatni és blokkokkal szerkeszteni csak érvényes programot lehet.</p>
        <h3>Blokkok</h3><p>Az <b>Új blokk</b> menüvel adj hozzá utasítást.
        A beszúrás helye lehet a program vége, a kijelölt blokk elé/mögé, a törzs vagy az else ág vége.
        Dupla kattintás: paraméterek módosítása. A <b>Törlés</b> a teljes részfát törli.
        A szöveges előnézet azonnal követi a változásokat.</p>
        <p>Azonosító: angol betűvel kezdődik, betűket és számjegyeket tartalmazhat; nem lehet kulcsszó.
        Számliterál: 0–100. Legfeljebb három vezérlőblokk ágyazható egymásba.
        A még nem inicializált változók használata szerkesztéskor megengedett.</p>
        <h3>Futtatás</h3><p><b>F5</b>: új futás az eredeti térképről. <b>F10</b>: egy sor végrehajtása;
        szükség esetén új nyomkövetést indít. <b>F6</b>: új nyomkövetés az első sor végrehajtása előtt.
        <b>F8</b>: szünet / folytatás. <b>Shift+F5</b>: leállítás. <b>Ctrl+R</b>: alaphelyzet.
        A lépésköz állítható. Futás közben a kód nem módosítható.</p>
        <p>A kiemelés a következő sort mutatja, hiba esetén a hibás sort.
        A while minden feltételvizsgálata és a végrehajtott else külön lépés.
        A változók alul követhetők. <b>Ctrl+L</b>: a napló megnyitása külső szerkesztőben.
        Minden új futás törli a változókat és felülírja a naplót.
        Az 1000 soros korlát elérése után további utasítás nem hajtható végre.</p>
        <h3>Kézi vezérlés</h3><p>Balra, Előre, Jobbra és Bányászás a térkép alatt.
        A kézi vezérlés megszakítja a programot; a kézi lépések nem kerülnek a naplóba.
        Falnál a robot megáll. A halvány mezők ismeretlenek: lépéssel vagy isThere hívással
        fedezhetők fel. A szenzor kijelzése önmagában nem fedez fel mezőt.</p>
        <h3>Csendes mód</h3><pre>robot.exe -q input_001.txt output_001.txt</pre>''')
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
