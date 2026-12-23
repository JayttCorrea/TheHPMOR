"""Open and save every character once, after something was ADDED to or removed from Child Base.blend.

  blender --background --python refresh.py

Changed shapes, colours, materials and sliders reach every character without this. It keeps each child's own
sliders, colours, wand and hair guides. Close the character files in Blender before you run it.
"""
import bpy
from pathlib import Path
HERE = Path(__file__).resolve().parent
files = [f for f in sorted(HERE.parent.glob('*/*.blend')) if f.parent != HERE] + [HERE / 'Child Cycles.blend']; done = []
for f in files:
    bpy.ops.wm.open_mainfile(filepath=str(f)); bpy.context.preferences.filepaths.save_version = 0
    if any(l.filepath.endswith('Child Base.blend') and l.parent is None and not l.is_missing for l in bpy.data.libraries): bpy.ops.wm.save_mainfile(); done.append(f.stem)
    else: print('Skipped, not linked to Child Base:', f.name)
print('CHECK refreshed', len(done), ', '.join(done))
