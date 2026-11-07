"""Egérrel és számszerű értékekkel használható, visszavonható csákánybeállító."""
from dataclasses import asdict, replace
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, QIODevice, QSaveFile, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QSlider, QSplitter, QVBoxLayout, QWidget,
)

from gui.appearance import dialog_heading
from gui.pickaxe import LIMITS, SETTINGS_KEY, PickaxeProfile, renderer


class PickaxePreview(QWidget):
    adjusted = Signal(dict)

    def __init__(self, camera, parent=None):
        super().__init__(parent)
        self.camera = camera
        self.aspect = camera.width() / max(1, camera.height())
        self.profile, self.image = camera.pickaxe_profile, camera.pickaxe
        self.background = None
        self.drag = None
        self.setMinimumSize(300, 200)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName('Csákány élő előnézete')
        self.setToolTip('Bal egérgomb: mozgatás. Jobb egérgomb: térbeli forgatás. Görgő: méret.')
        self.refresh_background()

    def refresh_background(self):
        self.background = self.camera.render_world(560, round(560 / self.aspect), include_pickaxe=False)
        self.update()

    def viewport_rect(self):
        width = min(self.width(), self.height() * self.aspect)
        height = width / self.aspect
        return QRectF((self.width() - width) / 2, (self.height() - height) / 2, width, height)

    def set_preview(self, profile, image):
        self.profile, self.image = profile, image
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), '#0b0b0b')
        viewport = self.viewport_rect()
        painter.setClipRect(viewport)
        painter.translate(viewport.topLeft())
        area = QRectF(0, 0, viewport.width(), viewport.height())
        painter.drawImage(area, self.background)
        painter.drawImage(self.profile.rectangle(area.width(), area.height()), self.image)
        self.camera.paint_shade(painter, area)
        painter.setPen(QPen(self.camera.theme.color(.55), 1))
        x, y = area.width() / 2, area.height() * .46
        painter.drawLine(QPointF(x - 6, y), QPointF(x + 6, y))
        painter.drawLine(QPointF(x, y - 6), QPointF(x, y + 6))

    def mousePressEvent(self, event):
        if event.button() in (Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton) and self.viewport_rect().contains(event.position()):
            self.drag = event.button(), event.position(), self.profile
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.setFocus()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag:
            button, start, original = self.drag
            delta, viewport = event.position() - start, self.viewport_rect()
            if button == Qt.MouseButton.LeftButton:
                self.adjusted.emit({'x': original.x + delta.x() * 100 / viewport.width(),
                                    'y': original.y + delta.y() * 100 / viewport.height()})
            else:
                self.adjusted.emit({'yaw': original.yaw + delta.x() * .5,
                                    'pitch': original.pitch + delta.y() * .5})
            event.accept()

    def mouseReleaseEvent(self, event):
        if self.drag:
            self.mouseMoveEvent(event)
            self.drag = None
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            event.accept()

    def wheelEvent(self, event):
        if self.viewport_rect().contains(event.position()):
            self.adjusted.emit({'scale': self.profile.scale + event.angleDelta().y() / 120 * 5})
            event.accept()


