"""Render the base child cycles: a three-quarter view and a side view of each frame.

  blender --background "Child Cycles.blend" --python render_cycles.py -- pictures_folder "Base Walk" [first last]

Writes numbered PNG pictures with a clear background. Join them into videos with join_cycles.py.
"""
import bpy, gpu, sys, time
from math import radians, cos, sin, pi
from pathlib import Path
from mathutils import Vector, Matrix
folder, name, *span = sys.argv[sys.argv.index('--') + 1:]
scene = bpy.context.scene; rig = bpy.data.objects['Child rig', None]; action = bpy.data.actions[name]
rig.animation_data.action = action; rig.animation_data.action_slot = action.slots[0]
frames = int(action.frame_end - action.frame_start); first, last = map(int, span) if span else (1, frames)
flying = 'Broom' in name; bpy.data.collections['Broom'].hide_render = bpy.data.collections['Broom'].hide_viewport = not flying
stride = scene.get(name.replace('Base ', '') + ' cycle covers', 0) * rig.scale.x           # metres in one cycle
def flat(n, h):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = [((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(h)] + [1]; t.links.new(e.outputs[0], o.inputs[0]); return m
def shape(n, points, z, m):
    d = bpy.data.meshes.new(n); d.from_pydata([(x, y, 0) for x, y in points], [], [tuple(range(len(points)))]); d.materials.append(m)
    o = bpy.data.objects.new(n, d); scene.collection.objects.link(o); o.location.z = z; return o
def box(x, y): return [(-x, -y), (x, -y), (x, y), (-x, y)]
marks = []
if not flying:
    shape('Floor', box(.62, 9), -.012, flat('Floor', 'C3CDD3')); gap = stride / 2 if stride else .36; paint = flat('Floor marks', 'AAB7BF')
    marks = [(shape('Mark', box(.62, .012), -.008, paint), k * gap) for k in range(-16, 17)]
    shadow = shape('Shadow', [(.25 * cos(a * pi / 24), .19 * sin(a * pi / 24)) for a in range(48)], -.005, flat('Shadow', '95A3AD'))
scene.render.film_transparent = True; scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'; scene.eevee.taa_render_samples = 8; scene.render.image_settings.compression = 15; scene.render.use_persistent_data = True
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 640, 720, 100
camera = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); scene.collection.objects.link(camera); scene.camera = camera
camera.data.type = 'ORTHO'; camera.data.ortho_scale = 1.78 if flying else 1.72
sun = bpy.data.objects['Toon Sun']; light = sun.rotation_euler.to_matrix(); centre = Vector((0, .06, .66)) if flying else Vector((0, 0, .735))
# Working out the clothes and outlines is the slow part, so each frame is worked out once and both views draw that copy.
parts = [(o, bpy.data.objects.new('Copy ' + o.name, bpy.data.meshes.new('Copy'))) for o in scene.objects if o.type == 'MESH' and not o.hide_render and o.visible_get() and (flying or o.name != 'Broom') and o.name not in ('Floor', 'Mark', 'Shadow') and not o.name.startswith('Mark.')]
for o, copy in parts: scene.collection.objects.link(copy); copy.hide_viewport = True; o.hide_render = True
times = []
for f in range(first, last + 1):
    began = time.time()
    scene.frame_set(f)
    for o, y in marks: o.location.y = y + (stride * (f - 1) / frames) % gap                # the floor moves back at the character's speed
    if not flying: k = 1 - max(0, rig.pose.bones['hips'].head.z - .72) * 2.2; shadow.scale = (k, k, 1)
    ready = bpy.context.evaluated_depsgraph_get()
    for o, copy in parts:
        old = copy.data; done = o.evaluated_get(ready); copy.data = bpy.data.meshes.new_from_object(done, preserve_all_data_layers=True, depsgraph=ready)
        copy.matrix_world = done.matrix_world.copy(); bpy.data.meshes.remove(old)
    for view, turn, tilt in (('three', 35, 82), ('side', 90, 86)):
        R = Matrix.Rotation(radians(turn), 3, 'Z'); C = R @ Matrix.Rotation(radians(tilt), 3, 'X')
        camera.rotation_euler = C.to_euler(); camera.location = centre + C @ Vector((0, 0, 7)); sun.rotation_euler = (R @ light).to_euler()
        scene.render.filepath = str(Path(folder).resolve() / f'{name} {view} {f:03}.png'); bpy.ops.render.render(write_still=True)
    times.append(time.time() - began)
try: card = gpu.platform.renderer_get()
except Exception: card = 'unknown'
print('CHECK parts drawn:', len(parts))
print(f'RENDER {name}: {len(times)} frames, first {times[0]:.2f} s, slowest after that {max(times[1:] or times):.2f} s, average {sum(times) / len(times):.2f} s, drawn by {card}')
