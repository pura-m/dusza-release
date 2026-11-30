import re

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QSyntaxHighlighter, QTextCharFormat, QTextCursor, QTextFormat
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget

from gui.theme import Theme


class MineHighlighter(QSyntaxHighlighter):
    def highlightBlock(self, text: str) -> None:
        styles = [
            (r'\b(?:list\.(?:new|append|set|remove|clear|get|length)|mine\.(?:drill|support|charge|energy|scan|supports|risk|safe|hasGold))\b', QFont.Weight.Medium),
            (r'\b(step|forward|turn|by|mine|here|print|set|to|isThere)\b', QFont.Weight.Medium),
            (r'\b(if|else|while|and|or|not)\b', QFont.Weight.Bold),
            (r'\b(true|false|[0-9]+)\b', QFont.Weight.Normal),
        ]
        for pattern, weight in styles:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor('#ffffff'))
            fmt.setFontWeight(weight)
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
    def __init__(self, parent=None, *, editable: bool = False) -> None:
        super().__init__(parent)
        self.theme = Theme()
        self.ui_scale = 1.
        self.highlighted_line = None
        self.line_error = False
        self.setReadOnly(not editable)
        self.setFont(QFont('Consolas', 11))
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 2)
        self.setPlaceholderText('Üres program' if editable else 'Üres forráskód')
        self.setAccessibleName('MineScript szöveges forráskód')
        self.numbers = LineNumbers(self)
        self.highlighter = MineHighlighter(self.document())
        self.blockCountChanged.connect(self.update_margins)
        self.updateRequest.connect(self.update_numbers)
        self.update_margins()

    def replace_source(self, text: str) -> None:
        """A blokkos módosítás is egyetlen visszavonható szövegszerkesztés."""
        if text == self.toPlainText():
            return
        cursor = self.textCursor()
        cursor.beginEditBlock()
        cursor.select(QTextCursor.SelectionType.Document)
        cursor.insertText(text)
        cursor.endEditBlock()
        self.setTextCursor(cursor)

    def keyPressEvent(self, event) -> None:
        if self.isReadOnly():
            super().keyPressEvent(event)
            return
        cursor = self.textCursor()
        if event.key() in (Qt.Key.Key_Tab, Qt.Key.Key_Backtab):
            backwards = event.key() == Qt.Key.Key_Backtab or bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            if not backwards and not cursor.hasSelection():
                cursor.insertText('  ')
                self.setTextCursor(cursor)
                return
            first = self.document().findBlock(cursor.selectionStart())
            last = self.document().findBlock(max(cursor.selectionStart(), cursor.selectionEnd() - 1))
            blocks = []
            block = first
            while block.isValid():
                blocks.append(block)
                if block == last:
                    break
                block = block.next()
            cursor.beginEditBlock()
            for block in reversed(blocks):
                edit = QTextCursor(block)
                if backwards:
                    count = min(2, len(block.text()) - len(block.text().lstrip(' ')))
                    edit.setPosition(block.position() + count, QTextCursor.MoveMode.KeepAnchor)
                    edit.removeSelectedText()
                else:
                    edit.insertText('  ')
            cursor.endEditBlock()
            self.setTextCursor(cursor)
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not cursor.hasSelection():
            prefix = cursor.block().text()[:cursor.positionInBlock()]
            indent = ' ' * (len(prefix) - len(prefix.lstrip(' ')))
            if re.fullmatch(r' *(?:(?:if|while)\s+\S+|else)\s*', prefix):
                indent += '  '
            cursor.beginEditBlock()
            cursor.insertText('\n' + indent)
            cursor.endEditBlock()
            self.setTextCursor(cursor)
            return
        super().keyPressEvent(event)

    def number_width(self) -> int:
        return round(22 * self.ui_scale) + self.fontMetrics().horizontalAdvance('9') * max(2, len(str(self.blockCount())))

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
        painter.setPen(self.theme.color(.48))
        painter.setFont(self.font())
        block = self.firstVisibleBlock()
        number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        while block.isValid() and top <= event.rect().bottom():
            height = round(self.blockBoundingRect(block).height())
            if block.isVisible() and top + height >= event.rect().top():
                active = number + 1 == self.highlighted_line
                painter.setPen(self.theme.color(1 if active else .48))
                if active:
                    painter.fillRect(1, top, 3, height, self.theme.color())
                painter.drawText(0, top, self.numbers.width() - round(12 * self.ui_scale), self.fontMetrics().height(), Qt.AlignmentFlag.AlignRight, str(number + 1))
            top += height
            block = block.next()
            number += 1

    def highlight_line(self, line: int | None, error: bool = False, *, follow: bool = True) -> None:
        self.highlighted_line, self.line_error = line, error
        selections = []
        if line is not None:
            selection = QTextEdit.ExtraSelection()
            selection.format.setBackground(self.theme.color(.26 if error else .12))
            selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
            selection.cursor = QTextCursor(self.document().findBlockByNumber(line - 1))
            selection.cursor.clearSelection()
            selections.append(selection)
            if follow:
                self.setTextCursor(selection.cursor)
                self.ensureCursorVisible()
        self.setExtraSelections(selections)
        self.numbers.update()

    def set_theme(self, theme: Theme) -> None:
        self.theme = theme
        self.highlight_line(self.highlighted_line, self.line_error, follow=False)
