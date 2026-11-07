"""A mellékelt glTF-modell egyszeri, átlátszó renderje Blenderrel.

blender --background --factory-startup --python tools/render_pickaxe.py
A játék a kész PNG-t használja; Blender csak az asset újrarendereléséhez kell.
"""
from pathlib import Path
from math import pi

import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'gui/assets/pickaxe'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ASSET / 'scene.gltf'))
bpy.context.view_layer.update()
meshes = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
points = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
center = sum(points, Vector()) / len(points)
extent = max(max(point[axis] for point in points) - min(point[axis] for point in points) for axis in range(3))

camera_data = bpy.data.cameras.new('PickaxeCamera')
camera = bpy.data.objects.new('PickaxeCamera', camera_data)
bpy.context.collection.objects.link(camera)
camera.location = center + Vector((extent * .45, -extent * .2, -extent * 2.5))
camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.rotation_euler = (camera.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), pi * 16 / 9)).to_euler()
camera_data.type = 'ORTHO'
bpy.context.view_layer.update()
projected = [camera.matrix_world.inverted() @ point for point in points]
camera_data.ortho_scale = max(max(p[i] for p in projected) - min(p[i] for p in projected) for i in (0, 1)) * 1.14
bpy.context.scene.camera = camera

# A textúra képpontjai és a matt felület a referencia játékbeli nézetét követik.
for material in bpy.data.materials:
    if material.use_nodes:
        for node in material.node_tree.nodes:
            if node.type == 'TEX_IMAGE':
                node.interpolation = 'Closest'
            elif node.type == 'BSDF_PRINCIPLED':
                node.inputs['Roughness'].default_value = 1.
                node.inputs['Specular IOR Level'].default_value = 0.

for name, offset, energy, size in [
        ('Key', (-1.2, 1.6, 2), 220, 2.5),
        ('Fill', (1.8, -.8, .7), 65, 2)]:
    data = bpy.data.lights.new(name, 'AREA')
    # A modell egységben 26 széles, ezért a fényenergiát a mérethez igazítjuk.
    data.energy = energy * extent * extent / 4
    data.shape = 'DISK'
    data.size = extent * size
    light = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(light)
    light.location = center + camera.rotation_euler.to_matrix() @ (Vector(offset) * extent)
    light.rotation_euler = (center - light.location).to_track_quat('-Z', 'Y').to_euler()

scene = bpy.context.scene
scene.world = bpy.data.worlds.new('Studio')
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'Standard'
scene.render.filepath = str(ASSET / 'first_person.png')
print('Model bounds:', [(min(p[i] for p in points), max(p[i] for p in points)) for i in range(3)], flush=True)
bpy.ops.render.render(write_still=True)
