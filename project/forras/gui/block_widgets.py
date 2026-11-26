from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QLabel, QVBoxLayout,
)

from core.ast_nodes import Statement
from core.errors import SyntaxIssue
from core.lexer import validate_identifier, validate_simple
from core.parser import parse
from gui.appearance import dialog_heading
from gui.value_choice import ChoiceCombo, ValueChoice
from gui.syntax_help import SyntaxHelpDialog
from gui.theme import Theme

KINDS = [('step', 'step forward'), ('turn', 'turn by'), ('mine', 'mine here'), ('print', 'print'), ('set', 'set'), ('if', 'if'), ('ifelse', 'if-else'), ('while', 'while')]
OPERATORS = ['value', 'isThere', 'not', '+', '-', '*', '=', '<>', '<', '<=', '>', '>=', 'and', 'or']
OPERATOR_LABELS = ['Egyszerű érték / változó', 'isThere — Szenzor', 'not — Tagadás',
                   '+ — Összeadás', '− — Kivonás', '* — Szorzás', '= — Egyenlő',
                   '<> — Nem egyenlő', '< — Kisebb', '<= — Kisebb vagy egyenlő',
                   '> — Nagyobb', '>= — Nagyobb vagy egyenlő', 'and — És', 'or — Vagy']


class BlockDialog(QDialog):
    """Nyelvtanilag érvényes blokk, futásidejű megkötések nélkül."""

    def __init__(self, kind: str, node: Statement | None = None, parent=None, *, variables=()) -> None:
        super().__init__(parent)
        scale = getattr(parent.window(), 'ui_scale', 1.) if parent else 1.
        self.setWindowTitle('Blokk módosítása' if node else 'Új blokk')
        self.setMinimumWidth(round(480 * scale))
        self.result_node: Statement | None = None
        self.theme = getattr(parent.window(), 'theme', Theme()) if parent else Theme()
        self.helper = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(*(round(24 * scale) for _ in range(4)))
        layout.setSpacing(round(16 * scale))
        close = dialog_heading(layout, 'BLOKK', 'SZERKESZTÉS', self.reject)
        close.setFixedSize(round(32 * scale), round(32 * scale))
        form = QFormLayout()
        form.setVerticalSpacing(round(12 * scale))
        self.kind_combo = ChoiceCombo()
        for key, label in KINDS:
            self.kind_combo.addItem(label, key)
        self.kind_combo.setCurrentIndex(self.kind_combo.findData(kind))
        self.kind_combo.setEnabled(node is None)
        form.addRow('Utasítás', self.kind_combo)
        self.target = ValueChoice('x', variables, identifiers_only=True)
        self.target.setAccessibleName('Változónév')
        self.operator = ChoiceCombo()
        for op, label in zip(OPERATORS, OPERATOR_LABELS):
            self.operator.addItem(label, op)
        self.first = ValueChoice('1', variables)
        self.second = ValueChoice('1', variables)
        self.first.setAccessibleName('Első érték vagy feltétel')
        self.second.setAccessibleName('Második operandus')
        form.addRow('Változónév', self.target)
        form.addRow('Értékblokk', self.operator)
        form.addRow('Érték / első operandus', self.first)
        form.addRow('Második operandus', self.second)
        self.form = form
        layout.addLayout(form)
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        self.hint.setObjectName('mutedText')
        layout.addWidget(self.hint)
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
        self.help_button = self.buttons.addButton('Szintaxis és példák', QDialogButtonBox.ButtonRole.HelpRole)
        self.help_button.clicked.connect(self.show_help)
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
        self.operator.currentIndexChanged.connect(self.configure_fields)
        self.kind_combo.currentIndexChanged.connect(self.configure_fields)
        self.configure_fields()

    def configure_fields(self):
        kind, op = self.kind_combo.currentData(), self.operator.currentData()
        context = ('sensor' if op == 'isThere' else 'boolean' if op in ('not', 'and', 'or') else 'value') if kind == 'set' else (
            'boolean' if kind in ('if', 'ifelse', 'while') else kind)
        self.first.configure(context)
        self.second.configure(context)
        hints = {
            'sensor': 'A robot előtti mező: 0 = üres, 1 = fal, 2 = arany. Változó is választható.',
            'turn': 'Balra számolt negyedfordulatok: 1 = balra, 2 = hátra, 3 = jobbra. Nagyobb szám és változó is megadható.',
            'step': 'Előrelépés mezőkben. Válassz számot vagy változót; a robot az aranyat külön bányássza ki.',
            'boolean': 'Logikai érték vagy változó szükséges. Összehasonlítást előbb külön set blokkban számolj ki.',
            'mine': 'Az aktuális mező aranyát gyűjti be. Nincs paramétere.',
        }
        self.hint.setText(hints.get(context, 'Válassz számot, logikai értéket vagy változót. Új név is beírható; a típusokat a futtatás ellenőrzi.'))
        self.validate()

    def show_help(self):
        if self.helper is None:
            self.helper = SyntaxHelpDialog(self)
        kind, op = self.kind_combo.currentData(), self.operator.currentData()
        title = {'step': 'step forward', 'turn': 'turn by', 'mine': 'mine here', 'ifelse': 'if / else', 'if': 'if / else'}.get(kind, kind)
        if kind == 'set' and op != 'value':
            title = ('isThere' if op == 'isThere' else 'and or not' if op in ('not', 'and', 'or')
                     else '+ - *' if op in ('+', '-', '*') else '= <> < <= > >=')
        self.helper.open_topic(title)
        self.helper.show()
        self.helper.raise_()
        self.helper.activateWindow()

    def done(self, result):
        if self.helper is not None:
            self.helper.close()
        super().done(result)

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
