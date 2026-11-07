from pathlib import Path
import sys

from PySide6.QtCore import Qt, QSettings, QTimer
from PySide6.QtGui import QAction, QFont, QIcon
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QDialog, QFileDialog,
    QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMenu, QMessageBox, QPlainTextEdit,
    QProgressBar, QPushButton, QSizePolicy, QTableWidget, QTableWidgetItem,
    QTabWidget, QTextBrowser, QToolButton, QVBoxLayout, QWidget,
)

from core.editor import BlockDocument
from core.errors import SyntaxIssue
from core.maze import InputDocument, read_input
from core.runtime import value_text
from gui.appearance import AppearanceDialog, dialog_heading
from gui.block_editor import BlockEditor
from gui.controls import action_button, ExecutionBar
from gui.game_workspace import GameWorkspace
from gui.maze_widget import MazeWidget
from gui.source_view import SourceView
from gui.syntax_help import SyntaxHelpDialog
from gui.theme import Theme, load_fonts
from gui.pickaxe import PickaxeProfile
from gui.pickaxe_editor import PickaxeEditor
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
    def __init__(self, input_path: Path | None = None, output_path: Path | None = None, *, settings_store=None) -> None:
        super().__init__()
        load_fonts()
        self.settings = settings_store or QSettings('MineScript', 'Native')
        self.theme = Theme(self.settings.value('appearance/accent', '#ffffff'))
        self.ui_scale = 1.
        self.reduced_motion = self.settings.value('appearance/reducedMotion', False, type=bool)
        self.appearance = None
        self.pickaxe_editor = None
        self.input_path = input_path or ROOT / 'examples/input_demo.txt'
        self.output_path = output_path or Path.cwd() / 'output.txt'
        self.input_document = read_input(self.input_path)
        self.document = BlockDocument()
        self.saved_source = self.input_document.source
        self.syntax_error: SyntaxIssue | None = None
        self.execution_source: str | None = None
        self._notified_completion = None
        self.syntax_help: SyntaxHelpDialog | None = None
        self.controller = ExecutionController(self.input_document.maze, self.output_path, self)
        self.resize(1440, 900)
        self.setMinimumSize(960, 540)
        self.setWindowIcon(QIcon(str(ROOT / 'gui/assets/robot.png')))
        self._create_actions()
        self._create_layout()
        self.apply_theme()
        self.controller.changed.connect(self.refresh)
        self.controller.message.connect(self.controller_message)
        self.editor.changed.connect(self.document_changed)
        self.editor.message.connect(self.show_message)
        self.source.textChanged.connect(self.source_changed)
        self.source.undoAvailable.connect(self.update_edit_actions)
        self.source.redoAvailable.connect(self.update_edit_actions)
        self.source.setPlainText(self.input_document.source)
        self.source_changed()
        self.toggle_game(True)
        self.scale_timer = QTimer(self)
        self.scale_timer.setSingleShot(True)
        self.scale_timer.timeout.connect(self.update_ui_scale)
        self.update_ui_scale(force=True)

    def action(self, label: str, callback, shortcut: str = '') -> QAction:
        action = QAction(label, self)
        action.triggered.connect(callback)
        if shortcut:
            action.setShortcut(shortcut)
        self.addAction(action)
        return action

    def _create_actions(self) -> None:
        self.open_action = self.action('Megnyitás', self.open_file, 'Ctrl+O')
        self.save_action = self.action('Mentés', self.save_file, 'Ctrl+S')
        self.save_as_action = self.action('Mentés másként…', lambda: self.save_file(True), 'Ctrl+Shift+S')
        self.log_action = self.action('Napló', self.open_log, 'Ctrl+L')
        self.run_action = self.action('Futtatás', lambda: self.start(False), 'F5')
        self.debug_action = self.action('Nyomkövetés', lambda: self.start(True), 'F6')
        self.step_action = self.action('Lépés', self.step, 'F10')
        self.pause_action = self.action('Szünet', self.controller.pause, 'F8')
        self.stop_action = self.action('Leállítás', self.controller.stop, 'Shift+F5')
        self.reset_action = self.action('Alaphelyzet', self.reset, 'Ctrl+R')
        self.undo_action = self.action('Visszavonás', self.undo, 'Ctrl+Z')
        self.redo_action = self.action('Újraalkalmazás', self.redo, 'Ctrl+Y')
        self.clear_action = self.action('Program törlése', self.clear_program)
        self.game_action = self.action('Játéknézet', self.toggle_game, 'F9')
        self.game_action.setCheckable(True)
        self.help_action = self.action('Használati útmutató', self.show_help, 'F1')
        self.syntax_help_action = self.action('Súgó', self.show_syntax_help, 'F2')
        self.appearance_action = self.action('Megjelenés', self.show_appearance)
        self.pickaxe_action = self.action('Csákány beállítása…', self.show_pickaxe_editor)
        self.panels_action = self.action('Panelek', lambda: self.game.show_panel_menu(), 'F4')
        self.hide_ui_action = self.action('Felület elrejtése / visszahozása', lambda: self.game.toggle_hud(), 'F11')
        self.exit_action = self.action('Kilépés', self.close, 'Alt+F4')
        self.speed = QComboBox()
        self.speed.setAccessibleName('Futtatási sebesség')
        for label, interval in [('Azonnal', 0), ('50 ms', 50), ('200 ms', 200), ('500 ms', 500), ('1 s', 1000)]:
            self.speed.addItem(label, interval)
        self.speed.setCurrentIndex(2)
        self.speed.currentIndexChanged.connect(lambda: self.controller.timer.setInterval(self.speed.currentData()))

    def _create_layout(self) -> None:
        self.game = GameWorkspace(self.controller.robot, settings=self.settings)
        self.setCentralWidget(self.game)
        header = QHBoxLayout(self.game.header)
        header.setContentsMargins(12, 4, 12, 4)
        header.setSpacing(8)
        brand = self.brand = QWidget()
        identity = QVBoxLayout(brand)
        identity.setContentsMargins(0, 0, 0, 0)
        identity.setSpacing(6)
        title = self.brand_title = QLabel('MINE <span style="font-weight:300;">//</span> <span style="font-weight:800;">SCRIPT</span>')
        title.setObjectName('brand')
        identity.addWidget(title)
        self.filename = QLabel()
        self.filename.setTextFormat(Qt.TextFormat.PlainText)
        self.filename.setObjectName('mutedText')
        self.filename.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        identity.addWidget(self.filename)
        for handle in (brand, title, self.filename, self.game.header):
            self.game.header.add_drag_handle(handle)
        header.addWidget(brand, 1)
        header.addStretch(1)
        self.header_buttons = []
        for action in (self.open_action, self.save_action, self.game_action, self.syntax_help_action, self.appearance_action):
            button = action_button(action)
            self.header_buttons.append(button)
            header.addWidget(button, 0, Qt.AlignmentFlag.AlignTop)
        more = QToolButton()
        more.setText('...')
        more.setAccessibleName('További műveletek')
        more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(more)
        menu.addActions([self.save_as_action, self.clear_action, self.log_action, self.help_action, self.pickaxe_action])
        menu.addSeparator()
        menu.addAction(self.exit_action)
        more.setMenu(menu)
        header.addWidget(more, 0, Qt.AlignmentFlag.AlignTop)

        history = QToolButton()
        history.setText('…')
        history.setToolTip('Visszavonás és újraalkalmazás')
        history.setAccessibleName('Szerkesztési műveletek')
        history.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        history_menu = QMenu(history)
        history_menu.addActions([self.undo_action, self.redo_action])
        history.setMenu(history_menu)
        self.editor_tabs = QTabWidget()
        self.editor_tabs.setCornerWidget(history)
        self.source = SourceView(editable=True)
        self.block_page = QWidget()
        block_layout = QVBoxLayout(self.block_page)
        block_layout.setContentsMargins(0, 4, 0, 0)
        self.editor = BlockEditor(self.document)
        block_layout.addWidget(self.editor)
        self.editor_tabs.addTab(self.block_page, 'Blokkok')
        self.editor_tabs.addTab(self.source, 'Kód')
        self.game.editor_layout.addWidget(self.editor_tabs, 1)
        self.banner = QLabel()
        self.banner.setObjectName('errorBanner')
        self.banner.setWordWrap(True)
        self.banner.setTextFormat(Qt.TextFormat.PlainText)
        self.banner.hide()
        self.game.editor_layout.addWidget(self.banner)
        self.execution_bar = ExecutionBar([self.run_action, self.debug_action, self.step_action,
                                           self.pause_action, self.stop_action, self.reset_action], self.speed)
        self.game.editor_layout.addWidget(self.execution_bar)

        self.dimensions = QLabel()
        self.dimensions.setObjectName('mutedText')
        self.maze_view = MazeWidget(self.controller.robot)
        self.maze_view.setMinimumSize(150, 60)
        self.game.map_layout.addWidget(self.maze_view, 1)
        stats = QHBoxLayout()
        self.gold_label, self.sensor_label = QLabel(), QLabel()
        for caption, value in [('ARANY', self.gold_label), ('ELŐTTE', self.sensor_label)]:
            group = QVBoxLayout()
            group.setSpacing(3)
            label = QLabel(caption)
            label.setObjectName('statLabel')
            value.setObjectName('statValue')
            group.addWidget(label)
            group.addWidget(value)
            stats.addLayout(group, 1)
        self.game.map_layout.addLayout(stats)
        self.game.map_layout.addWidget(self.dimensions)

        self.manual_panel = QWidget()
        controls = QHBoxLayout(self.manual_panel)
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(4)
        self.manual_buttons = {}
        for name, label in [('left', 'Balra'), ('forward', 'Előre'), ('right', 'Jobbra'), ('mine', 'Bányászás')]:
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, action=name: self.manual(action))
            controls.addWidget(button, 1)
            self.manual_buttons[name] = button
        self.game.inspector_layout.insertWidget(1, self.manual_panel)
        self.console = text_console('Nincs kimenet')
        self.log_view = text_console('Nincs napló')
        self.log_page = QWidget()
        log_layout = QVBoxLayout(self.log_page)
        log_layout.setContentsMargins(0, 6, 0, 0)
        log_layout.addWidget(self.log_view)
        copy_log = QPushButton('Napló másolása')
        copy_log.clicked.connect(lambda: QApplication.clipboard().setText(self.log_view.toPlainText()))
        log_layout.addWidget(copy_log, 0, Qt.AlignmentFlag.AlignRight)
        self.variables_panel = QWidget()
        variables_layout = QVBoxLayout(self.variables_panel)
        variables_layout.setContentsMargins(0, 8, 0, 0)
        self.variables = QTableWidget(0, 3)
        self.variables.setHorizontalHeaderLabels(['Név', 'Típus', 'Érték'])
        self.variables.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.variables.horizontalHeaderItem(2).setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.variables.verticalHeader().hide()
        self.variables.verticalHeader().setDefaultSectionSize(26)
        self.variables.horizontalHeader().setFixedHeight(28)
        self.variables.setShowGrid(False)
        self.variables.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.variables.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        variables_layout.addWidget(self.variables)
        self.variables_empty = QLabel('Nincs változó')
        self.variables_empty.setObjectName('mutedText')
        self.variables_empty.setAlignment(Qt.AlignmentFlag.AlignTop)
        variables_layout.addWidget(self.variables_empty)
        self.output_tabs = self.game.inspector
        self.output_tabs.addTab(self.variables_panel, 'Változók')
        self.output_tabs.addTab(self.console, 'Konzol')
        self.output_tabs.addTab(self.log_page, 'Napló')
        self.output_tabs.setCurrentWidget(self.console)
        self.status = QLabel()
        self.status.setObjectName('executionStatus')
        self.status.setWordWrap(True)
        self.game.inspector_layout.addWidget(self.status)
        self.progress_label = QLabel()
        self.progress_label.setObjectName('progressLabel')
        self.game.inspector_layout.addWidget(self.progress_label)
        self.progress = QProgressBar()
        self.progress.setRange(0, 1000)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(2)
        self.game.inspector_layout.addWidget(self.progress)
        self.editor_tabs.currentChanged.connect(
            lambda: self.game.set_block_mode(self.editor_tabs.currentWidget() is self.block_page))
        self.game.camera.manual_requested.connect(self.manual)
        self.game.camera.editor_requested.connect(self.focus_code)
        self.game.camera.reduced_motion = self.reduced_motion
        self.game.camera.set_fov(self.settings.value('camera/fov', self.game.camera.fov_degrees))
        self.game.camera.set_pickaxe(PickaxeProfile.load(self.settings))

    def apply_theme(self) -> None:
        self.setStyleSheet(self.theme.stylesheet(self.ui_scale))
        self.maze_view.theme = self.theme
        self.maze_view.update()
        self.game.camera.theme = self.theme
        self.game.camera.update()
        self.source.set_theme(self.theme)
        self.editor.set_theme(self.theme)
        self.game.notifications.configure(self.theme, self.ui_scale, self.reduced_motion)
        if self.syntax_help is not None:
            self.syntax_help.apply_theme(self.theme)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'scale_timer'):
            self.scale_timer.start(0)

    def update_ui_scale(self, *, force=False):
        # Qt eleve logikai pixeleket ad: a Windows DPI-szorzóját nem alkalmazzuk újra.
        scale = round(max(1., min(2.5, self.game.width() / 1440, self.game.height() / 900)) * 20) / 20
        if scale == self.ui_scale and not force:
            return
        self.ui_scale = scale
        self.apply_theme()
        self.brand.setMaximumWidth(round(400 * scale))
        self.brand_title.setText('MINE <span style="font-size:%dpx; font-weight:300;">//</span> '
                                 '<span style="font-weight:800;">SCRIPT</span>' % round(24 * scale))
        self.game.header.layout().setContentsMargins(*(round(v * scale) for v in (12, 4, 12, 4)))
        self.game.header.layout().setSpacing(round(8 * scale))
        self.brand.layout().setSpacing(round(6 * scale))
        self.maze_view.setMinimumSize(round(150 * scale), round(60 * scale))
        self.maze_view.ui_scale = scale
        self.variables.verticalHeader().setDefaultSectionSize(round(26 * scale))
        self.variables.horizontalHeader().setFixedHeight(round(28 * scale))
        self.progress.setFixedHeight(max(2, round(2 * scale)))
        self.editor.set_ui_scale(scale)
        self.source.ui_scale = scale
        self.source.update_margins()
        self.source.setTabStopDistance(self.source.fontMetrics().horizontalAdvance(' ') * 2)
        self.execution_bar.set_ui_scale(scale)
        self.game.set_ui_scale(scale)
        if self.appearance is not None:
            self.appearance.set_ui_scale(scale)

    def fit_to_screen(self):
        area = self.screen().availableGeometry()
        self.resize(max(self.minimumWidth(), round(area.width() * .92)),
                    max(self.minimumHeight(), round(area.height() * .90)))
        self.move(area.center() - self.rect().center())
        self.update_ui_scale(force=True)

    def set_accent(self, raw: str) -> None:
        self.theme = Theme(raw)
        self.settings.setValue('appearance/accent', self.theme.raw)
        self.settings.sync()
        self.apply_theme()

    def set_reduced_motion(self, enabled: bool) -> None:
        self.reduced_motion = enabled
        self.settings.setValue('appearance/reducedMotion', enabled)
        self.settings.sync()
        self.game.camera.reduced_motion = enabled
        self.game.notifications.configure(self.theme, self.ui_scale, enabled)
        if enabled:
            self.game.camera.snap_camera()

    def show_appearance(self) -> None:
        if self.appearance is None:
            self.appearance = AppearanceDialog(self.theme, self.reduced_motion, self, fov=self.game.camera.fov_degrees)
            self.appearance.accent_changed.connect(self.set_accent)
            self.appearance.motion_changed.connect(self.set_reduced_motion)
            self.appearance.fov_changed.connect(self.set_fov)
            self.appearance.pickaxe_requested.connect(self.show_pickaxe_editor)
        self.appearance.sync(self.theme.raw)
        self.appearance.sync_fov(self.game.camera.fov_degrees)
        self.appearance.set_ui_scale(self.ui_scale)
        self.appearance.show()
        self.appearance.raise_()
        self.appearance.activateWindow()

    def show_pickaxe_editor(self):
        if self.pickaxe_editor is None:
            self.pickaxe_editor = PickaxeEditor(self.game.camera, self.settings, self.theme, self)
            self.controller.changed.connect(self.pickaxe_editor.preview.refresh_background)
            self.pickaxe_editor.finished.connect(self.pickaxe_editor_closed)
        self.pickaxe_editor.show()
        self.pickaxe_editor.raise_()
        self.pickaxe_editor.activateWindow()

    def pickaxe_editor_closed(self, result):
        editor = self.pickaxe_editor
        self.pickaxe_editor = None
        if result == QDialog.DialogCode.Accepted:
            self.show_message('A csákány beállításai elmentve.', 'success')
        editor.deleteLater()

    def set_fov(self, degrees: int) -> None:
        self.game.camera.set_fov(degrees)
        self.settings.setValue('camera/fov', self.game.camera.fov_degrees)
        self.settings.sync()

    def focus_code(self) -> None:
        self.game.reveal_panel('editor')
        self.editor_tabs.setCurrentWidget(self.source)
        self.source.setFocus()

    def focus_editor(self) -> None:
        if self.game.editor_panel.isHidden():
            self.game.panel_button.setFocus()
            return
        if self.editor_tabs.currentWidget() is self.source:
            self.source.setFocus()
        else:
            self.editor.tree.setFocus()

    def toggle_game(self, enabled: bool) -> None:
        self.game_action.setChecked(enabled)
        self.game_action.setText('Szerkesztőnézet' if enabled else 'Játéknézet')
        self.maze_view.compact = enabled
        self.maze_view.update()
        self.game.set_immersive(enabled)
        if enabled:
            self.game.camera.setFocus()
        else:
            self.focus_editor()


    def update_edit_actions(self, *_args) -> None:
        editable = not self.controller.active
        self.undo_action.setEnabled(editable and self.source.document().isUndoAvailable())
        self.redo_action.setEnabled(editable and self.source.document().isRedoAvailable())

    def document_changed(self) -> None:
        self.source.replace_source(self.document.source)

    def source_changed(self) -> None:
        text = self.source.toPlainText()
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

    def show_message(self, text: str, kind='error', *, title=None) -> None:
        self.game.notifications.post(text, kind, title=title)

    def controller_message(self, text: str) -> None:
        kind = 'warning' if self.controller.state in ('manual', 'limit') else 'error'
        self.show_message(text, kind)

    def refresh(self, *, follow: bool = True) -> None:
        controller = self.controller
        robot, engine = controller.robot, controller.engine
        self.maze_view.robot = robot
        self.maze_view.update()
        self.game.camera.set_robot(robot)
        self.gold_label.setText(f'{robot.gold} / {robot.maze.gold_count}')
        self.sensor_label.setText(['Üres kamra', 'Fal', 'Arany'][robot.sensor])
        self.dimensions.setText(f'{robot.row + 1}. sor // {robot.col + 1}. oszlop // ' + ['ÉSZAK', 'NYUGAT', 'DÉL', 'KELET'][robot.direction])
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
        state = STATE_NAMES[controller.state]
        if self.syntax_error is not None:
            state = 'Hibás forráskód'
        elif engine and self.execution_source != self.source.toPlainText():
            state = 'Program módosítva; indíts új futást'
        self.status.setText(state)
        self.progress_label.setText(f'{count} / 1000' + (f'    //    SOR {next_line}' if next_line else ''))
        self.progress.setValue(count)
        self.filename.setText(self.input_path.name + (' *' if self.source.toPlainText() != self.saved_source else ''))
        self.filename.setToolTip(str(self.input_path))
        if engine:
            self._set_output(self.console, '\n'.join(engine.runtime.console))
            self._set_output(self.log_view, engine.logger.text)
        else:
            self.console.clear()
        values = engine.runtime.variables if engine else {}
        self.variables.setVisible(bool(values))
        self.variables_empty.setVisible(not values)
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
        self.source.highlight_line(line, error, follow=follow)
        self.editor.highlight_line(line, follow=follow)
        if engine and controller.state == 'completed' and self._notified_completion is not engine:
            self._notified_completion = engine
            self.show_message(f'Feldolgozott sorok: {engine.count} · Arany: {robot.gold} / {robot.maze.gold_count}',
                              'success', title='FUTÁS BEFEJEZVE')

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
        self.game.notifications.clear()
        try:
            self.execution_source = self.source.toPlainText()
            self.controller.start(self.document.program, debug)
            self.game.inspector.setCurrentWidget(self.variables_panel if debug else self.console)
            return True
        except OSError as exc:
            self.show_message(f'A naplófájl nem hozható létre: {exc}')
            return False

    def step(self) -> None:
        if not self.controller.active and not self.start(True):
            return
        self.controller.advance()

    def reset(self) -> None:
        self.game.notifications.clear()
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
                self.game.notifications.clear()
                self.show_message(candidate.name, 'info', title='PROGRAM MEGNYITVA')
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
            self.refresh(follow=False)
            self.status.setText('A program mentve.')
            self.show_message(path.name, 'success', title='PROGRAM MENTVE')
            return True
        except (OSError, ValueError) as exc:
            self.show_message(f'A mentés nem sikerült: {exc}')
            return False

    def open_log(self) -> None:
        self.game.reveal_panel('inspector')
        self.output_tabs.setCurrentWidget(self.log_page)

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
        layout.setContentsMargins(24, 24, 24, 24)
        dialog_heading(layout, 'MINE', 'ÚTMUTATÓ', dialog.accept)
        browser = QTextBrowser()
        browser.document().setDefaultStyleSheet(self.theme.help_css())
        browser.setHtml('''<h2>MineScript</h2>
        <h3>Panelek</h3><p>Induláskor a játéknézet nyílik meg. A panel címét húzva
        mozgathatod, a jobb alsó fogantyúval méretezheted, az × gombbal elrejtheted.
        A fejléc a MINE // SCRIPT feliratánál húzható. A jobb felső <b>Panelek</b>
        menü (<b>F4</b>) visszahozza az elrejtett elemeket, vagy visszaállítja az elrendezést.
        <b>F11</b>: a felület elrejtése/visszahozása. A két nézet külön elrendezést őriz meg.
        <b>Esc</b> a kameráról visszahozza a kódot, <b>Ctrl+L</b> a naplót.</p>
        <h3>Játéknézet</h3><p><b>F9</b> vagy a nézetváltó gomb: robotkamera be/ki.
        A látómező alapból 95°, a Megjelenés ablakban 70–110° között állítható.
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
        Dupla kattintás vagy Enter: paraméterek módosítása. A <b>Delete</b> a teljes részfát törli.
        A jobb kattintás menüjében minden blokkművelet elérhető.
        A Kód fül azonnal követi a változásokat. Visszavonás: Ctrl+Z vagy a szerkesztő … menüje.</p>
        <p>Azonosító: angol betűvel kezdődik, betűket és számjegyeket tartalmazhat; nem lehet kulcsszó.
        Számliterál: 0–100. Legfeljebb három vezérlőblokk ágyazható egymásba.
        A még nem inicializált változók használata szerkesztéskor megengedett.</p>
        <h3>Futtatás</h3><p><b>F5</b>: új futás az eredeti térképről. <b>F10</b>: egy sor végrehajtása;
        szükség esetén új nyomkövetést indít. <b>F6</b>: új nyomkövetés az első sor végrehajtása előtt.
        <b>F8</b>: szünet / folytatás. <b>Shift+F5</b>: leállítás. <b>Ctrl+R</b>: alaphelyzet.
        A lépésköz állítható. Futás közben a kód nem módosítható.</p>
        <p>A kiemelés a következő sort mutatja, hiba esetén a hibás sort.
        A while minden feltételvizsgálata és a végrehajtott else külön lépés.
        A változók a Változók fülön követhetők. <b>Ctrl+L</b>: a napló megnyitása az alkalmazáson belül.
        Minden új futás törli a változókat és felülírja a naplót.
        Az 1000 soros korlát elérése után további utasítás nem hajtható végre.</p>
        <h3>Kézi vezérlés</h3><p>Balra, Előre, Jobbra és Bányászás a térkép alatt.
        A kézi vezérlés megszakítja a programot; a kézi lépések nem kerülnek a naplóba.
        Falnál a robot megáll. A halvány mezők ismeretlenek: lépéssel vagy isThere hívással
        fedezhetők fel. A szenzor kijelzése önmagában nem fedez fel mezőt.</p>
        <h3>Csendes mód</h3><pre>robot.exe -q input_001.txt output_001.txt</pre>
        <h3>Grafika</h3><p>Csákánymodell: Minecraft Diamond-Pickaxe — Blender3D,
        Sketchfab, CC BY 4.0. A mellékelt modellből készített kézbeli render.</p>''')
        layout.addWidget(browser)
        dialog.exec()

    def closeEvent(self, event) -> None:
        if self.can_discard():
            if self.pickaxe_editor is not None:
                self.pickaxe_editor.reject()
            self.controller.stop()
            self.game.notifications.clear()
            event.accept()
        else:
            event.ignore()


def launch(input_path: str | None, output_path: str | None, *, pickaxe_editor=False) -> int:
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName('MineScript')
    app.setOrganizationName('MineScript')
    app.setStyle('Fusion')
    load_fonts()
    app.setFont(QFont('Montserrat', 10))
    window = MainWindow(Path(input_path) if input_path else None, Path(output_path) if output_path else None)
    window.fit_to_screen()
    window.show()
    if pickaxe_editor:
        QTimer.singleShot(0, window.show_pickaxe_editor)
    return app.exec()
