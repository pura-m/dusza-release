"""Passzív, felül középre horgonyzott értesítések a natív munkafelületen."""
from dataclasses import dataclass
from time import monotonic

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QTextLayout, QTextOption
from PySide6.QtWidgets import QWidget

from gui.theme import Theme


TITLES = {'info': 'INFORMÁCIÓ', 'success': 'SIKERES MŰVELET', 'warning': 'FIGYELMEZTETÉS',
          'error': 'HIBA', 'system': 'RENDSZER'}


@dataclass
class Notice:
    text: str
    kind: str
    title: str
    duration: float
    count: int = 1
    started: float = 0
    expires: float = 0

    def begin(self, now):
        self.started = now
        self.expires = now + self.duration


class NotificationCenter(QWidget):
    MAX_VISIBLE = 3
    MAX_PENDING = 12

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName('notifications')
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.theme = Theme()
        self.ui_scale = 1.
        self.reduced_motion = False
        self.visible: list[Notice] = []
        self.pending: list[Notice] = []
        self.cards = []
        self.clock = monotonic
        self.timer = QTimer(self)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self.tick)
        self.hide()

    def post(self, text, kind='info', *, title=None, duration=None):
        kind = kind if kind in TITLES else 'info'
        title = title or TITLES[kind]
        now = self.clock()
        for notice in self.visible + self.pending:
            if (notice.text, notice.kind, notice.title) == (text, kind, title):
                notice.count += 1
                notice.expires = now + notice.duration
                self.update(self.card_bounds().toAlignedRect())
                self.update_accessibility()
                return notice
        notice = Notice(str(text), kind, title, duration or (8. if kind in ('error', 'warning') else 5.))
        if len(self.visible) >= self.MAX_VISIBLE and kind == 'error':
            # A hiba azonnal látható; az átmenetileg kiszorított üzenet később sorra kerül.
            displaced = next((item for item in self.visible if item.kind != 'error'), self.visible[0])
            self.visible.remove(displaced)
            self.pending.insert(0, displaced)
            self.pending = self.pending[:self.MAX_PENDING]
        if len(self.visible) < self.MAX_VISIBLE:
            notice.begin(now)
            self.visible.append(notice)
        else:
            self.pending.append(notice)
        self.pending = self.pending[-self.MAX_PENDING:]
        self.reflow()
        self.show()
        self.raise_()
        self.timer.start()
        return notice

    def clear(self):
        self.visible.clear()
        self.pending.clear()
        self.cards.clear()
        self.timer.stop()
        self.hide()
        self.update_accessibility()

    def tick(self):
        now = self.clock()
        fade = .12 if self.reduced_motion else .16
        remaining = [notice for notice in self.visible if now < notice.expires + fade]
        changed = len(remaining) != len(self.visible)
        self.visible = remaining
        while self.pending and len(self.visible) < self.MAX_VISIBLE:
            notice = self.pending.pop(0)
            notice.begin(now)
            self.visible.append(notice)
            changed = True
        if not self.visible:
            self.clear()
        elif changed:
            self.reflow()
        self.update(self.card_bounds().toAlignedRect())

    def configure(self, theme, scale, reduced_motion):
        self.theme, self.ui_scale, self.reduced_motion = theme, scale, reduced_motion
        self.reflow()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reflow()

    def update_accessibility(self):
        self.setAccessibleName('\n'.join(f'{n.title}: {n.text}' + (f' ×{n.count}' if n.count > 1 else '')
                                         for n in self.visible))

    def body_layout(self, text, width):
        text = text.replace('\r', '').replace('\n', '\u2028')
        for attempt in range(2):
            layout = QTextLayout(text, self.body_font)
            option = QTextOption()
            option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
            layout.setTextOption(option)
            layout.beginLayout()
            height, last = 0, None
            for _ in range(3):
                line = layout.createLine()
                if not line.isValid():
                    break
                line.setLineWidth(width)
                line.setPosition(QPointF(0, height))
                height += line.height()
                last = line
            layout.endLayout()
            if attempt == 0 and last and last.textStart() + last.textLength() < len(text):
                start = last.textStart()
                tail = text[start:].replace('\u2028', ' ')
                text = text[:start] + QFontMetrics(self.body_font).elidedText(tail, Qt.TextElideMode.ElideRight, int(width))
            else:
                break
        return layout, height

    def reflow(self):
        old_bounds = self.card_bounds()
        scale = self.ui_scale
        width = min(480 * scale, self.width() - 32 * scale)
        # A felső középső horgony a fejléc alatti sávban marad, a panelmozgatástól függetlenül.
        top = max(24 * scale, self.height() * .03) + 90 * scale
        text_width = max(1, width - 76 * scale)
        self.title_font = QFont('Montserrat')
        self.title_font.setPixelSize(round(12 * scale))
        self.title_font.setWeight(QFont.Weight.ExtraBold)
        self.body_font = QFont('Montserrat')
        self.body_font.setPixelSize(round(14 * scale))
        self.body_font.setWeight(QFont.Weight.Medium)
        self.cards = []
        # Legfeljebb három sor kártyánként; hosszú szavak és fájlutak is törhetők.
        for notice in self.visible:
            layout, height = self.body_layout(notice.text, text_width)
            card_height = 42 * scale + height
            rect = QRectF((self.width() - width) / 2, top, width, card_height)
            self.cards.append((notice, rect, layout))
            top += card_height + 8 * scale
        self.update_accessibility()
        self.update(old_bounds.united(self.card_bounds()).toAlignedRect())

    def card_bounds(self):
        bounds = QRectF()
        for _, rect, _ in self.cards:
            bounds = bounds.united(rect.adjusted(0, -16 * self.ui_scale, 0, 0))
        return bounds

    @staticmethod
    def draw_icon(painter, kind, origin, scale):
        painter.save()
        painter.translate(origin)
        painter.scale(scale, scale)
        painter.setPen(QPen(painter.pen().color(), 1.6, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        if kind == 'warning':
            path = QPainterPath(QPointF(10, 1))
            path.lineTo(20, 19)
            path.lineTo(0, 19)
            path.closeSubpath()
            painter.drawPath(path)
            painter.drawLine(QPointF(10, 7), QPointF(10, 12))
            painter.drawPoint(QPointF(10, 16))
        elif kind == 'system':
            path = QPainterPath(QPointF(10, 1))
            for x, y in [(18, 4), (17, 13), (10, 20), (3, 13), (2, 4)]:
                path.lineTo(x, y)
            path.closeSubpath()
            painter.drawPath(path)
        else:
            painter.drawEllipse(QRectF(1, 1, 18, 18))
            if kind == 'success':
                painter.drawLine(QPointF(5, 10), QPointF(9, 14))
                painter.drawLine(QPointF(9, 14), QPointF(15, 7))
            elif kind == 'error':
                painter.drawLine(QPointF(6, 6), QPointF(14, 14))
                painter.drawLine(QPointF(14, 6), QPointF(6, 14))
            else:
                painter.drawPoint(QPointF(10, 6))
                painter.drawLine(QPointF(10, 10), QPointF(10, 15))
        painter.restore()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale, now = self.ui_scale, self.clock()
        for notice, target, layout in self.cards:
            entry = .12 if self.reduced_motion else .32
            fade = .12 if self.reduced_motion else .16
            progress = min(1., max(0., (now - notice.started) / entry))
            opacity = min(progress, max(0., 1 - (now - notice.expires) / fade))
            rect = QRectF(target)
            if not self.reduced_motion:
                rect.translate(0, -16 * scale * (1 - progress) ** 4)
            painter.save()
            painter.setOpacity(opacity)
            painter.fillRect(rect, QColor(10, 10, 10, 235 if notice.kind == 'error' else 215))
            painter.fillRect(QRectF(rect.x(), rect.y(), 3 * scale, rect.height()),
                             self.theme.color(1 if notice.kind in ('warning', 'error') else .65))
            painter.setPen(self.theme.color())
            self.draw_icon(painter, notice.kind, rect.topLeft() + QPointF(18 * scale, 17 * scale), scale)
            painter.setFont(self.title_font)
            title_rect = rect.adjusted(52 * scale, 13 * scale, -16 * scale, 0)
            title_rect.setHeight(17 * scale)
            painter.drawText(title_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, notice.title)
            if notice.count > 1:
                painter.drawText(title_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f'×{notice.count}')
            painter.setPen(self.theme.color(.78))
            layout.draw(painter, rect.topLeft() + QPointF(52 * scale, 33 * scale))
            remaining = max(0., min(1., (notice.expires - now) / notice.duration))
            painter.fillRect(QRectF(rect.left(), rect.bottom() - 2 * scale, rect.width() * remaining, 2 * scale),
                             self.theme.color(.65))
            painter.restore()
