from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit, QVBoxLayout,
)

from core.ast_nodes import Statement
from core.errors import SyntaxIssue
from core.lexer import validate_identifier, validate_simple
from core.parser import parse
from core.serializer import statement_text
from gui.appearance import dialog_heading

KINDS = [('step', 'step forward'), ('turn', 'turn by'), ('mine', 'mine here'), ('print', 'print'), ('set', 'set'), ('if', 'if'), ('ifelse', 'if-else'), ('while', 'while')]
OPERATORS = ['value', 'isThere', 'not', '+', '-', '*', '=', '<>', '<', '<=', '>', '>=', 'and', 'or']


class BlockDialog(QDialog):
    """Nyelvtanilag érvényes blokk, futásidejű megkötések nélkül."""

    def __init__(self, kind: str, node: Statement | None = None, parent=None) -> None:
        super().__init__(parent)
        scale = getattr(parent.window(), 'ui_scale', 1.) if parent else 1.
        self.setWindowTitle('Blokk módosítása' if node else 'Új blokk')
        self.setMinimumWidth(round(480 * scale))
        self.result_node: Statement | None = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(*(round(24 * scale) for _ in range(4)))
        layout.setSpacing(round(16 * scale))
        close = dialog_heading(layout, 'BLOKK', 'SZERKESZTÉS', self.reject)
        close.setFixedSize(round(32 * scale), round(32 * scale))
        form = QFormLayout()
        form.setVerticalSpacing(round(12 * scale))
        self.kind_combo = QComboBox()
        for key, label in KINDS:
            self.kind_combo.addItem(label, key)
        self.kind_combo.setCurrentIndex(self.kind_combo.findData(kind))
        self.kind_combo.setEnabled(node is None)
        form.addRow('Utasítás', self.kind_combo)
        self.target = QLineEdit('x')
        self.target.setAccessibleName('Változónév')
        self.operator = QComboBox()
        for op in OPERATORS:
            self.operator.addItem('Egyszerű érték' if op == 'value' else op, op)
        self.first = QLineEdit('1')
        self.second = QLineEdit('1')
        self.first.setAccessibleName('Első érték vagy feltétel')
        self.second.setAccessibleName('Második operandus')
        form.addRow('Változónév', self.target)
        form.addRow('Értékblokk', self.operator)
        form.addRow('Érték / első operandus', self.first)
        form.addRow('Második operandus', self.second)
        self.form = form
        layout.addLayout(form)
        self.preview = QLabel()
        self.preview.setObjectName('codePreview')
        self.preview.setTextFormat(Qt.TextFormat.PlainText)
        self.preview.setWordWrap(True)
        layout.addWidget(self.preview)
        self.error = QLabel()
        self.error.setObjectName('errorText')
        self.error.setWordWrap(True)
        layout.addWidget(self.error)
        self.buttons = QDialogButtonBox()
        self.save_button = self.buttons.addButton('Alkalmazás' if node else 'Beszúrás', QDialogButtonBox.ButtonRole.AcceptRole)
        self.buttons.addButton('Mégse', QDialogButtonBox.ButtonRole.RejectRole)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        if node:
            self.target.setText(node.target or 'x')
            if node.expression:
                self.operator.setCurrentIndex(self.operator.findData(node.expression.operator))
                self.first.setText(node.expression.operands[0])
                if len(node.expression.operands) == 2:
                    self.second.setText(node.expression.operands[1])
            else:
                self.first.setText(node.argument or '1')
        elif kind in ('if', 'ifelse', 'while'):
            self.first.setText('true')
        for edit in (self.target, self.first, self.second):
            edit.textChanged.connect(self.validate)
        self.operator.currentIndexChanged.connect(self.validate)
        self.kind_combo.currentIndexChanged.connect(self.validate)
        self.validate()

    def validate(self) -> None:
        kind = self.kind_combo.currentData()
        op = self.operator.currentData()
        is_set = kind == 'set'
        self.form.setRowVisible(self.target, is_set)
        self.form.setRowVisible(self.operator, is_set)
        self.form.setRowVisible(self.first, kind != 'mine')
        self.form.setRowVisible(self.second, is_set and op not in ('value', 'isThere', 'not'))
        first, second = self.first.text().strip(), self.second.text().strip()
        if is_set:
            expression = first if op == 'value' else f'{op} {first}' if op in ('not', 'isThere') else f'{first} {op} {second}'
            source = f'set {self.target.text().strip()} to {expression}'
        elif kind == 'mine':
            source = 'mine here'
        elif kind == 'ifelse':
            source = f'if {first}\nelse'
        else:
            prefix = {'step': 'step forward', 'turn': 'turn by'}.get(kind, kind)
            source = f'{prefix} {first}'
        self.preview.setText(source)
        try:
            if is_set:
                validate_identifier(self.target.text().strip())
            if kind != 'mine':
                validate_simple(first)
            if is_set and op not in ('value', 'isThere', 'not'):
                validate_simple(second)
            self.result_node = parse(source).statements[0]
            self.error.clear()
            self.error.hide()
            self.save_button.setEnabled(True)
        except SyntaxIssue as exc:
            self.result_node = None
            self.error.setText(exc.message)
            self.error.show()
            self.save_button.setEnabled(False)
