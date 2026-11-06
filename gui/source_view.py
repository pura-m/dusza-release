import re

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QSyntaxHighlighter, QTextCharFormat, QTextCursor, QTextFormat
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget


class MineHighlighter(QSyntaxHighlighter):
    def highlightBlock(self, text: str) -> None:
        styles = [
            (r'\b(step|forward|turn|by|mine|here|print|set|to|isThere)\b', '#dedede'),
            (r'\b(if|else|while|and|or|not)\b', '#f2b33d'),
            (r'\b(true|false|[0-9]+)\b', '#a5c7bb'),
        ]
        for pattern, color in styles:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            for match in re.finditer(pattern, text):
                self.setFormat(match.start(), len(match.group()), fmt)


class LineNumbers(QWidget):
    def __init__(self, editor: 'SourceView') -> None:
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self) -> QSize:
        return QSize(self.editor.number_width(), 0)

    def paintEvent(self, event) -> None:
        self.editor.paint_numbers(event)


class SourceView(QPlainTextEdit):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(QFont('Consolas', 11))
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setPlaceholderText('A blokkokból összeállított MineScript-forrás itt jelenik meg.')
        self.setAccessibleName('MineScript szöveges forráskód')
        self.numbers = LineNumbers(self)
        self.highlighter = MineHighlighter(self.document())
        self.blockCountChanged.connect(self.update_margins)
        self.updateRequest.connect(self.update_numbers)
        self.update_margins()

    def number_width(self) -> int:
        return 22 + self.fontMetrics().horizontalAdvance('9') * max(2, len(str(self.blockCount())))

    def update_margins(self, *_args) -> None:
        self.setViewportMargins(self.number_width(), 0, 0, 0)

    def update_numbers(self, rect: QRect, dy: int) -> None:
        if dy:
            self.numbers.scroll(0, dy)
        else:
            self.numbers.update(0, rect.y(), self.number_width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_margins()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.numbers.setGeometry(QRect(cr.left(), cr.top(), self.number_width(), cr.height()))

    def paint_numbers(self, event) -> None:
        painter = QPainter(self.numbers)
        painter.fillRect(event.rect(), QColor('#111111'))
        painter.setPen(QColor('#949494'))
        painter.setFont(self.font())
        block = self.firstVisibleBlock()
        number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        while block.isValid() and top <= event.rect().bottom():
            height = round(self.blockBoundingRect(block).height())
            if block.isVisible() and top + height >= event.rect().top():
                painter.drawText(0, top, self.numbers.width() - 12, self.fontMetrics().height(), Qt.AlignmentFlag.AlignRight, str(number + 1))
            top += height
            block = block.next()
            number += 1

    def highlight_line(self, line: int | None, error: bool = False) -> None:
        selections = []
        if line is not None:
            selection = QTextEdit.ExtraSelection()
            selection.format.setBackground(QColor('#46292c' if error else '#343024'))
            selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
            selection.cursor = QTextCursor(self.document().findBlockByNumber(line - 1))
            selection.cursor.clearSelection()
            selections.append(selection)
            self.setTextCursor(selection.cursor)
            self.ensureCursorVisible()
        self.setExtraSelections(selections)
