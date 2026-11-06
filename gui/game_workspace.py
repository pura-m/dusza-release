"""Ugyanazok a natív panelek munkafelületként és a robotkamera fölött."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect, QLabel, QTabWidget, QVBoxLayout, QWidget

from core.robot import Robot
from gui.game_view import GameView


class GameWorkspace(QWidget):
    def __init__(self, robot: Robot, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName('workspace')
        self.immersive = False
        self.block_mode = True
        self.camera = GameView(robot, self)
        self.camera.hide()
        self.header = QWidget(self)
        self.header.setObjectName('workspaceHeader')
        self.map_panel, self.map_layout = self.panel('TÉRKÉP', 'mapPanel', right=True)
        self.editor_panel, self.editor_layout = self.panel('ROBOTPROGRAM', 'editorPanel')
        self.inspector_panel, self.inspector_layout = self.panel('KÉZI VEZÉRLÉS', 'inspectorPanel')
        self.inspector = QTabWidget()
        self.inspector.setMinimumHeight(105)
        self.inspector_layout.addWidget(self.inspector, 1)

    def panel(self, title: str, name: str, *, right=False):
        panel = QFrame(self)
        panel.setObjectName(name)
        panel.setProperty('panel', 'right' if right else 'left')
        panel.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        label = QLabel(title)
        label.setObjectName('sectionTitle')
        layout.addWidget(label)
        shadow = QGraphicsDropShadowEffect(panel)
        shadow.setBlurRadius(32)
        shadow.setOffset(0, 6)
        shadow.setColor(Qt.GlobalColor.black)
        panel.setGraphicsEffect(shadow)
        return panel, layout

    def set_immersive(self, enabled: bool):
        self.immersive = enabled
        self.camera.setVisible(enabled)
        self.arrange_panels()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.arrange_panels()

    def set_block_mode(self, enabled: bool) -> None:
        self.block_mode = enabled
        self.arrange_panels()

    def arrange_panels(self) -> None:
        width, height = self.width(), self.height()
        sx, sy = round(width * .05), round(height * .065)
        self.camera.setGeometry(self.rect())
        self.header.setGeometry(sx, sy, width - 2 * sx, 78)
        top, bottom = sy + 96, height - sy
        available = max(1, bottom - top)
        gap = 24
        if self.immersive:
            # 90vw >= editor + 24px open space + inspector, including the minimum window.
            right_width = min(440, max(330, round(width * .29)))
            left_width = min(760, width - 2 * sx - right_width - gap)
            editor_height = min(available, max(430 if self.block_mode else 330,
                                             min(560, round(height * (.55 if self.block_mode else .43)))))
            inspector_height = min(available, max(255, min(370, round(height * .36))))
            map_height = min(260, max(185, available - inspector_height - 24))
            map_width = min(320, max(230, round(width * .22)))
            self.editor_panel.setGeometry(sx, bottom - editor_height, left_width, editor_height)
            self.inspector_panel.setGeometry(width - sx - right_width, bottom - inspector_height, right_width, inspector_height)
            self.map_panel.setGeometry(width - sx - map_width, top, map_width, map_height)
        else:
            # Both columns end at the same safe-area baseline; the right has a 16px gap.
            right_width = min(round(height * .68), round((width - 2 * sx) * .40))
            left_width = min(round(height * .96), width - 2 * sx - right_width - gap)
            inspector_height = max(250, round(available * .46))
            map_height = available - inspector_height - 16
            self.editor_panel.setGeometry(sx, top, left_width, available)
            self.map_panel.setGeometry(width - sx - right_width, top, right_width, map_height)
            self.inspector_panel.setGeometry(width - sx - right_width, bottom - inspector_height, right_width, inspector_height)
        for panel in (self.editor_panel, self.map_panel, self.inspector_panel):
            panel.graphicsEffect().setEnabled(self.immersive)
        self.camera.lower()
        self.header.raise_()
