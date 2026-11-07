"""Megjelenítési beállítások, a program és a robot módosítása nélkül."""
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox, QColorDialog, QDialog, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QSlider, QVBoxLayout,
)

from gui.theme import Theme
from gui.value_choice import ChoiceCombo

PRESETS = [
    ('Fehér', '#ffffff'), ('Lila', '#a855f7'), ('Kék', '#3b82f6'),
    ('Cián', '#06b6d4'), ('Zöld', '#22c55e'), ('Sárga', '#eab308'),
    ('Narancs', '#f97316'), ('Piros', '#ef4444'), ('Rózsaszín', '#ec4899'),
]


def dialog_heading(layout, light, strong, close):
    row = QHBoxLayout()
    title = QLabel(f'{light} <span style="font-weight:300">//</span> <b>{strong}</b>')
    title.setObjectName('dialogTitle')
    row.addWidget(title, 1)
    button = QPushButton('×')
    button.setObjectName('closeButton')
    button.setAccessibleName('Bezárás')
    button.setFixedSize(32, 32)
    button.clicked.connect(close)
    row.addWidget(button)
    layout.addLayout(row)
    return button


class AppearanceDialog(QDialog):
    accent_changed = Signal(str)
    motion_changed = Signal(bool)
    fov_changed = Signal(int)
    quality_changed = Signal(str)

    def __init__(self, theme: Theme, reduced: bool, parent=None, *, fov=95, quality='normal'):
        super().__init__(parent)
        self.setWindowTitle('MineScript — megjelenés')
        self.setMinimumWidth(520)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        self.close_button = dialog_heading(layout, 'UI', 'MEGJELENÉS', self.close)
        layout.addWidget(QLabel('AKCENTUSSZÍN'))
        presets = QGridLayout()
        presets.setSpacing(6)
        self.presets = []
        for i, (name, color) in enumerate(PRESETS):
            button = QPushButton(name)
            button.setCheckable(True)
            button.setProperty('accentValue', color)
            button.clicked.connect(lambda _checked=False, selected=color: self.choose(selected))
            presets.addWidget(button, i // 3, i % 3)
            self.presets.append(button)
        layout.addLayout(presets)
        row = QHBoxLayout()
        self.value = QLineEdit(theme.raw)
        self.value.setAccessibleName('Egyéni akcentusszín, hexadecimális kód')
        self.value.setMaxLength(7)
        self.value.setPlaceholderText('#RRGGBB')
        self.value.editingFinished.connect(self.commit_color)
        row.addWidget(self.value, 1)
        picker = QPushButton('Színválasztó')
        picker.clicked.connect(self.pick_color)
        row.addWidget(picker)
        layout.addLayout(row)
        self.error = QLabel()
        self.error.setObjectName('errorText')
        self.error.hide()
        layout.addWidget(self.error)
        self.preview = QPushButton('KIJELÖLT ELEM')
        self.preview.setObjectName('accentPreview')
        self.preview.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(self.preview)
        camera_row = QHBoxLayout()
        camera_row.addWidget(QLabel('Látómező (FOV)'), 1)
        self.fov = QSlider(Qt.Orientation.Horizontal)
        self.fov.setObjectName('fovSlider')
        self.fov.setRange(70, 110)
        self.fov.setFixedWidth(160)
        self.fov.setAccessibleName('Látómező fokban')
        self.fov.setValue(fov)
        self.fov_value = QLabel(f'{fov}°')
        self.fov_value.setFixedWidth(44)
        self.fov_value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.fov.valueChanged.connect(lambda degrees: self.fov_value.setText(f'{degrees}°'))
        self.fov.valueChanged.connect(self.fov_changed)
        camera_row.addWidget(self.fov)
        camera_row.addWidget(self.fov_value)
        layout.addLayout(camera_row)
        quality_row = QHBoxLayout()
        quality_row.addWidget(QLabel('Grafika'), 1)
        self.quality = ChoiceCombo()
        self.quality.setAccessibleName('Grafikai részletesség')
        self.quality.addItem('Normál', 'normal')
        self.quality.addItem('Kímélő', 'economy')
        self.quality.setToolTip('Kímélő módban kisebb a kamerakép részletessége és ritkább a frissítés. Az üveghatás megmarad.')
        self.sync_quality(quality)
        self.quality.currentIndexChanged.connect(lambda: self.quality_changed.emit(self.quality.currentData()))
        quality_row.addWidget(self.quality)
        layout.addLayout(quality_row)
        self.motion = QCheckBox('Kameramozgás csökkentése')
        self.motion.setChecked(reduced)
        self.motion.toggled.connect(self.motion_changed)
        layout.addWidget(self.motion)
        self.sync(theme.raw)

    def set_ui_scale(self, scale):
        self.setMinimumWidth(round(520 * scale))
        self.layout().setContentsMargins(*(round(24 * scale) for _ in range(4)))
        self.layout().setSpacing(round(20 * scale))
        self.close_button.setFixedSize(round(32 * scale), round(32 * scale))
        self.fov.setFixedWidth(round(160 * scale))
        self.fov_value.setFixedWidth(round(44 * scale))
        self.adjustSize()

    def sync(self, raw):
        self.value.setText(raw.upper())
        for button in self.presets:
            button.setChecked(button.property('accentValue') == raw.lower())

    def sync_fov(self, degrees):
        blocked = self.fov.blockSignals(True)
        self.fov.setValue(degrees)
        self.fov.blockSignals(blocked)
        self.fov_value.setText(f'{self.fov.value()}°')

    def sync_quality(self, quality):
        blocked = self.quality.blockSignals(True)
        self.quality.setCurrentIndex(max(0, self.quality.findData(quality)))
        self.quality.blockSignals(blocked)

    def choose(self, raw):
        self.error.hide()
        self.sync(raw)
        self.accent_changed.emit(raw)

    def commit_color(self):
        import re
        raw = self.value.text().strip()
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', raw):
            self.error.setText('A szín formátuma #RRGGBB legyen.')
            self.error.show()
            return
        self.choose(raw.lower())

    def pick_color(self):
        color = QColorDialog.getColor(QColor(self.value.text()), self, 'Akcentusszín',
                                     QColorDialog.ColorDialogOption.DontUseNativeDialog)
        if color.isValid():
            self.choose(color.name())
