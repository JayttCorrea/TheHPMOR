"""The look-at point: one control that both eyes aim at. It is the control "look_at", a yellow cross in a circle in front of the face.

  blender "Child Base.blend" --background --python look_at.py      adds it to a base that does not have it yet

Move the point (G) and both eyes look at it. Put it back (Alt+G) and the eyes are as before. It is not fastened to the
head or the body, so it stays in its place while they move. The slider "Look at" on it fades it out: 0 = the eyes ignore it.
"""
import bpy
from math import radians, sin, cos, pi
from mathutils import Vector
AWAY = 1.15                                    # metres in front of the 1.9 m model
NEAR = .03                                     # this far from its start position the point has full power
IN_OUT, UP, DOWN = 38, 24, 28                  # degrees: how far an eye may turn in its socket
def add(rig):
    if 'look_at' in rig.data.bones: return False
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); E = rig.data.edit_bones; z = E['look'].head.z
    b = E.new('look_at'); b.head = (0, -AWAY, z); b.tail = (0, -AWAY - .1, z); b.align_roll(Vector((0, 0, 1))); b.use_deform = False; bpy.ops.object.mode_set(mode='OBJECT')
    p = rig.pose.bones['look_at']; p.rotation_mode = 'XYZ'; p.lock_rotation = p.lock_scale = (True,) * 3
    p['Look at'] = 1.; p.id_properties_ui('Look at').update(min=0, max=1, soft_min=0, soft_max=1, default=1., description='1 = both eyes look at this point once it is moved. 0 = the eyes ignore it'); p.property_overridable_library_set('["Look at"]', True)
    circle = [(cos(2 * pi * i / 32), sin(2 * pi * i / 32), 0) for i in range(32)]; pts = circle + [(-1.4, 0, 0), (1.4, 0, 0), (0, -1.4, 0), (0, 1.4, 0)]
    m = bpy.data.meshes.new('Control look at'); m.from_pydata(pts, [(i, (i + 1) % 32) for i in range(32)] + [(32, 33), (34, 35)], []); o = bpy.data.objects.new('Control look at', m)
    p.custom_shape = o; p.use_custom_shape_bone_size = False; p.custom_shape_scale_xyz = (.055,) * 3; p.custom_shape_rotation_euler = (pi / 2, 0, 0); p.custom_shape_wire_width = 3
    c = rig.data.bones['look_at'].color; c.palette = 'CUSTOM'; c.custom.normal, c.custom.select, c.custom.active = (.98, .80, .20), (.99, .9, .6), (1, 1, 1)
    rig.data.collections_all['Face and eyes'].assign(rig.data.bones['look_at'])
    for t in 'LR':
        e = rig.pose.bones['eye.' + t]; k = e.constraints.new('DAMPED_TRACK'); k.name = 'Look at point'; k.target = rig; k.subtarget = 'look_at'; k.track_axis = 'TRACK_Y'
        q = e.constraints.new('LIMIT_ROTATION'); q.name = 'Eye stays in its socket'; q.owner_space = 'LOCAL'; q.use_limit_x = q.use_limit_z = True
        q.min_x, q.max_x, q.min_z, q.max_z = radians(-DOWN), radians(UP), radians(-IN_OUT), radians(IN_OUT)
        for c in (k, q):
            d = c.driver_add('influence').driver; d.type = 'SCRIPTED'
            for n in 'xyz': v = d.variables.new(); v.name = n; v.type = 'TRANSFORMS'; v.targets[0].id = rig; v.targets[0].bone_target = 'look_at'; v.targets[0].transform_type = 'LOC_' + n.upper(); v.targets[0].transform_space = 'LOCAL_SPACE'
            v = d.variables.new(); v.name = 's'; v.targets[0].id = rig; v.targets[0].data_path = 'pose.bones["look_at"]["Look at"]'; d.expression = f's * min(1, sqrt(x * x + y * y + z * z) / {NEAR})'
    return True
if __name__ == '__main__':
    rig = bpy.data.objects['Child rig']; new = add(rig)
    if new:
        rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile()
    print('CHECK look-at point', 'added' if new else 'was already there', 'bones', len(rig.data.bones))
