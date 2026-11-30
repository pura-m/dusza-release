"""A végleges csákánypóz egyszeri PNG-renderje a mellékelt glTF-modellből.

Futtatás: .venv/Scripts/python.exe tools/render_pickaxe.py
A játék csak a kész PNG-t használja, ez a segéd nem része a futó alkalmazásnak.
A csapat elfogadott profilja: x=100%, y=38,5%, méret=100%,
oldalfordítás=68,7°, billentés=37,5°, dőlés=-7,1°.
"""
import json
from pathlib import Path
import struct

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPolygonF, QQuaternion, QTransform, QVector3D

ASSET = Path(__file__).resolve().parents[1] / 'gui/assets/pickaxe'


class PickaxeRenderer:
    def __init__(self):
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


if __name__ == '__main__':
    image = PickaxeRenderer().render(68.7, 37.5, -7.1)
    target = ASSET / 'first_person.png'
    if not image.save(str(target)):
        raise OSError(f'A csákány képe nem menthető: {target}')
    print(f'Elkészült: {target}')
