"""Csak az új konzol- és naplósorokat illeszti a dokumentum végére."""
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QPlainTextEdit


class OutputView(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lines = None
        self._count = 0
        self._revision = self.document().revision()

    def clear(self):
        self._lines = None
        self._count = 0
        if not self.document().isEmpty():
            super().clear()
        self._revision = self.document().revision()

    def sync_lines(self, lines: list[str]) -> None:
        reset = (lines is not self._lines or len(lines) < self._count
                 or self.document().revision() != self._revision)
        if not reset and len(lines) == self._count:
            return
        bar = self.verticalScrollBar()
        position = bar.value()
        follow = position >= bar.maximum()
        if reset:
            self.setPlainText('\n'.join(lines))
        else:
            cursor = QTextCursor(self.document())
            cursor.movePosition(QTextCursor.MoveOperation.End)
            cursor.insertText(('\n' if self._count else '') + '\n'.join(lines[self._count:]))
        self._lines, self._count = lines, len(lines)
        self._revision = self.document().revision()
        bar.setValue(bar.maximum() if follow or reset else position)
