"""Render the uniform with its toon materials.

  blender --background Uniform.blend --python render_toon.py -- out_prefix [view ...]
"""
import bpy, sys
from math import radians
from mathutils import Vector, Matrix
out, *names = sys.argv[sys.argv.index('--') + 1:]
VIEWS = {  # turn in degrees, height of the centre, picture height in metres, width, height
    'front': (0, 0, 2.05, 800, 1200), 'three': (38, 0, 2.05, 800, 1200), 'side': (90, 0, 2.05, 800, 1200), 'back': (180, 0, 2.05, 800, 1200),
    'chest': (0, .16, .80, 1200, 1000), 'chest34': (38, .16, .80, 1200, 1000), 'legs': (30, -.60, .80, 1200, 1000),
    'patch': (12, .25, .28, 1200, 1000),
    'face': (0, .66, .66, 1000, 1000), 'face34': (38, .66, .66, 1000, 1000), 'faceside': (80, .66, .66, 1000, 1000)}
s = bpy.context.scene; s.render.film_transparent = False; s.eevee.taa_render_samples = 32
if not s.world: s.world = bpy.data.worlds.new('World')
s.render.film_transparent = True
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera = cam
cam.data.type = 'ORTHO'; sun = bpy.data.objects['Toon Sun']; base = sun.rotation_euler.to_matrix()
for n in names or VIEWS:
    turn, z, size, w, h = VIEWS[n]; R = Matrix.Rotation(radians(turn), 3, 'Z')
    cam.location = R @ Vector((0, -6, 0)) + Vector((0, 0, z)); cam.rotation_euler = (R @ Matrix.Rotation(radians(90), 3, 'X')).to_euler()
    sun.rotation_euler = (R @ base).to_euler()                 # the light follows the camera
    cam.data.ortho_scale = size; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100
    s.render.filepath = f'{out}{n}.png'; bpy.ops.render.render(write_still=True)
