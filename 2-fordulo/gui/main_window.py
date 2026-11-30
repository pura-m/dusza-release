from pathlib import Path
import sys
from uuid import uuid4

from PySide6.QtCore import Qt, QSettings, QStandardPaths, QTimer
from PySide6.QtGui import QAction, QFont, QIcon
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QDialog, QFileDialog,
    QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMenu, QMessageBox,
    QProgressBar, QPushButton, QSizePolicy, QTableWidget, QTableWidgetItem,
    QTabWidget, QToolButton, QVBoxLayout, QWidget,
)

from core.editor import BlockDocument
from core.errors import SyntaxIssue
from core.maze import InputDocument, read_input
from core.runtime import ListValue, value_text
from core.mining import TILE_NAMES
from gui.appearance import AppearanceDialog
from gui.block_editor import BlockEditor
from gui.controls import action_button, ExecutionBar
from gui.game_workspace import GameWorkspace
from gui.maze_widget import MazeWidget
from gui.mining_dialog import MiningDialog
from gui.output_view import OutputView
from gui.source_view import SourceView
from gui.syntax_help import SyntaxHelpDialog
from gui.theme import Theme, load_fonts
from services.execution_controller import ExecutionController
from services.file_store import save_text

ROOT = Path(__file__).resolve().parents[1]
STATE_NAMES = {
    'ready': 'Futtatásra kész', 'running': 'Program fut', 'debug': 'Nyomkövetés',
    'paused': 'Szüneteltetve', 'stopped': 'Megszakítva', 'completed': 'Futás befejezve',
    'error': 'Futási hiba', 'limit': 'Utasításszám-limit', 'manual': 'Kézi vezérlés',
}


def text_console(placeholder: str) -> OutputView:
    widget = OutputView()
    widget.setReadOnly(True)
    widget.setFont(QFont('Consolas', 11))
    widget.setPlaceholderText(placeholder)
    return widget


def recovery_directory() -> Path:
    location = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
    if not location:
        raise OSError('Nem található írható helyreállítási mappa.')
    return Path(location) / 'recovery'


