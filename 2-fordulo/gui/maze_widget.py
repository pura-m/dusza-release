from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import QSizePolicy, QWidget

from core.robot import Robot
from core.mining import BLOCKED_TILES
from gui.theme import Theme


class MazeWidget(QWidget):
    def __init__(self, robot: Robot, parent=None) -> None:
        super().__init__(parent)
        self.robot = robot
        self.theme = Theme()
        self.robot_icon = QPixmap(str(Path(__file__).parent / 'assets/robot.png'))
        self.hide_unknown = False
        self.compact = False
        self.ui_scale = 1.
        self.setMinimumSize(260, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName('Bánya térképe és robot')

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        robot = self.robot
        unit = self.ui_scale
        rows, cols = robot.maze.rows, robot.maze.cols
        margin_x, margin_y = (v * self.ui_scale for v in ((16, 16) if self.compact else (36, 32)))
        cell = min((self.width() - margin_x) / cols, (self.height() - margin_y) / rows, 82 * self.ui_scale)
        origin_x = (self.width() - cell * cols) / 2 + (0 if self.compact else 10 * unit)
        origin_y = (self.height() - cell * rows) / 2 + (0 if self.compact else 10 * unit)
        font = QFont('Montserrat')
        font.setPixelSize(round((10 if cell < 20 * self.ui_scale else 12) * self.ui_scale))
        painter.setFont(font)
        painter.setPen(self.theme.color(.48))
        if not self.compact:
            for col in range(cols):
                if cell >= 16 or col in (0, cols - 1):
                    painter.drawText(QRectF(origin_x + col * cell - 8 * unit, origin_y - 22 * unit, cell + 16 * unit, 18 * unit), Qt.AlignmentFlag.AlignCenter, str(col + 1))
        for row in range(rows):
            if not self.compact and (cell >= 16 or row in (0, rows - 1)):
                painter.setPen(self.theme.color(.48))
                painter.drawText(QRectF(origin_x - 28 * unit, origin_y + row * cell, 22 * unit, cell), Qt.AlignmentFlag.AlignCenter, str(row + 1))
            for col in range(cols):
                known = (row, col) in robot.discovered
                gap = min(2 * unit, cell * .05)
                rect = QRectF(origin_x + col * cell + gap, origin_y + row * cell + gap, cell - 2 * gap, cell - 2 * gap)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor('#303030' if known else '#1d1d1d'))
                painter.drawRect(rect)
                tile = robot.cells[row][col]
                center = rect.center()
                if self.hide_unknown and not known:
                    painter.setPen(self.theme.color(.48))
                    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, '?')
                elif tile in BLOCKED_TILES:
                    inset = max(1, cell * .12)
                    color = {'#': '#777777', 'r': '#ac815b', 'g': '#d2a738'}[tile]
                    painter.setBrush(QColor(color).darker(100 if known else 170))
                    painter.drawRect(rect.adjusted(inset, inset, -inset, -inset))
                    painter.setPen(QPen(QColor('#555555' if known else '#2c2c2c'), 1.5))
                    painter.drawLine(QPointF(rect.left() + inset, center.y()), QPointF(rect.right() - inset, center.y()))
                    if tile != '#' and cell >= 18 * unit:
                        painter.setPen(QColor('#ffffff'))
                        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, tile)
                elif tile == '@':
                    radius = cell * .18
                    painter.setBrush(QColor('#f2b33d' if known else '#826638'))
                    painter.drawPolygon(QPolygonF([QPointF(center.x(), center.y() - radius), QPointF(center.x() + radius, center.y()), QPointF(center.x(), center.y() + radius), QPointF(center.x() - radius, center.y())]))
                elif known and (row, col) != (robot.row, robot.col):
                    painter.setBrush(QColor('#666666'))
                    painter.drawEllipse(center, 2 * unit, 2 * unit)
                if robot.maze.rules and (row, col) == (robot.maze.start_row, robot.maze.start_col):
                    painter.setPen(QPen(QColor('#76c8ff'), max(2, cell * .06)))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRect(rect.adjusted(cell * .08, cell * .08, -cell * .08, -cell * .08))
                if (row, col) in robot.supports:
                    painter.setPen(QPen(QColor('#4de0bf'), max(2, cell * .06)))
                    painter.drawLine(QPointF(rect.left() + cell * .15, rect.top() + cell * .18),
                                     QPointF(rect.right() - cell * .15, rect.top() + cell * .18))
                    painter.drawLine(QPointF(center.x(), rect.top() + cell * .18),
                                     QPointF(center.x(), rect.bottom() - cell * .15))
        center = QPointF(origin_x + (robot.col + .5) * cell, origin_y + (robot.row + .5) * cell)
        painter.save()
        painter.translate(center)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#494949'))
        radius = cell * .43
        painter.drawEllipse(QPointF(0, 0), radius, radius)
        if not self.robot_icon.isNull():
            # A karakter állva marad; csak a külön irányjelző fordul el.
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            size = self.robot_icon.size()
            scale = cell * .78 / max(size.width(), size.height())
            width, height = size.width() * scale, size.height() * scale
            painter.drawPixmap(QRectF(-width / 2, -height / 2, width, height),
                               self.robot_icon, QRectF(self.robot_icon.rect()))
        painter.rotate(-90 * robot.direction)
        painter.setPen(QPen(QColor('#111111'), max(.6, cell * .018)))
        painter.setBrush(self.theme.color())
        painter.drawPolygon(QPolygonF([
            QPointF(0, -cell * .49), QPointF(cell * .12, -cell * .28),
            QPointF(-cell * .12, -cell * .28),
        ]))
        painter.restore()
