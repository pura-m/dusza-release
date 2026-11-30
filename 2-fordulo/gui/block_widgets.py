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
KINDS += [('list.new', 'Lista létrehozása'), ('list.append', 'Lista bővítése'),
          ('list.set', 'Listaelem módosítása'), ('list.remove', 'Listaelem törlése'),
          ('list.clear', 'Lista ürítése'), ('mine.drill', 'Fúrás előre'), ('mine.support', 'Támasz elhelyezése'), ('mine.charge', 'Akkumulátor feltöltése')]
OPERATORS = ['value', 'isThere', 'not', '+', '-', '*', '=', '<>', '<', '<=', '>', '>=', 'and', 'or']
OPERATOR_LABELS = ['Egyszerű érték / változó', 'isThere — Szenzor', 'not — Tagadás',
                   '+ — Összeadás', '− — Kivonás', '* — Szorzás', '= — Egyenlő',
                   '<> — Nem egyenlő', '< — Kisebb', '<= — Kisebb vagy egyenlő',
                   '> — Nagyobb', '>= — Nagyobb vagy egyenlő', 'and — És', 'or — Vagy']
OPERATORS += ['list.get', 'list.length', 'mine.energy', 'mine.scan', 'mine.supports', 'mine.risk', 'mine.safe', 'mine.hasGold']
OPERATOR_LABELS += ['Listaelem kiolvasása', 'Lista hossza', 'Maradék energia',
                    'Kőzet érzékelése', 'Lerakott támaszok száma', 'Következő fúrás beomlásveszélye',
                    'Biztonságosan fúrható fal', 'Aranytartalmú fúrható fal']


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
        self.target = ValueChoice('adatok' if kind.startswith('list.') else 'x', variables, identifiers_only=True)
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
                if node.expression.operands:
                    self.first.setText(node.expression.operands[0])
                if len(node.expression.operands) == 2:
                    self.second.setText(node.expression.operands[1])
            elif node.kind.startswith('list.'):
                if node.operands:
                    self.first.setText(node.operands[0])
                if len(node.operands) > 1:
                    self.second.setText(node.operands[1])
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
        self.first.identifiers_only = kind == 'set' and op.startswith('list.')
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
        if kind.startswith('list.') or (kind == 'set' and op.startswith('list.')):
            self.hint.setText('A lista 0-tól indexelt, és egyféle elemtípust tárol: egész számot vagy logikai értéket. '
                              'A lista nevét és az értékeket a választókból is megadhatod.')
        elif kind.startswith('mine.') or (kind == 'set' and op.startswith('mine.')):
            self.hint.setText('A Bánya és energiaköltségek menüben kapcsolható be. A fúrás előrelépéssel jár; '
                              'a kezdőmezőn a mine.charge teljesen feltölti az akkumulátort.')
        self.validate()

    def show_help(self):
        if self.helper is None:
            self.helper = SyntaxHelpDialog(self)
        kind, op = self.kind_combo.currentData(), self.operator.currentData()
        title = {'step': 'step forward', 'turn': 'turn by', 'mine': 'mine here', 'ifelse': 'if / else', 'if': 'if / else'}.get(kind, kind)
        if kind == 'set' and op != 'value':
            title = ('isThere' if op == 'isThere' else 'and or not' if op in ('not', 'and', 'or')
                     else '+ - *' if op in ('+', '-', '*') else '= <> < <= > >=')
        if kind.startswith('list.') or (kind == 'set' and op.startswith('list.')):
            title = 'Listák'
        elif kind.startswith('mine.') or (kind == 'set' and op.startswith('mine.')):
            title = 'Bányászat'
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
        is_list = kind.startswith('list.')
        no_arguments = kind in ('mine', 'mine.drill', 'mine.support', 'mine.charge', 'list.new', 'list.clear')
        zero_query = is_set and op.startswith('mine.')
        binary = is_set and op not in ('value', 'isThere', 'not', 'list.length') and not zero_query
        self.form.setRowVisible(self.target, is_set or is_list)
        self.form.setRowVisible(self.operator, is_set)
        self.form.setRowVisible(self.first, not no_arguments and not zero_query)
        self.form.setRowVisible(self.second, binary or kind == 'list.set')
        self.form.labelForField(self.target).setText('Lista neve' if is_list else 'Változónév')
        self.form.labelForField(self.first).setText('Lista neve' if is_set and op.startswith('list.') else
                                                  'Index (0-tól)' if kind in ('list.set', 'list.remove') else 'Érték / első operandus')
        self.form.labelForField(self.second).setText('Index (0-tól)' if is_set and op == 'list.get' else
                                                   'Új érték' if kind == 'list.set' else 'Második operandus')
        first, second = self.first.text().strip(), self.second.text().strip()
        if is_set:
            if zero_query:
                expression = op
            elif op == 'list.get':
                expression = f'{op} {first} {second}'
            elif op == 'list.length':
                expression = f'{op} {first}'
            else:
                expression = first if op == 'value' else f'{op} {first}' if op in ('not', 'isThere') else f'{first} {op} {second}'
            source = f'set {self.target.text().strip()} to {expression}'
        elif is_list:
            args = [] if no_arguments else [first, second] if kind == 'list.set' else [first]
            source = ' '.join([kind, self.target.text().strip(), *args])
        elif kind.startswith('mine.'):
            source = kind
        elif kind == 'mine':
            source = 'mine here'
        elif kind == 'ifelse':
            source = f'if {first}\nelse'
        else:
            prefix = {'step': 'step forward', 'turn': 'turn by'}.get(kind, kind)
            source = f'{prefix} {first}'
        self.preview.setText(source)
        try:
            if is_set or is_list:
                validate_identifier(self.target.text().strip())
            if not no_arguments and not zero_query:
                if is_set and op.startswith('list.'):
                    validate_identifier(first)
                else:
                    validate_simple(first)
            if binary or kind == 'list.set':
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