class MainWindow(QMainWindow):
    def __init__(self, input_path: Path | None = None, output_path: Path | None = None, *, settings_store=None) -> None:
        super().__init__()
        load_fonts()
        self.settings = settings_store or QSettings('MineScript', 'Round2')
        self.exit_code = 0
        self._fatal_exit = False
        self.recovery_path: Path | None = None
        self.theme = Theme(self.settings.value('appearance/accent', '#ffffff'))
        self.ui_scale = 1.
        self.reduced_motion = self.settings.value('appearance/reducedMotion', False, type=bool)
        self.appearance = None
        self.input_path = input_path or ROOT / 'examples/input_large_mine.txt'
        self.output_path = output_path or Path.cwd() / 'output.txt'
        self.input_document = read_input(self.input_path)
        self.document = BlockDocument()
        self.saved_source = self.input_document.source
        self.saved_maze = self.input_document.maze
        self.syntax_error: SyntaxIssue | None = None
        self.execution_source: str | None = None
        self._notified_completion = None
        self._variable_values = {}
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
        self.controller.fatal_error.connect(self.shutdown_on_fatal_error)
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
        self.output_action = self.action('Naplófájl kiválasztása…', self.choose_output)
        self.mining_action = self.action('Bánya és energiaköltségek…', self.configure_mining)
        self.sample_action = self.action('II. fordulós mintapálya', lambda: self.load_input(ROOT / 'examples/input_round2.txt'))
        self.large_mine_action = self.action('Nagy bánya (15 × 15)', lambda: self.load_input(ROOT / 'examples/input_large_mine.txt'))
        self.recovery_action = self.action('Legutóbbi helyreállítás megnyitása', self.open_recovery)
        self.recovery_action.setEnabled(bool(self.settings.value('recovery/lastFile', '')))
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
        menu.addActions([self.save_as_action, self.clear_action, self.log_action, self.output_action,
                         self.mining_action, self.large_mine_action, self.sample_action, self.recovery_action, self.help_action])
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
        self.mining_status = ''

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
        self.mining_manual = QWidget()
        mining_layout = QVBoxLayout(self.mining_manual)
        mining_layout.setContentsMargins(0, 0, 0, 0)
        mining_layout.setSpacing(4)
        self.mining_buttons = {}
        movement_controls = QHBoxLayout()
        for name, label in [('left', 'Balra'), ('forward', 'Előre'), ('right', 'Jobbra'), ('mine', 'Arany')]:
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, action=name: self.manual(action))
            movement_controls.addWidget(button)
            self.mining_buttons[name] = button
        mining_layout.addLayout(movement_controls)
        mining_controls = QHBoxLayout()
        for name, label in [('drill', 'Fúrás'), ('support', 'Támasz'), ('charge', 'Töltés')]:
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, action=name: self.manual(action))
            mining_controls.addWidget(button)
            self.mining_buttons[name] = button
        mining_layout.addLayout(mining_controls)
        mining_layout.addStretch(1)
        self.console = text_console('Nincs kimenet')
        self.log_view = text_console('Nincs napló')
        self.log_page = QWidget()
        log_layout = QVBoxLayout(self.log_page)
        log_layout.setContentsMargins(0, 6, 0, 0)
        self.output_label = QLabel()
        self.output_label.setTextFormat(Qt.TextFormat.PlainText)
        self.output_label.setWordWrap(True)
        log_layout.addWidget(self.output_label)
        log_layout.addWidget(action_button(self.output_action))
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
        self.output_tabs.addTab(self.mining_manual, 'Bánya')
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
        self.game.camera.set_quality(self.settings.value('camera/quality', 'normal'))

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
            self.appearance = AppearanceDialog(self.theme, self.reduced_motion, self,
                                               fov=self.game.camera.fov_degrees, quality=self.game.camera.quality)
            self.appearance.accent_changed.connect(self.set_accent)
            self.appearance.motion_changed.connect(self.set_reduced_motion)
            self.appearance.fov_changed.connect(self.set_fov)
            self.appearance.quality_changed.connect(self.set_quality)
        self.appearance.sync(self.theme.raw)
        self.appearance.sync_fov(self.game.camera.fov_degrees)
        self.appearance.sync_quality(self.game.camera.quality)
        self.appearance.set_ui_scale(self.ui_scale)
        self.appearance.show()
        self.appearance.raise_()
        self.appearance.activateWindow()

    def set_fov(self, degrees: int) -> None:
        self.game.camera.set_fov(degrees)
        self.settings.setValue('camera/fov', self.game.camera.fov_degrees)
        self.settings.sync()

    def set_quality(self, quality: str) -> None:
        self.game.camera.set_quality(quality)
        self.settings.setValue('camera/quality', self.game.camera.quality)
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
        self.setWindowModified(self.is_dirty())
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
        row, col = robot.ahead
        self.sensor_label.setText(TILE_NAMES[robot.cells[row][col]] if robot.maze.rules and robot.inside(row, col)
                                  else ['Üres kamra', 'Fal', 'Arany'][robot.sensor])
        mining = robot.maze.rules is not None
        self.output_tabs.setTabVisible(self.output_tabs.indexOf(self.mining_manual), mining)
        self.manual_panel.setVisible(not mining)
        self.mining_status = ''
        if mining:
            self.mining_status = (f'Energia: {robot.energy}/{robot.maze.rules.energy} · Lerakott támasz: {len(robot.supports)}'
                                  + ('\nA bánya beomlott, a robot megsemmisült.' if robot.destroyed else
                                     '\nAz akkumulátor lemerült.' if robot.depleted else
                                     '\nTöltőállomás: a Töltés gombbal tölthetsz.' if robot.at_charger else ''))
        self.dimensions.setToolTip(self.mining_status)
        for button in self.mining_buttons.values():
            button.setEnabled(not robot.destroyed and not robot.depleted)
        self.mining_action.setEnabled(not controller.active)
        self.output_action.setEnabled(not controller.active)
        self.output_label.setText(f'Következő futás naplója: {self.output_path.name}')
        self.output_label.setToolTip(str(self.output_path))
        self.dimensions.setText(f'{robot.row + 1}. sor // {robot.col + 1}. oszlop // ' + ['ÉSZAK', 'NYUGAT', 'DÉL', 'KELET'][robot.direction])
        if mining:
            self.dimensions.setText(self.dimensions.text() + f'\nEnergia {robot.energy}/{robot.maze.rules.energy} · Támasz {len(robot.supports)}'
                                    + (' · Töltő' if robot.at_charger else ''))
        layout_key = (mining, robot.maze.rows, robot.maze.cols)
        if getattr(self, '_mining_layout', None) != layout_key:
            self._mining_layout = layout_key
            self.game.inspector_panel.title.setText('FUTÁS // ROBOT' if mining else 'KÉZI VEZÉRLÉS')
            self.game.arrange_panels()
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
        self.filename.setText(self.input_path.name + (' *' if self.is_dirty() else ''))
        self.filename.setToolTip(str(self.input_path))
        if engine:
            self.console.sync_lines(engine.runtime.console)
            self.log_view.sync_lines(engine.logger.lines)
        else:
            self.console.clear()
        values = engine.runtime.variables if engine else {}
        self.variables.setVisible(bool(values))
        self.variables_empty.setVisible(not values)
        self.variables.setRowCount(len(values))
        for row, (name, value) in enumerate(values.items()):
            type_name = ('lista · ' + ('logikai' if value.item_type is bool else 'egész' if value.item_type is int else 'üres')
                         if isinstance(value, ListValue) else 'logikai' if type(value) is bool else 'egész')
            name_item = self.variables.item(row, 0)
            previous = self._variable_values.get(name)
            if name_item is None or name_item.text() != name:
                for col, text in enumerate([name, type_name, value_text(value)]):
                    item = QTableWidgetItem(text)
                    if col == 2:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    self.variables.setItem(row, col, item)
            elif type(previous) is not type(value) or previous != value:
                self.variables.item(row, 1).setText(type_name)
                self.variables.item(row, 2).setText(value_text(value))
            if isinstance(value, ListValue):
                self.variables.item(row, 2).setToolTip(value_text(value))
        self._variable_values = values.copy()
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
            self.show_message(f'A naplófájl nem hozható létre vagy nem írható: {exc}')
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
        if not self.is_dirty():
            return True
        dialog = QMessageBox(self)
        dialog.setWindowTitle('Nem mentett program')
        dialog.setText('A program, a térkép vagy az energiaköltségek módosításai még nincsenek elmentve.')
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
            self.load_input(Path(path), check_discard=False)

    def is_dirty(self) -> bool:
        return self.source.toPlainText() != self.saved_source or self.input_document.maze != self.saved_maze

    def load_input(self, path: Path, *, check_discard=True) -> None:
        if check_discard and not self.can_discard():
            return
        try:
            candidate = Path(path)
            if candidate.resolve() == self.output_path.resolve():
                raise ValueError('A bemenet és a naplófájl nem lehet azonos.')
            document = read_input(candidate)
            self.controller.stop()
            self.input_path, self.input_document = candidate, document
            self.saved_source, self.saved_maze = document.source, document.maze
            self.execution_source = None
            self.controller.maze = document.maze
            self.controller.reset()
            self.log_view.clear()
            self.source.setPlainText(document.source)
            self.source_changed()
            self.game.notifications.clear()
            self.show_message(candidate.name, 'info', title='PROGRAM MEGNYITVA')
        except (OSError, ValueError) as exc:
            self.show_message(str(exc))

    def choose_output(self) -> None:
        if self.controller.active:
            return
        filename, _ = QFileDialog.getSaveFileName(self, 'Következő futás naplófájlja', str(self.output_path), 'Szövegfájlok (*.txt)')
        if not filename:
            return
        candidate = Path(filename)
        if candidate.resolve() == self.input_path.resolve():
            self.show_message('A bemenet és a naplófájl nem lehet azonos.')
            return
        self.output_path = self.controller.output_path = candidate
        self.refresh(follow=False)
        self.show_message(str(candidate), 'info', title='NAPLÓ HELYE KIVÁLASZTVA')

    def configure_mining(self) -> None:
        if self.controller.active:
            return
        dialog = MiningDialog(self.input_document.maze, self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result_maze is not None:
            self.apply_maze(dialog.result_maze)
        dialog.deleteLater()

    def apply_maze(self, maze) -> None:
        if self.controller.active or maze == self.input_document.maze:
            return
        self.input_document = InputDocument(maze, self.source.toPlainText())
        self.execution_source = None
        self.controller.maze = maze
        self.controller.reset()
        self.log_view.clear()
        self.setWindowModified(self.is_dirty())
        self.refresh(follow=False)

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
            save_text(path, text)
            self.input_path, self.saved_source = path, source
            self.saved_maze = self.input_document.maze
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
        self.show_syntax_help()
        self.syntax_help.open_topic('Első lépések')

    def closeEvent(self, event) -> None:
        if self._fatal_exit or self.can_discard():
            self.controller.stop()
            self.game.notifications.clear()
            event.accept()
        else:
            event.ignore()

    def open_recovery(self) -> None:
        filename = self.settings.value('recovery/lastFile', '')
        if filename:
            self.load_input(Path(filename))

    def shutdown_on_fatal_error(self, message: str) -> None:
        if self._fatal_exit:
            return
        self._fatal_exit = True
        self.exit_code = 1
        details = [f'Végzetes hiba: {message}']
        if self.is_dirty():
            try:
                folder = recovery_directory()
                folder.mkdir(parents=True, exist_ok=True)
                path = folder / f'{self.input_path.stem}-{uuid4().hex}.txt'
                save_text(path, InputDocument(self.input_document.maze, self.source.toPlainText()).to_text())
                self.recovery_path = path
                self.settings.setValue('recovery/lastFile', str(path))
                self.settings.sync()
                details.append(f'Helyreállítási másolat: {path}')
            except (OSError, UnicodeError) as exc:
                details.append(f'A helyreállítási másolat mentése sikertelen: {exc}')
        if sys.stderr is not None:
            try:
                print('\n'.join(details), file=sys.stderr, flush=True)
            except (OSError, UnicodeError):
                pass
        self.close()
        QApplication.exit(self.exit_code)


def launch(input_path: str | None, output_path: str | None) -> int:
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName('MineScript')
    app.setOrganizationName('MineScript')
    app.setStyle('Fusion')
    load_fonts()
    app.setFont(QFont('Montserrat', 10))
    window = MainWindow(Path(input_path) if input_path else None, Path(output_path) if output_path else None)
    window.fit_to_screen()
    window.show()
    result = app.exec()
    return window.exit_code or result
