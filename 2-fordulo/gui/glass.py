"""Natív háttérelmosás: kizárólag a kamerakép, soha nem a panel tartalma."""
from math import ceil

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QGraphicsBlurEffect, QGraphicsScene


def blur_image(source: QImage, radius: float) -> QImage:
    # Szélső pixelek nyújtása: az elmosás nem kever átlátszó/fekete peremet a képbe.
    padding = max(8, ceil(radius * 6))
    width, height = source.width(), source.height()
    padded = QImage(width + 2 * padding, height + 2 * padding, QImage.Format.Format_RGB32)
    painter = QPainter(padded)
    xs, ys = [(0, padding, 0, 1), (padding, width, 0, width), (padding + width, padding, width - 1, 1)], [
        (0, padding, 0, 1), (padding, height, 0, height), (padding + height, padding, height - 1, 1)]
    for x, w, sx, sw in xs:
        for y, h, sy, sh in ys:
            painter.drawImage(QRectF(x, y, w, h), source, QRectF(sx, sy, sw, sh))
    painter.end()
    scene = QGraphicsScene()
    item = scene.addPixmap(QPixmap.fromImage(padded))
    effect = QGraphicsBlurEffect()
    effect.setBlurRadius(radius)
    effect.setBlurHints(QGraphicsBlurEffect.BlurHint.QualityHint)
    item.setGraphicsEffect(effect)
    result = QImage(padded.size(), QImage.Format.Format_RGB32)
    result.fill(Qt.GlobalColor.black)
    painter = QPainter(result)
    # A teljes kibővített képet szűrjük; korai kivágásnál a Qt levágná a mintavételi peremet.
    scene.render(painter, QRectF(result.rect()), QRectF(padded.rect()))
    painter.end()
    return result.copy(padding, padding, width, height)


def paint_glass_finish(painter: QPainter, rect: QRectF) -> None:
    painter.fillRect(rect, QColor(10, 16, 22, 175))
    sheen = QLinearGradient(rect.topLeft(), rect.bottomRight())
    sheen.setColorAt(0, QColor(255, 255, 255, 14))
    sheen.setColorAt(.45, QColor(255, 255, 255, 3))
    sheen.setColorAt(1, QColor(255, 255, 255, 6))
    painter.fillRect(rect, sheen)
    painter.setPen(QPen(QColor(255, 255, 255, 24), 1))
    painter.drawRect(rect.adjusted(.5, .5, -.5, -.5))
    painter.setPen(QPen(QColor(255, 255, 255, 40), 1))
    painter.drawLine(rect.topLeft() + QPointF(1, .5), rect.topRight() + QPointF(-1, .5))
