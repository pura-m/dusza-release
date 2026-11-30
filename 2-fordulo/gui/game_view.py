"""Retro belso nezet a meglevo robotmodellhez, kulon jatekszabalyok nelkul."""
from math import atan2, cos, hypot, radians, sin, tan
from pathlib import Path
from random import Random

from PySide6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from core.maze import DELTAS
from core.robot import Robot
from gui.raycast import cast_ray
from gui.theme import Theme
from gui.glass import blur_image


def wall_texture() -> QImage:
    image = QImage(64, 64, QImage.Format.Format_RGB32)
    image.fill(QColor('#242b2b'))
    painter = QPainter(image)
    rng = Random(47)
    for row in range(4):
        offset = -16 if row % 2 else 0
        for left in range(offset, 64, 32):
            value = rng.randrange(57, 78)
            painter.fillRect(left + 1, row * 16 + 1, 30, 14, QColor(value, value + 4, value))
            painter.setPen(QColor(value + 14, value + 17, value + 9))
            painter.drawLine(left + 2, row * 16 + 1, left + 29, row * 16 + 1)
            for _ in range(23):
                x, y = left + rng.randrange(2, 30), row * 16 + rng.randrange(2, 14)
                painter.setPen(QColor(value - 15, value - 9, value - 10))
                painter.drawPoint(x, y)
    # Fuggoleges tarolapok es szegecsek: a texturabol olvashato a mezok merete.
    painter.fillRect(0, 0, 5, 64, QColor('#454942'))
    painter.fillRect(59, 0, 5, 64, QColor('#292f2d'))
    painter.setPen(QColor('#9d8150'))
    for y in (6, 32, 58):
        painter.drawPoint(2, y)
        painter.drawPoint(61, y)
    painter.end()
    return image


def gold_sprite() -> QImage:
    image = QImage(48, 48, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(0, 0, 0, 100))
    painter.drawEllipse(QRectF(3, 34, 42, 10))
    for points, color in [
        ([(6, 34), (11, 20), (22, 16), (30, 26), (25, 39)], '#c78b27'),
        ([(11, 20), (22, 16), (22, 31), (6, 34)], '#f4ca64'),
        ([(22, 31), (22, 16), (30, 26), (25, 39)], '#9f651b'),
        ([(24, 34), (28, 10), (36, 7), (43, 24), (39, 37)], '#f4b73c'),
        ([(28, 10), (36, 7), (34, 28), (24, 34)], '#ffe18a'),
        ([(36, 7), (43, 24), (39, 37), (34, 28)], '#b57b20'),
    ]:
        painter.setBrush(QColor(color))
        painter.drawPolygon(QPolygonF([QPointF(*point) for point in points]))
    painter.end()
    return image


