"""Mozgatható, méretezhető panelek ugyanazon natív munkafelületen."""
from PySide6.QtCore import QEvent, QRect, QRectF, Qt, Signal
from PySide6.QtGui import QPainter, QPalette, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QToolButton, QVBoxLayout, QWidget
from gui.glass import paint_glass_finish


class ResizeHandle(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedSize(16, 16)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        self.setToolTip('Panel méretezése')
        self.setAccessibleName('Panel méretezése')

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.scale(self.width() / 16, self.height() / 16)
        color = self.palette().color(QPalette.ColorRole.WindowText)
        color.setAlpha(130)
        painter.setPen(QPen(color, 1))
        painter.drawLine(5, 13, 13, 5)
        painter.drawLine(10, 13, 13, 10)


class WorkspacePanel(QFrame):
    geometry_edited = Signal()
    hide_requested = Signal()
    activated = Signal()

    def __init__(self, name, parent, title=None, *, right=False, glass=True):
        super().__init__(parent)
        self.setObjectName(name)
        self.glass = glass
        self._gesture = None
        self.content_layout = None
        if title is not None:
            self.setProperty('panel', 'right' if right else 'left')
            self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
            self.content_layout = QVBoxLayout(self)
            self.content_layout.setContentsMargins(16, 10, 16, 18)
            self.content_layout.setSpacing(8)
            self.title_bar = QWidget(self)
            row = QHBoxLayout(self.title_bar)
            row.setContentsMargins(0, 0, 0, 0)
            self.title = QLabel(title)
            self.title.setObjectName('sectionTitle')
            row.addWidget(self.title, 1)
            self.close_button = QToolButton()
            self.close_button.setObjectName('panelClose')
            self.close_button.setText('×')
            self.close_button.setFixedSize(22, 22)
            self.close_button.setToolTip('Panel elrejtése')
            self.close_button.setAccessibleName(f'{title}: panel elrejtése')
            self.close_button.clicked.connect(self.hide_requested)
            row.addWidget(self.close_button)
            self.content_layout.addWidget(self.title_bar)
            self.add_drag_handle(self.title_bar)
            self.add_drag_handle(self.title)
        self.resize_handle = ResizeHandle(self)
        self.resize_handle.installEventFilter(self)

    def add_drag_handle(self, widget):
        widget.setCursor(Qt.CursorShape.SizeAllCursor)
        widget.setToolTip('Húzd a panel áthelyezéséhez')
        widget.installEventFilter(self)

    def set_ui_scale(self, scale):
        self.resize_handle.setFixedSize(round(16 * scale), round(16 * scale))
        if self.content_layout is not None:
            self.content_layout.setContentsMargins(*(round(v * scale) for v in (12, 8, 12, 12)))
            self.content_layout.setSpacing(round(6 * scale))
            self.close_button.setFixedSize(round(22 * scale), round(22 * scale))
        self.place_resize_handle()

    def place_resize_handle(self):
        self.resize_handle.move(self.width() - self.resize_handle.width() - 2,
                                self.height() - self.resize_handle.height() - 2)
        self.resize_handle.raise_()

    def bounded_geometry(self, rect):
        bounds = self.parentWidget().rect().adjusted(8, 8, -8, -8)
        minimum = self.minimumSize().expandedTo(self.minimumSizeHint())
        width = min(bounds.width(), max(minimum.width(), rect.width()))
        height = min(bounds.height(), max(minimum.height(), rect.height()))
        x = max(bounds.left(), min(rect.x(), bounds.right() - width + 1))
        y = max(bounds.top(), min(rect.y(), bounds.bottom() - height + 1))
        return QRect(x, y, width, height)

    def eventFilter(self, watched, event):
        kind = event.type()
        if kind == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
            self.activated.emit()
            self._gesture = (watched, event.globalPosition().toPoint(), self.geometry())
            watched.grabMouse()
            return True
        if self._gesture and kind in (QEvent.Type.MouseMove, QEvent.Type.MouseButtonRelease):
            handle, start, original = self._gesture
            delta = event.globalPosition().toPoint() - start
            rect = QRect(original)
            if handle is self.resize_handle:
                bounds = self.parentWidget().rect().adjusted(8, 8, -8, -8)
                minimum = self.minimumSize().expandedTo(self.minimumSizeHint())
                rect.setWidth(min(bounds.right() - rect.x() + 1, max(minimum.width(), original.width() + delta.x())))
                rect.setHeight(min(bounds.bottom() - rect.y() + 1, max(minimum.height(), original.height() + delta.y())))
            else:
                rect.translate(delta)
            self.setGeometry(self.bounded_geometry(rect))
            if kind == QEvent.Type.MouseButtonRelease:
                handle.releaseMouse()
                self._gesture = None
                if self.geometry() != original:
                    self.geometry_edited.emit()
            return True
        return super().eventFilter(watched, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.place_resize_handle()

    def moveEvent(self, event):
        super().moveEvent(event)
        self.update()

    def paintEvent(self, event):
        if not self.glass:
            super().paintEvent(event)
            return
        painter = QPainter(self)
        workspace = self.parentWidget()
        if workspace.immersive:
            image = workspace.camera.glass_frame()
            sx, sy = image.width() / max(1, workspace.width()), image.height() / max(1, workspace.height())
            source = QRectF(self.x() * sx, self.y() * sy, self.width() * sx, self.height() * sy)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.drawImage(QRectF(self.rect()), image, source)
        paint_glass_finish(painter, QRectF(self.rect()))
        painter.end()
        super().paintEvent(event)
