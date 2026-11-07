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
        self.ui_scale = 1.
        self.compact = None
        # A széles, egysoros elrendezés minimuma ne akadályozza a két sorra törést.
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.arrange(True)

    def arrange(self, compact, *, force=False):
        if compact == self.compact and not force:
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
        self.setFixedHeight(self.grid.sizeHint().height())

    def set_ui_scale(self, scale):
        self.ui_scale = scale
        self.grid.setContentsMargins(0, round(8 * scale), 0, 0)
        self.grid.setSpacing(round(4 * scale))
        self.reflow(force=True)

    def reflow(self, *, force=False):
        needed = sum(button.sizeHint().width() for button in self.buttons)
        needed += self.speed.sizeHint().width() + 7 * self.grid.spacing()
        self.arrange(self.width() < needed, force=force)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reflow()
