"""Pálya és műveletenkénti energiaköltségek szerkesztése."""
from dataclasses import asdict

from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QFormLayout, QLabel,
    QPlainTextEdit, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
)

from core.maze import Maze, parse_input
from core.mining import COST_LABELS, MiningRules


class MiningDialog(QDialog):
    def __init__(self, maze: Maze, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Bánya és energiaköltségek')
        self.resize(680, 640)
        self.setMinimumSize(480, 380)
        if self.screen():
            self.resize(min(680, self.screen().availableGeometry().width() - 40),
                        min(640, self.screen().availableGeometry().height() - 80))
        self.result_maze = None
        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        content = QVBoxLayout(body)
        self.enabled = QCheckBox('II. fordulós bányászati mód')
        self.enabled.setChecked(maze.rules is not None)
        content.addWidget(self.enabled)
        explanation = QLabel('A kapacitás és az energiaköltségek a pályával együtt menthetők; '
                             'módosításuk alaphelyzetbe állítja a robotot. A régi mód változatlanul működik.')
        explanation.setWordWrap(True)
        content.addWidget(explanation)
        legend = QLabel('Térkép: . üres · @ arany · # átfúrhatatlan · ^ < v > robot\n'
                        'Bányászati módban: r fúrható kőzet · g aranytartalmú kőzet. A robot kezdőmezője a töltőállomás. Legfeljebb 15 × 15 mező.')
        legend.setWordWrap(True)
        content.addWidget(legend)
        self.map_edit = QPlainTextEdit()
        self.map_edit.setAccessibleName('Bánya térképe')
        lines = maze.map_text().splitlines()
        self.map_edit.setPlainText('\n'.join(lines[2:] if maze.rules else lines[1:]))
        self.map_edit.setMinimumHeight(100)
        self.map_edit.setMaximumHeight(180)
        content.addWidget(self.map_edit)
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        self.fields = {}
        definitions = [('energy', 'Akkukapacitás / kezdő energia', 1, 100000)]
        definitions += [(key, title, 0, 1000) for key, title in COST_LABELS.items()]
        values = asdict(maze.rules or MiningRules())
        for key, title, minimum, maximum in definitions:
            field = QSpinBox()
            field.setRange(minimum, maximum)
            field.setValue(values[key])
            field.setAccessibleName(title)
            form.addRow(title, field)
            self.fields[key] = field
            field.valueChanged.connect(self.validate)
        content.addLayout(form)
        note = QLabel('Fúráskor a robot az előtti mezőt megnyitja és belép. Ha az új mező nyolc '
                      'szomszédjából legalább hat üres és támasz nélküli, a bánya beomlik, a robot megsemmisül. '
                      'Támasz korlátlanul rakható, mezőnként egy. A kezdőmezőn külön művelettel tölthető az akku. '
                      'A 0-ra fogyó energia leállítja a futást. A költséget az egyes műveletek előtt vonjuk le; '
                      'a lemerítő művelet már nem hajtódik végre. A számértékek saját alapbeállítások.')
        note.setWordWrap(True)
        content.addWidget(note)
        scroll.setWidget(body)
        layout.addWidget(scroll)
        self.error = QLabel()
        self.error.setWordWrap(True)
        self.error.setObjectName('errorText')
        layout.addWidget(self.error)
        buttons = QDialogButtonBox()
        self.apply_button = buttons.addButton('Alkalmazás', QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton('Mégse', QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.enabled.toggled.connect(self.validate)
        self.map_edit.textChanged.connect(self.validate)
        self.validate()

    def validate(self, *_):
        if not hasattr(self, 'apply_button'):
            return
        for field in self.fields.values():
            field.setEnabled(self.enabled.isChecked())
        try:
            rows = self.map_edit.toPlainText().splitlines()
            if not rows:
                raise ValueError('Adj meg egy térképet és pontosan egy robotot.')
            header = ''
            if self.enabled.isChecked():
                rules = MiningRules(**{key: field.value() for key, field in self.fields.items()})
                header = rules.header() + '\n'
            self.result_maze = parse_input(header + f'{len(rows)} {len(rows[0])}\n' + '\n'.join(rows) + '\n').maze
        except ValueError as exc:
            self.result_maze = None
            self.error.setText(str(exc))
            self.apply_button.setEnabled(False)
        else:
            self.error.clear()
            self.apply_button.setEnabled(True)
