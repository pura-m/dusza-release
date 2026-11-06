"""Akcióhoz kötött gombok és keskeny ablakban kétsoros futásvezérlés."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QSizePolicy, QToolButton, QWidget


def action_button(action, parent=None, *, label=None):
    button = QToolButton(parent)
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
    button.setDefaultAction(action)
    if label:
        button.setText(label)
    return button


class ExecutionBar(QWidget):
    def __init__(self, actions, speed, parent=None):
        super().__init__(parent)
        self.setObjectName('executionBar')
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 8, 0, 0)
        self.grid.setSpacing(4)
        self.buttons = [action_button(action) for action in actions]
        self.buttons[0].setObjectName('runButton')
        self.speed = speed
        self.compact = None
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.arrange(True)

    def arrange(self, compact):
        if compact == self.compact:
            return
        self.compact = compact
        while self.grid.count():
            self.grid.takeAt(0)
        for col in range(8):
            self.grid.setColumnStretch(col, 0)
        for index, button in enumerate(self.buttons):
            self.grid.addWidget(button, index // 3 if compact else 0, index % 3 if compact else index)
        spacer, column = (3, 4) if compact else (6, 7)
        self.grid.setColumnStretch(spacer, 1)
        self.grid.addWidget(self.speed, 0, column, 2 if compact else 1, 1, Qt.AlignmentFlag.AlignVCenter)
        self.setFixedHeight(78 if compact else 42)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.arrange(self.width() < 670)