def support_sprite() -> QImage:
    image = QImage(48, 48, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    for x in (4, 38):
        painter.fillRect(x, 4, 6, 44, QColor('#987447'))
        painter.fillRect(x, 4, 2, 44, QColor('#c3a06b'))
    painter.fillRect(2, 3, 44, 7, QColor('#c3a06b'))
    painter.fillRect(3, 4, 42, 2, QColor('#4de0bf'))
    painter.end()
    return image


def charger_sprite() -> QImage:
    image = QImage(48, 48, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.fillRect(10, 14, 28, 32, QColor('#34546c'))
    painter.fillRect(20, 9, 8, 5, QColor('#76c8ff'))
    painter.fillRect(13, 17, 22, 26, QColor('#76c8ff'))
    painter.fillRect(24, 20, 5, 10, QColor('#172c3c'))
    painter.fillRect(19, 28, 10, 4, QColor('#172c3c'))
    painter.fillRect(19, 30, 5, 9, QColor('#172c3c'))
    painter.end()
    return image


class GameView(QWidget):
    TURN_DURATION_MS = 320
    MOVE_DURATION_MS = 200
    manual_requested = Signal(str)
    editor_requested = Signal()
    backdrop_changed = Signal()

    def __init__(self, robot: Robot, parent=None) -> None:
        super().__init__(parent)
        self.theme = Theme()
        self.reduced_motion = False
        self.fov_degrees = 95
        self.quality = 'normal'
        self.motion_duration_ms = self.MOVE_DURATION_MS
        self.robot = robot
        self.camera = self.pose(robot)
        self.target = self.camera
        self.origin = self.camera
        self.clock = QElapsedTimer()
        self.animation = QTimer(self)
        self.animation.setInterval(16)
        self.animation.setTimerType(Qt.TimerType.PreciseTimer)
        self.animation.timeout.connect(self.animate)
        self.texture = wall_texture()
        self.gold = gold_sprite()
        self.support = support_sprite()
        self.charger = charger_sprite()
        self.rock_textures = {'#': self.texture}
        for tile, color in [('r', QColor(137, 85, 37, 105)), ('g', QColor(137, 85, 37, 105))]:
            texture = self.texture.copy()
            painter = QPainter(texture)
            painter.fillRect(texture.rect(), color)
            if tile == 'g':
                for x, y in ((9, 8), (38, 13), (22, 32), (47, 42), (7, 51)):
                    painter.fillRect(x, y, 7, 5, QColor('#f2b33d'))
                    painter.fillRect(x + 1, y, 3, 2, QColor('#ffe387'))
            painter.end()
            self.rock_textures[tile] = texture
        self.pickaxe = QImage(str(Path(__file__).parent / 'assets/pickaxe/first_person.png')).convertToFormat(
            QImage.Format.Format_ARGB32_Premultiplied)
        if self.pickaxe.isNull():
            raise RuntimeError('A mellékelt gyémántcsákány képe nem tölthető be.')
        self.cached_frame: QImage | None = None
        self.cached_key = None
        self.cached_glass = None
        self.cached_glass_key = None
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.setAccessibleName('Robotkamera. W: elore, A/D: fordulas, E: banyaszas, Escape: kod.')

    @staticmethod
    def pose(robot: Robot) -> tuple[float, float, float]:
        dy, dx = DELTAS[robot.direction]
        return robot.col + .5, robot.row + .5, atan2(dy, dx)

    def set_robot(self, robot: Robot) -> None:
        target = self.pose(robot)
        replaced = robot is not self.robot
        self.robot = robot
        if target != self.target or replaced:
            if self.isVisible() and not replaced and not self.reduced_motion:
                if self.animation.isActive():
                    self.camera = self.sample_camera(self.clock.elapsed())
                self.origin = self.camera
                self.target = target
                turn = atan2(sin(target[2] - self.origin[2]), cos(target[2] - self.origin[2]))
                self.motion_duration_ms = self.TURN_DURATION_MS if abs(turn) > .001 else self.MOVE_DURATION_MS
                self.clock.start()
                self.animation.start()
            else:
                self.snap_camera()
        self.update()

    def snap_camera(self) -> None:
        self.animation.stop()
        self.camera = self.target = self.pose(self.robot)
        self.update()

    def animate(self) -> None:
        elapsed = self.clock.elapsed()
        self.camera = self.sample_camera(elapsed)
        if elapsed >= self.motion_duration_ms:
            self.animation.stop()
        self.update()

    def sample_camera(self, elapsed_ms: float) -> tuple[float, float, float]:
        fraction = min(1., max(0., elapsed_ms / self.motion_duration_ms))
        if fraction == 1:
            return self.target
        # Quintic átmenet: a fordulás elején és végén is nulla sebesség és gyorsulás.
        weight = fraction ** 3 * (fraction * (fraction * 6 - 15) + 10)
        x, y, angle = self.origin
        tx, ty, ta = self.target
        turn = atan2(sin(ta - angle), cos(ta - angle))
        return (x + (tx - x) * weight, y + (ty - y) * weight, angle + turn * weight)

    def set_fov(self, degrees) -> None:
        try:
            self.fov_degrees = max(70, min(110, int(degrees)))
        except (ValueError, TypeError, OverflowError):
            self.fov_degrees = 95
        self.update()

    def set_quality(self, quality) -> None:
        self.quality = quality if quality in ('normal', 'economy') else 'normal'
        self.animation.setInterval(34 if self.quality == 'economy' else 16)
        self.update()

    def showEvent(self, event) -> None:
        self.snap_camera()
        super().showEvent(event)

    def hideEvent(self, event) -> None:
        self.animation.stop()
        super().hideEvent(event)

    def keyPressEvent(self, event) -> None:
        actions = {
            Qt.Key.Key_W: 'forward', Qt.Key.Key_Up: 'forward',
            Qt.Key.Key_A: 'left', Qt.Key.Key_Left: 'left',
            Qt.Key.Key_D: 'right', Qt.Key.Key_Right: 'right',
            Qt.Key.Key_E: 'mine', Qt.Key.Key_Space: 'mine',
        }
        if event.key() == Qt.Key.Key_Escape:
            self.editor_requested.emit()
        elif event.key() in actions and event.modifiers() == Qt.KeyboardModifier.NoModifier:
            if not event.isAutoRepeat():
                self.manual_requested.emit(actions[event.key()])
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event) -> None:
        self.setFocus(Qt.FocusReason.MouseFocusReason)
        super().mousePressEvent(event)

    @staticmethod
    def floor_polygon(points, projection: float, width: int, horizon: float):
        # Koordinatak: tavolsag elore, tavolsag jobbra. Vagjuk a kamera mogotti reszt.
        clipped = []
        previous = points[-1]
        for current in points:
            if (current[0] >= .08) != (previous[0] >= .08):
                ratio = (.08 - previous[0]) / (current[0] - previous[0])
                clipped.append((.08, previous[1] + (current[1] - previous[1]) * ratio))
            if current[0] >= .08:
                clipped.append(current)
            previous = current
        return QPolygonF([QPointF(width / 2 + projection * lateral / depth, horizon + projection * .5 / depth) for depth, lateral in clipped])

    def render_world(self, width: int, height: int) -> QImage:
        image = QImage(width, height, QImage.Format.Format_RGB32)
        image.fill(QColor('#141b1d'))
        painter = QPainter(image)
        painter.setPen(Qt.PenStyle.NoPen)
        horizon = height * .46
        plane_scale = tan(radians(self.fov_degrees) / 2)
        projection = width / (2 * plane_scale)
        floor = QLinearGradient(0, horizon, 0, height)
        floor.setColorAt(0, QColor('#181d1d'))
        floor.setColorAt(1, QColor('#49443b'))
        painter.fillRect(QRectF(0, horizon, width, height - horizon), floor)
        x, y, angle = self.camera
        forward_x, forward_y = cos(angle), sin(angle)
        right_x, right_y = -forward_y, forward_x
        plane_x, plane_y = right_x * plane_scale, right_y * plane_scale
        cells = self.robot.cells
        for row in range(len(cells)):
            for col in range(len(cells[0])):
                points = []
                for vx, vy in [(col, row), (col + 1, row), (col + 1, row + 1), (col, row + 1)]:
                    rx, ry = vx - x, vy - y
                    points.append((rx * forward_x + ry * forward_y, rx * right_x + ry * right_y))
                polygon = self.floor_polygon(points, projection, width, horizon)
                if polygon.isEmpty():
                    continue
                distance = hypot(col + .5 - x, row + .5 - y)
                tone = max(20, int(62 - distance * 5)) + ((row + col) % 2) * 4
                painter.setPen(QPen(QColor(max(16, tone - 14), max(18, tone - 11), max(18, tone - 12)), 1))
                painter.setBrush(QColor(tone, tone - 2, max(0, tone - 9)))
                painter.drawPolygon(polygon)
                ceiling = QPolygonF([QPointF(point.x(), 2 * horizon - point.y()) for point in polygon])
                painter.setBrush(QColor(max(12, tone // 2), max(15, tone // 2 + 2), max(16, tone // 2 + 3)))
                painter.drawPolygon(ceiling)
        painter.setPen(Qt.PenStyle.NoPen)
        depths = []
        for column in range(width):
            camera_x = 2 * (column + .5) / width - 1
            hit = cast_ray(cells, x, y, forward_x + plane_x * camera_x, forward_y + plane_y * camera_x)
            depths.append(hit.distance)
            wall_height = projection / hit.distance
            top = horizon - wall_height / 2
            rect = QRectF(column, top, 1, wall_height)
            texture_column = min(63, int(hit.texture_u * 64))
            tile = '#' if hit.boundary else cells[hit.row][hit.col]
            painter.drawImage(rect, self.rock_textures[tile], QRectF(texture_column, 0, 1, 64))
            fog = min(220, int(hit.distance * 19) + hit.side * 24 + (22 if hit.boundary else 0))
            painter.fillRect(rect, QColor(9, 15, 18, fog))
        sprites = []
        for row, line in enumerate(cells):
            for col, tile in enumerate(line):
                charger = self.robot.maze.rules and (row, col) == (self.robot.maze.start_row, self.robot.maze.start_col)
                if tile == '@' or (row, col) in self.robot.supports or charger:
                    rx, ry = col + .5 - x, row + .5 - y
                    depth = rx * forward_x + ry * forward_y
                    if depth > .12:
                        if charger:
                            sprites.append((depth, rx * right_x + ry * right_y, 'charger'))
                        if tile == '@':
                            sprites.append((depth, rx * right_x + ry * right_y, 'gold'))
                        if (row, col) in self.robot.supports:
                            sprites.append((depth, rx * right_x + ry * right_y, 'support'))
        for depth, lateral, kind in sorted(sprites, reverse=True):
            sprite = self.support if kind == 'support' else self.charger if kind == 'charger' else self.gold
            size = projection * (.9 if kind == 'support' else .5) / depth
            center = width / 2 + projection * lateral / depth
            left, top = center - size / 2, horizon + projection * .5 / depth - size
            for column in range(max(0, int(left)), min(width, int(left + size) + 1)):
                if depth < depths[column]:
                    u = max(0., min(47., (column - left) / size * 48))
                    painter.drawImage(QRectF(column, top, 1, size), sprite,
                                      QRectF(u, 0, 1, 48))
        self.paint_pickaxe(painter, width, height)
        painter.end()
        return image

    def paint_pickaxe(self, painter, width, height):
        # Rögzített kézbeli méret: a FOV csak a bányát változtatja, a szerszámot nem.
        # A referencia szerint a markolat a kép alá esik, a fej balra nyúlik.
        size = min(height, width * .60)
        rect = QRectF(width - size * .81, height * .385, size, size)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        painter.drawImage(rect, self.pickaxe)

    def world_frame(self) -> QImage:
        limit, minimum = (360, 240) if self.quality == 'economy' else (560, 320)
        width = min(limit, max(minimum, self.width() // 2))
        height = max(1, round(width * self.height() / max(1, self.width())))
        key = (width, height, self.camera, self.fov_degrees, tuple(''.join(row) for row in self.robot.cells),
               frozenset(self.robot.supports),
               (self.robot.maze.start_row, self.robot.maze.start_col) if self.robot.maze.rules else None)
        if key != self.cached_key:
            self.cached_frame = self.render_world(width, height)
            self.cached_key = key
            self.backdrop_changed.emit()
        return self.cached_frame

    @staticmethod
    def paint_shade(painter, rect):
        shade = QLinearGradient(0, 0, 0, rect.height())
        shade.setColorAt(0, QColor(0, 0, 0, 150))
        shade.setColorAt(.30, QColor(0, 0, 0, 0))
        shade.setColorAt(.72, QColor(0, 0, 0, 0))
        shade.setColorAt(1, QColor(0, 0, 0, 140))
        painter.fillRect(rect, shade)

    def glass_frame(self) -> QImage:
        frame = self.world_frame()
        key = (frame.cacheKey(), self.width())
        if key != self.cached_glass_key:
            background = frame.copy()
            painter = QPainter(background)
            self.paint_shade(painter, background.rect())
            painter.end()
            # 12 logikai pixel, ablakmérettől és kijelzőskálázástól függetlenül.
            self.cached_glass = blur_image(background, 12 * frame.width() / max(1, self.width()))
            self.cached_glass_key = key
        return self.cached_glass

    def paintEvent(self, event) -> None:
        frame = self.world_frame()
        painter = QPainter(self)
        painter.drawImage(self.rect(), frame)
        # Az állapot a közös térképpanelben látható; csak a célkereszt marad a képen.
        self.paint_shade(painter, self.rect())
        painter.setPen(QPen(self.theme.color(.55), 1))
        center_x, center_y = self.width() // 2, int(self.height() * .46)
        painter.drawLine(center_x - 6, center_y, center_x - 2, center_y)
        painter.drawLine(center_x + 2, center_y, center_x + 6, center_y)
        painter.drawLine(center_x, center_y - 6, center_x, center_y - 2)
        painter.drawLine(center_x, center_y + 2, center_x, center_y + 6)
