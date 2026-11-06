from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QComboBox, QDialog, QHBoxLayout, QLabel, QMenu, QPushButton,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from core.ast_nodes import Statement
from core.editor import BlockDocument, locate
from core.errors import SyntaxIssue
from core.serializer import statement_text
from gui.block_widgets import BlockDialog, KINDS
from gui.theme import Theme


class BlockEditor(QWidget):
    changed = Signal()
    message = Signal(str)

    def __init__(self, document: BlockDocument, parent=None) -> None:
        super().__init__(parent)
        self.document = document
        self.theme = Theme()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        controls = QHBoxLayout()
        self.add_button = QPushButton('Új blokk')
        self.add_button.setToolTip('Válassz egy utasítást, majd add meg a paramétereit.')
        menu = QMenu(self)
        for title, keys in [('Parancsok', ['step', 'turn', 'mine', 'print', 'set']), ('Vezérlés', ['if', 'ifelse', 'while'])]:
            group = menu.addMenu(title)
            for key, label in KINDS:
                if key in keys:
                    group.addAction(label, lambda checked=False, kind=key: self.add_dialog(kind))
        self.add_button.setMenu(menu)
        controls.addWidget(self.add_button)
        self.position = QComboBox()
        self.position.setAccessibleName('Beszúrás helye')
        for label, value in [('Program végére', 'end'), ('Kijelölt elé', 'before'), ('Kijelölt mögé', 'after'), ('Törzs / if ág végére', 'body'), ('Else ág végére', 'else')]:
            self.position.addItem(label, value)
        controls.addWidget(self.position, 1)
        self.edit_button = QPushButton('Módosítás')
        self.edit_button.clicked.connect(self.edit_dialog)
        self.delete_button = QPushButton('Törlés')
        self.delete_button.setToolTip('A kijelölt blokkot a teljes tartalmával törli. Ctrl+Z: visszavonás.')
        self.delete_button.clicked.connect(self.delete_selected)
        controls.addWidget(self.edit_button)
        controls.addWidget(self.delete_button)
        layout.addLayout(controls)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(['Sor', 'Programblokkok'])
        self.tree.setHeaderHidden(True)
        self.tree.setColumnWidth(0, 36)
        self.tree.setTreePosition(1)
        self.tree.setIndentation(18)
        self.tree.setFont(QFont('Consolas', 11))
        self.tree.setUniformRowHeights(True)
        self.tree.setAnimated(False)
        self.tree.setAccessibleName('MineScript blokkstruktúra')
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.context_menu)
        self.tree.itemSelectionChanged.connect(self.selection_changed)
        self.tree.itemDoubleClicked.connect(lambda *_: self.edit_dialog())
        layout.addWidget(self.tree, 1)
        self.empty = QLabel('Üres program')
        self.empty.setObjectName('mutedText')
        self.empty.setWordWrap(True)
        layout.addWidget(self.empty)
        self.rebuild()

    def selected_line(self) -> int | None:
        item = self.tree.currentItem()
        return item.data(0, Qt.ItemDataRole.UserRole) if item else None

    def selection_changed(self) -> None:
        selected = self.selected_line() is not None
        self.edit_button.setEnabled(selected)
        self.delete_button.setEnabled(selected)
        item = self.tree.currentItem()
        if item and item.data(1, Qt.ItemDataRole.UserRole):
            branch = item.data(1, Qt.ItemDataRole.UserRole)
            self.position.setCurrentIndex(self.position.findData(branch))

    def rebuild(self, select_line: int | None = None) -> None:
        self.tree.clear()
        font = self.tree.font()

        def append(nodes: list[Statement], parent: QTreeWidgetItem | QTreeWidget) -> None:
            for node in nodes:
                item = QTreeWidgetItem(parent, [str(node.line), statement_text(node)])
                item.setData(0, Qt.ItemDataRole.UserRole, node.line)
                item.setForeground(0, self.theme.color(.48))
                item.setForeground(1, QColor('#ffffff'))
                item.setToolTip(1, 'Dupla kattintás: paraméterek módosítása. A beszúrás helyét fent választhatod ki.')
                item.setFont(1, font)
                if node.kind in ('if', 'while'):
                    control_font = QFont(font)
                    control_font.setBold(True)
                    item.setFont(1, control_font)
                    append(node.body, item)
                    if not node.body:
                        slot = QTreeWidgetItem(item, ['', 'Üres törzs'])
                        slot.setData(0, Qt.ItemDataRole.UserRole, node.line)
                        slot.setData(1, Qt.ItemDataRole.UserRole, 'body')
                        slot.setForeground(1, self.theme.color(.48))
                if node.otherwise is not None:
                    branch = QTreeWidgetItem(item, [str(node.else_line), 'else'])
                    branch.setData(0, Qt.ItemDataRole.UserRole, node.line)
                    branch.setData(1, Qt.ItemDataRole.UserRole, 'else')
                    branch.setForeground(1, QColor('#ffffff'))
                    append(node.otherwise, branch)
                    if not node.otherwise:
                        slot = QTreeWidgetItem(branch, ['', 'Üres else ág'])
                        slot.setData(0, Qt.ItemDataRole.UserRole, node.line)
                        slot.setData(1, Qt.ItemDataRole.UserRole, 'else')
                        slot.setForeground(1, self.theme.color(.48))
                if node.line == select_line:
                    self.tree.setCurrentItem(item)
        append(self.document.program.statements, self.tree)
        self.tree.expandAll()
        self.empty.setVisible(not self.document.program.statements)
        self.selection_changed()

    def set_theme(self, theme: Theme) -> None:
        self.theme = theme
        def recolor(parent):
            for i in range(parent.childCount()):
                item = parent.child(i)
                item.setForeground(0, theme.color(.48))
                if item.text(1).startswith('Üres '):
                    item.setForeground(1, theme.color(.48))
                recolor(item)
        recolor(self.tree.invisibleRootItem())
        self.tree.viewport().update()

    def apply(self, operation) -> None:
        try:
            operation()
        except SyntaxIssue as exc:
            self.message.emit(str(exc))
            return
        self.rebuild()
        self.changed.emit()

    def add_dialog(self, kind: str) -> None:
        line, position = self.selected_line(), self.position.currentData()
        dialog = BlockDialog(kind, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result_node:
            self.apply(lambda: self.document.insert(dialog.result_node, line, position))

    def edit_dialog(self) -> None:
        line = self.selected_line()
        if line is None:
            return
        nodes, index = locate(self.document.program, line)
        node = nodes[index]
        kind = 'ifelse' if node.otherwise is not None else node.kind
        dialog = BlockDialog(kind, node, self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result_node:
            self.apply(lambda: self.document.update(line, dialog.result_node))

    def delete_selected(self) -> None:
        line = self.selected_line()
        if line is not None:
            self.apply(lambda: self.document.delete(line))

    def context_menu(self, point) -> None:
        item = self.tree.itemAt(point)
        if item:
            self.tree.setCurrentItem(item)
        menu = QMenu(self)
        if self.selected_line() is not None:
            menu.addAction('Paraméterek módosítása', self.edit_dialog)
            menu.addAction('Blokk és tartalmának törlése', self.delete_selected)
        for label, position in [('Beszúrás elé', 'before'), ('Beszúrás mögé', 'after'), ('Beszúrás a törzsbe', 'body'), ('Beszúrás az else ágba', 'else'), ('Beszúrás a program végére', 'end')]:
            group = menu.addMenu(label)
            for kind, name in KINDS:
                def insert(checked=False, k=kind, p=position):
                    self.position.setCurrentIndex(self.position.findData(p))
                    self.add_dialog(k)
                group.addAction(name, insert)
        menu.exec(self.tree.viewport().mapToGlobal(point))
