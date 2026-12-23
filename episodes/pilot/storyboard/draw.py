"""Draw one scene file again, after changing it by hand. Nothing in the scene is changed.

  blender --background "Scene 05.blend" --python draw.py
"""
import bpy
from pathlib import Path
s = bpy.context.scene; s.frame_set(0); s.render.filepath = f'//pictures/{Path(bpy.data.filepath).stem}.png'; bpy.ops.render.render(write_still=True)
