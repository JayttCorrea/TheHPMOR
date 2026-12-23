"""Draw the frames of one scene. Nothing in the scene file is changed. Frames already drawn are skipped.

  blender --background "../storyboard/Scene 01.blend" --python film.py -- FRAMES_FOLDER 2        (2: every second frame)

This is a quick test quality: 960 x 540, rougher smoothing of the bodies, 8 samples.
"""
import bpy, sys, time
from pathlib import Path
a = sys.argv[sys.argv.index('--') + 1:]; name = Path(bpy.data.filepath).stem; out = Path(a[0]) / name; step = int(a[1]); some = [int(x) for x in a[2:]]
s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y = 960, 540; s.eevee.taa_render_samples = 8; r.use_persistent_data = True; r.use_simplify = True; r.simplify_subdivision_render = 1; r.use_overwrite = False
if sum(o.type == 'ARMATURE' for o in s.objects) > 3:        # many people: smooth faces, rougher clothes, to stay fast (faces must be smooth, or the skin covers the scar)
    for o in s.objects:
        for m in o.modifiers:
            if m.type == 'SUBSURF' and not o.name.split('.')[0].endswith('Body'): m.render_levels = 0
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.filepath = str(out) + '/####'; T = [time.time()]; bpy.app.handlers.render_post.append(lambda *x: T.append(time.time()))
if some:
    r.use_overwrite = True
    for f in some: s.frame_start = s.frame_end = f; bpy.ops.render.render(animation=True)
else: s.frame_step = step; bpy.ops.render.render(animation=True)
d = sorted(b - a for a, b in zip(T[1:], T[2:])); print(f'RENDER {name}: {len(T) - 1} frames; typical {d[len(d) // 2]:.2f} s, slowest {d[-1]:.2f} s' if d else f'RENDER {name}: {len(T) - 1} frames')
