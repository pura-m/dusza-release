"""Csákányprofil és a mellékelt modell natív, gyorsítótárazott előnézete."""
from dataclasses import asdict, dataclass
from functools import lru_cache
import json
from math import isfinite
from pathlib import Path
import struct

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPolygonF, QQuaternion, QTransform, QVector3D

ASSET = Path(__file__).parent / 'assets/pickaxe'
SETTINGS_KEY = 'pickaxe/profileV1'
LIMITS = {'x': (-50., 150.), 'y': (-50., 150.), 'scale': (25., 200.),
          'yaw': (-180., 180.), 'pitch': (-90., 90.), 'roll': (-180., 180.)}


@dataclass(frozen=True)
class PickaxeProfile:
    x: float = 100.
    y: float = 39.
    scale: float = 100.
    yaw: float = 55.
    pitch: float = 0.
    roll: float = 15.

    @property
    def angles(self):
        return self.yaw, self.pitch, self.roll

    def to_json(self):
        return json.dumps({'version': 1, **asdict(self)}, ensure_ascii=False, indent=2)

    @classmethod
    def from_json(cls, text):
        try:
            values = json.loads(text)
            if (not isinstance(values, dict) or type(values.get('version')) is not int
                    or values['version'] != 1 or set(values) != {'version', *LIMITS}):
                raise ValueError()
            for key, (low, high) in LIMITS.items():
                value = values[key]
                if type(value) not in (int, float) or not isfinite(value) or not low <= value <= high:
                    raise ValueError()
            return cls(**{key: float(values[key]) for key in LIMITS})
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError('Érvénytelen csákányprofil vagy tartományon kívüli érték.') from exc

    @classmethod
    def load(cls, settings):
        try:
            return cls.from_json(settings.value(SETTINGS_KEY, ''))
        except ValueError:
            return cls()

    def rectangle(self, width, height):
        size = min(height, width * .60) * self.scale / 100
        return QRectF(width * self.x / 100 - size * .81, height * self.y / 100, size, size)


class PickaxeRenderer:
    def __init__(self):
        self.original = QImage(str(ASSET / 'first_person.png'))
        if self.original.isNull():
            raise RuntimeError('A mellékelt gyémántcsákány képe nem tölthető be.')
        self.triangles = None

    def load_mesh(self):
        document = json.loads((ASSET / 'scene.gltf').read_text(encoding='utf-8'))
        data = (ASSET / 'scene.bin').read_bytes()

        def accessor(number):
            spec = document['accessors'][number]
            view = document['bufferViews'][spec['bufferView']]
            count = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[spec['type']]
            code = {5126: 'f', 5125: 'I', 5123: 'H'}[spec['componentType']]
            fmt = struct.Struct('<' + code * count)
            stride = view.get('byteStride', fmt.size)
            start = view.get('byteOffset', 0) + spec.get('byteOffset', 0)
            return [fmt.unpack_from(data, start + i * stride) for i in range(spec['count'])]

        primitive = document['meshes'][0]['primitives'][0]
        attributes = primitive['attributes']
        # Ennél a mellékelt modellnél a glTF gyökér és a Blender tengelyváltása kioltja egymást.
        positions = [QVector3D(*value) / 26 for value in accessor(attributes['POSITION'])]
        normals = [QVector3D(*value) for value in accessor(attributes['NORMAL'])]
        self.texture = QImage(str(ASSET / 'textures/Material.009_baseColor.png'))
        if self.texture.isNull():
            raise ValueError('A csákány textúrája nem olvasható.')
        uvs = [QPointF(u * self.texture.width(), v * self.texture.height())
               for u, v in accessor(attributes['TEXCOORD_0'])]
        indices = [item[0] for item in accessor(primitive['indices'])]
        self.triangles = [(tuple(positions[j] for j in indices[i:i + 3]),
                           tuple(uvs[j] for j in indices[i:i + 3]), normals[indices[i]])
                          for i in range(0, len(indices), 3)]

    def image(self, profile):
        if profile.angles == PickaxeProfile().angles:
            return self.original
        return self.render(*profile.angles)

    @lru_cache(maxsize=4)
    def render(self, yaw, pitch, roll):
        if self.triangles is None:
            self.load_mesh()
        # A Blender-segéd alapkamerája; csak a felhasználó által állított forgások változnak.
        front = QQuaternion(.094594866, .598711491, .795058489, .021871582).normalized()
        rotation = (front * QQuaternion.fromAxisAndAngle(0, 1, 0, yaw)
                    * QQuaternion.fromAxisAndAngle(1, 0, 0, pitch)
                    * QQuaternion.fromAxisAndAngle(0, 0, 1, roll))
        view = rotation.conjugated()
        size, focal, distance = 512, 512 * 50 / 36, 2.1

        def project(point):
            depth = distance - point.z()
            return QPointF(size / 2 + point.x() * focal / depth, size / 2 - point.y() * focal / depth)

        surfaces = []
        for points, uvs, normal in self.triangles:
            points = [view.rotatedVector(point) for point in points]
            normal = view.rotatedVector(normal).normalized()
            towards_camera = QVector3D(0, 0, distance) - points[0]
            if QVector3D.dotProduct(normal, towards_camera) <= 0:
                continue
            surfaces.append((sum(point.z() for point in points), points, uvs, normal))
        image = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        key, fill = QVector3D(-1.2, 1.6, 2).normalized(), QVector3D(1.8, -.8, .7).normalized()
        for _, points, uvs, normal in sorted(surfaces, key=lambda item: item[0]):
            triangle = QPolygonF([project(p) for p in points])
            source = QPolygonF([uvs[0], uvs[1], uvs[1] + uvs[2] - uvs[0], uvs[2]])
            target = QPolygonF([project(points[0]), project(points[1]),
                                project(points[1] + points[2] - points[0]), project(points[2])])
            transform = QTransform.quadToQuad(source, target)
            if transform is None:
                continue
            clip = QPainterPath()
            clip.addPolygon(triangle)
            painter.save()
            painter.setClipPath(clip)
            painter.setTransform(transform)
            painter.drawImage(QPointF(0, 0), self.texture)
            painter.restore()
            light = .4 + .45 * max(0., QVector3D.dotProduct(normal, key)) + .15 * max(0., QVector3D.dotProduct(normal, fill))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(0, 0, 0, round(255 * (1 - min(1., light)))))
            painter.drawPolygon(triangle)
        painter.end()
        return image


@lru_cache(maxsize=1)
def renderer():
    return PickaxeRenderer()