class PickaxeEditor(QDialog):
    def __init__(self, camera, settings, theme, parent=None):
        super().__init__(parent)
        self.setWindowTitle('MineScript — csákánybeállító')
        self.camera, self.settings = camera, settings
        self.original_profile, self.original_image = camera.pickaxe_profile, camera.pickaxe
        self.profile, self.image = self.original_profile, self.original_image
        self.rendered_angles = self.profile.angles
        self.render_timer = QTimer(self)
        self.render_timer.setSingleShot(True)
        self.render_timer.setInterval(60)
        self.render_timer.timeout.connect(self.render_preview)
        area = self.screen().availableGeometry()
        scale = min(getattr(parent, 'ui_scale', 1.), max(1., min(area.width() / 1100, area.height() / 760)))
        self.setStyleSheet(theme.stylesheet(scale))
        self.setMinimumSize(820, 480)
        self.resize(min(round(1120 * scale), round(area.width() * .94)),
                    min(round(700 * scale), round(area.height() * .90)))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(*(round(20 * scale) for _ in range(4)))
        layout.setSpacing(round(14 * scale))
        dialog_heading(layout, 'CSÁKÁNY', 'BEÁLLÍTÁS', self.reject)
        hint = QLabel('Bal egérgomb: mozgatás · Jobb egérgomb: forgatás · Görgő: méret')
        hint.setWordWrap(True)
        layout.addWidget(hint)
        split = QSplitter()
        self.preview = PickaxePreview(camera)
        self.preview.adjusted.connect(self.adjust)
        split.addWidget(self.preview)
        controls = QWidget()
        form = QVBoxLayout(controls)
        form.setContentsMargins(12, 0, 4, 0)
        form.setSpacing(round(6 * scale))
        self.values, self.sliders = {}, {}
        for name, label in [('x', 'Vízszintes helyzet'), ('y', 'Függőleges helyzet'), ('scale', 'Méret'),
                            ('yaw', 'Oldalfordítás'), ('pitch', 'Előre / hátra billentés'), ('roll', 'Dőlés')]:
            row = QHBoxLayout()
            row.addWidget(QLabel(label), 1)
            spin = QDoubleSpinBox()
            spin.setDecimals(1)
            spin.setRange(*LIMITS[name])
            spin.setSingleStep(.5 if name in ('x', 'y') else 1.)
            spin.setSuffix(' %' if name in ('x', 'y', 'scale') else '°')
            spin.setAccessibleName(label)
            spin.setMinimumWidth(round(96 * scale))
            row.addWidget(spin)
            form.addLayout(row)
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setObjectName('pickaxeSlider')
            slider.setRange(*(round(v * 10) for v in LIMITS[name]))
            slider.setAccessibleName(label + ' csúszka')
            slider.valueChanged.connect(lambda value, key=name: self.adjust({key: value / 10}))
            spin.valueChanged.connect(lambda value, key=name: self.adjust({key: value}))
            self.values[name], self.sliders[name] = spin, slider
            form.addWidget(slider)
        self.aspect = QComboBox()
        for label, value in [('Jelenlegi ablak', self.preview.aspect), ('16:9', 16 / 9), ('16:10', 1.6), ('21:9', 21 / 9)]:
            self.aspect.addItem(label, value)
        self.aspect.setAccessibleName('Előnézet képaránya')
        self.aspect.currentIndexChanged.connect(self.change_aspect)
        form.addWidget(QLabel('Előnézet képaránya'))
        form.addWidget(self.aspect)
        import_button = QPushButton('Profil betöltése…')
        import_button.clicked.connect(self.import_dialog)
        export_button = QPushButton('Profil exportálása…')
        export_button.clicked.connect(self.export_dialog)
        form.addWidget(import_button)
        form.addWidget(export_button)
        form.addStretch(1)
        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(round(310 * scale))
        scroll.setWidget(controls)
        split.addWidget(scroll)
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 0)
        split.setSizes([round(700 * scale), round(330 * scale)])
        layout.addWidget(split, 1)
        self.message = QLabel()
        self.message.setWordWrap(True)
        self.message.setTextFormat(Qt.TextFormat.PlainText)
        self.message.setObjectName('errorText')
        self.message.hide()
        layout.addWidget(self.message)
        buttons = QHBoxLayout()
        self.reset_button = QPushButton('Alaphelyzet')
        self.reset_button.clicked.connect(lambda: self.set_profile(PickaxeProfile()))
        buttons.addWidget(self.reset_button)
        buttons.addStretch(1)
        cancel = QPushButton('Mégse')
        cancel.clicked.connect(self.reject)
        self.save_button = QPushButton('Alkalmazás és mentés')
        self.save_button.clicked.connect(self.accept)
        self.save_button.setDefault(True)
        buttons.addWidget(cancel)
        buttons.addWidget(self.save_button)
        layout.addLayout(buttons)
        self.sync_controls()

    def change_aspect(self):
        self.preview.aspect = self.aspect.currentData()
        self.preview.refresh_background()

    def sync_controls(self):
        for key, value in asdict(self.profile).items():
            for widget, number in ((self.values[key], value), (self.sliders[key], round(value * 10))):
                blocked = widget.blockSignals(True)
                widget.setValue(number)
                widget.blockSignals(blocked)

    def adjust(self, values):
        values = {key: round(max(LIMITS[key][0], min(LIMITS[key][1], value)), 1) for key, value in values.items()}
        self.set_profile(replace(self.profile, **values))

    def set_profile(self, profile):
        self.profile = profile
        self.sync_controls()
        self.message.hide()
        if self.profile.angles != self.rendered_angles and not self.render_timer.isActive():
            self.render_timer.start()
        self.publish_preview()

    def publish_preview(self):
        self.preview.set_preview(self.profile, self.image)
        self.camera.set_pickaxe(self.profile, self.image)

    def render_preview(self):
        self.render_timer.stop()
        try:
            self.image = renderer().image(self.profile)
        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            self.show_error(f'Az előnézet nem készíthető el: {exc}')
            return False
        self.rendered_angles = self.profile.angles
        self.publish_preview()
        return True

    def show_error(self, text):
        self.message.setText(text)
        self.message.show()

    def import_profile(self, path):
        try:
            if Path(path).stat().st_size > 16384:
                raise ValueError('A profilfájl túl nagy.')
            profile = PickaxeProfile.from_json(Path(path).read_text(encoding='utf-8-sig'))
        except (OSError, UnicodeError, ValueError) as exc:
            self.show_error(str(exc))
            return False
        self.set_profile(profile)
        return self.render_preview()

    def export_profile(self, path):
        file = QSaveFile(str(path))
        data = self.profile.to_json().encode('utf-8')
        if not file.open(QIODevice.OpenModeFlag.WriteOnly):
            self.show_error('A profil nem menthető: ' + file.errorString())
            return False
        if file.write(data) != len(data) or not file.commit():
            self.show_error('A profil nem menthető: ' + file.errorString())
            return False
        self.message.hide()
        return True

    def import_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Csákányprofil betöltése', '', 'Csákányprofil (*.json)')
        if path:
            self.import_profile(path)

    def export_dialog(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Csákányprofil exportálása', 'csakany.json', 'Csákányprofil (*.json)')
        if path:
            self.export_profile(path)

    def accept(self):
        if not self.render_preview():
            return
        previous = self.settings.value(SETTINGS_KEY)
        self.settings.setValue(SETTINGS_KEY, self.profile.to_json())
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            if previous is None:
                self.settings.remove(SETTINGS_KEY)
            else:
                self.settings.setValue(SETTINGS_KEY, previous)
            self.show_error('A beállítás nem menthető. Exportáld a profilt egy írható mappába.')
            return
        super().accept()

    def done(self, result):
        self.render_timer.stop()
        if result != QDialog.DialogCode.Accepted:
            self.camera.set_pickaxe(self.original_profile, self.original_image)
        super().done(result)
