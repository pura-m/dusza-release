"""Választható MineScript-tokenek, a szabad névbevitel megtartásával."""
from PySide6.QtCore import QPointF, QSignalBlocker, Qt, Signal
from PySide6.QtGui import QPainter, QPalette, QPen
from PySide6.QtWidgets import QComboBox, QStyledItemDelegate

from core.ast_nodes import Program
from core.errors import SyntaxIssue
from core.lexer import validate_identifier


def variable_names(program: Program) -> list[str]:
    names = set()

    def visit(nodes):
        for node in nodes:
            tokens = [node.target, node.argument]
            if node.expression:
                tokens.extend(node.expression.operands)
            for token in tokens:
                try:
                    names.add(validate_identifier(token))
                except SyntaxIssue:
                    pass
            visit(node.body)
            visit(node.otherwise or [])

    visit(program.statements)
    return sorted(names, key=lambda name: (name.casefold(), name))


class ChoiceRows(QStyledItemDelegate):
    def sizeHint(self, option, index):
        size = super().sizeHint(option, index)
        size.setHeight(8 if index.data(Qt.ItemDataRole.AccessibleDescriptionRole) == 'separator'
                       else max(28, option.fontMetrics.height() + 12))
        return size

    def paint(self, painter, option, index):
        if index.data(Qt.ItemDataRole.AccessibleDescriptionRole) == 'separator':
            painter.save()
            painter.setPen(option.palette.color(QPalette.ColorRole.Mid))
            painter.drawLine(option.rect.left() + 8, option.rect.center().y(), option.rect.right() - 8, option.rect.center().y())
            painter.restore()
        else:
            super().paint(painter, option, index)


class ChoiceCombo(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setItemDelegate(ChoiceRows(self))
        self.setMaxVisibleItems(10)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(self.palette().color(QPalette.ColorRole.Text), 1.4))
        x, y = self.width() - 11, self.height() / 2
        painter.drawLine(QPointF(x - 3, y - 1.5), QPointF(x, y + 1.5))
        painter.drawLine(QPointF(x, y + 1.5), QPointF(x + 3, y - 1.5))


class ValueChoice(ChoiceCombo):
    textChanged = Signal(str)

    def __init__(self, value, names=(), *, identifiers_only=False):
        super().__init__()
        self.names = tuple(names)
        self.identifiers_only = identifiers_only
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(16)
        self.setMaxVisibleItems(10)
        self.lineEdit().setPlaceholderText('Válassz vagy írj új nevet…')
        self.lineEdit().textChanged.connect(self.textChanged)
        self.currentIndexChanged.connect(self.choose_token)
        self.activated.connect(self.choose_token)
        self.completer().setCaseSensitivity(Qt.CaseSensitivity.CaseSensitive)
        self.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.setToolTip('Válassz a listából, vagy írj saját értéket. Új, még nem inicializált név is megadható.')
        self.configure('value')
        self.setText(value)

    def text(self):
        return self.lineEdit().text()

    def setText(self, value):
        previous = self.text()
        with QSignalBlocker(self), QSignalBlocker(self.lineEdit()):
            super().setCurrentIndex(self.findData(value))
            self.setEditText(value)
        if previous != value:
            self.textChanged.emit(value)

    def choose_token(self, index):
        if index >= 0 and self.itemData(index) is not None:
            self.setText(self.itemData(index))

    def setCurrentIndex(self, index):
        super().setCurrentIndex(index)
        self.choose_token(index)

    def configure(self, context):
        value = self.text()
        labels = {}
        if context == 'sensor':
            labels = {'0': '0 — Üres kamra', '1': '1 — Fal', '2': '2 — Aranyrög'}
        elif context == 'turn':
            labels = {'0': '0 — Nincs fordulás', '1': '1 — Balra 90°', '2': '2 — Hátra 180°',
                      '3': '3 — Jobbra 90°', '4': '4 — Teljes fordulat'}
        elif context == 'boolean':
            labels = {'true': 'true — Igaz', 'false': 'false — Hamis'}
        elif context == 'step':
            labels = {'1': '1 — Egy mező előre', '0': '0 — Nincs mozgás'}
        with QSignalBlocker(self), QSignalBlocker(self.lineEdit()):
            self.clear()
            if not self.identifiers_only:
                for token, label in labels.items():
                    self.addItem(label, token)
                if labels:
                    self.insertSeparator(self.count())
            for name in self.names:
                self.addItem(name, name)
            if not self.identifiers_only:
                if self.names:
                    self.insertSeparator(self.count())
                for token in ['true', 'false', *(str(n) for n in range(101))]:
                    if token not in labels:
                        self.addItem(token, token)
            super().setCurrentIndex(self.findData(value))
            self.setEditText(value)
