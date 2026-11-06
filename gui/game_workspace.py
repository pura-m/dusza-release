"""A jateknezeti kamera es az arra helyezett, valodi szerkesztopanelek."""
from PySide6.QtCore import QRect, Qt
from PySide6.QtWidgets import QFrame, QLabel, QTabWidget, QVBoxLayout, QWidget

from core.robot import Robot
from gui.game_view import GameView


class GameWorkspace(QWidget):
    def __init__(self, robot: Robot, parent=None) -> None:
        super().__init__(parent)
        self.block_mode = False
        self.camera = GameView(robot, self)
        self.map_panel, self.map_layout = self.panel('Térkép', 'gameMap')
        self.editor_panel, self.editor_layout = self.panel('Robotprogram', 'gameEditor')
        self.inspector_panel, self.inspector_layout = self.panel('Kézi vezérlés és futás', 'gameInspector')
        self.inspector = QTabWidget()
        self.inspector.setMinimumHeight(115)
        self.inspector_layout.addWidget(self.inspector, 1)
        self.hint = QLabel('Kattints a képre: W / A / D · E: bányászás · Esc: kód', self)
        self.hint.setObjectName('gameHint')
        self.hint.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def panel(self, title: str, name: str):
        panel = QFrame(self)
        panel.setObjectName(name)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)
        label = QLabel(title)
        label.setObjectName('gamePanelTitle')
        layout.addWidget(label)
        return panel, layout

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.arrange_panels()

    def set_block_mode(self, enabled: bool) -> None:
        self.block_mode = enabled
        self.arrange_panels()

    def arrange_panels(self) -> None:
        width, height = self.width(), self.height()
        margin = 14
        self.camera.setGeometry(self.rect())
        editor_width = min(650, max(480, int(width * .46)))
        editor_height = (min(440, max(360, int(height * .56))) if self.block_mode
                         else min(360, max(260, int(height * .42))))
        inspector_width = min(420, max(340, int(width * .30)))
        inspector_height = min(310, max(260, int(height * .37)))
        self.editor_panel.setGeometry(QRect(margin, height - margin - editor_height, editor_width, editor_height))
        self.inspector_panel.setGeometry(QRect(width - margin - inspector_width, height - margin - inspector_height, inspector_width, inspector_height))
        map_width = min(260, max(210, int(width * .19)))
        map_height = min(235, max(190, height - inspector_height - margin * 3))
        self.map_panel.setGeometry(QRect(width - margin - map_width, margin, map_width, map_height))
        self.hint.setGeometry(margin + 4, height - margin - editor_height - 30, editor_width, 24)
        self.camera.lower()

