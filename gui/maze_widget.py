from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QSizePolicy, QWidget

from core.robot import Robot


class MazeWidget(QWidget):
    def __init__(self, robot: Robot, parent=None) -> None:
        super().__init__(parent)
        self.robot = robot
        self.hide_unknown = False
        self.setMinimumSize(260, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName('Bánya térképe és robot')

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor('#111111'))
        robot = self.robot
        rows, cols = robot.maze.rows, robot.maze.cols
        cell = min((self.width() - 52) / cols, (self.height() - 52) / rows, 82)
        origin_x = (self.width() - cell * cols) / 2
        origin_y = (self.height() - cell * rows) / 2 + 8
        painter.setFont(QFont('Segoe UI', 9))
        painter.setPen(QColor('#949494'))
        for col in range(cols):
            painter.drawText(QRectF(origin_x + col * cell, origin_y - 24, cell, 20), Qt.AlignmentFlag.AlignCenter, str(col + 1))
        for row in range(rows):
            painter.drawText(QRectF(origin_x - 28, origin_y + row * cell, 22, cell), Qt.AlignmentFlag.AlignCenter, str(row + 1))
            for col in range(cols):
                known = (row, col) in robot.discovered
                rect = QRectF(origin_x + col * cell + 2, origin_y + row * cell + 2, cell - 4, cell - 4)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor('#303030' if known else '#1d1d1d'))
                painter.drawRoundedRect(rect, 4, 4)
                tile = robot.cells[row][col]
                center = rect.center()
                if self.hide_unknown and not known:
                    painter.setPen(QColor('#949494'))
                    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, '?')
                elif tile == '#':
                    inset = max(3, cell * .12)
                    painter.setBrush(QColor('#777777' if known else '#414141'))
                    painter.drawRoundedRect(rect.adjusted(inset, inset, -inset, -inset), 2, 2)
                    painter.setPen(QPen(QColor('#555555' if known else '#2c2c2c'), 1.5))
                    painter.drawLine(QPointF(rect.left() + inset, center.y()), QPointF(rect.right() - inset, center.y()))
                elif tile == '@':
                    radius = cell * .18
                    painter.setBrush(QColor('#f2b33d' if known else '#826638'))
                    painter.drawPolygon(QPolygonF([QPointF(center.x(), center.y() - radius), QPointF(center.x() + radius, center.y()), QPointF(center.x(), center.y() + radius), QPointF(center.x() - radius, center.y())]))
                elif known and (row, col) != (robot.row, robot.col):
                    painter.setBrush(QColor('#666666'))
                    painter.drawEllipse(center, 2, 2)
                if not known and not self.hide_unknown:
                    painter.setPen(QPen(QColor('#363636'), 1, Qt.PenStyle.DotLine))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRoundedRect(rect, 4, 4)
        center = QPointF(origin_x + (robot.col + .5) * cell, origin_y + (robot.row + .5) * cell)
        painter.save()
        painter.translate(center)
        painter.rotate(-90 * robot.direction)
        radius = cell * .31
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#f2b33d'))
        painter.drawEllipse(QPointF(0, 0), radius, radius)
        painter.setBrush(QColor('#151515'))
        painter.drawPolygon(QPolygonF([QPointF(0, -radius * .65), QPointF(radius * .48, radius * .38), QPointF(0, radius * .12), QPointF(-radius * .48, radius * .38)]))
        painter.restore()
