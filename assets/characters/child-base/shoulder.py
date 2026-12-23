"""The collarbone follows the arm: lift or reach with an arm and the shoulder lifts and reaches with it, as in a real body.

  blender "Child Base.blend" --background --python shoulder.py      adds it to a base that does not have it yet

It works when the arm joints are rotated (Drag: Hand = 0). The ring on the shoulder still turns it by hand, on top of this.
Sliders "Shoulder follows L" and "R" on the gear: 1 = follow, 0 = only by hand.
How it works: a hidden bone "shoulder_follow" reads the upper arm; the shoulder adds its turn (like the finger sliders).
"""
import bpy
from math import radians
from mathutils import Euler, Quaternion, Vector
LIFT, LIFT_MOST = 16, 30                       # degrees: how much the shoulder lifts when the arm goes from hanging to level (about .8 of this), and the most it can
REACH, BACK_MOST = 18, .7                      # degrees: how much it swings forward when the arm points forward; how far back counts (0 to 1)
def rest_way(bone): m = bone.matrix_local.to_3x3(); return m, m.col[1].z, m.col[1].y        # the rest turn of the upper arm, how far up and how far back it points
def turn(rest, q, side):                       # the same sum as in the drivers: the extra turn of the shoulder for this turn of the upper arm. rest: from rest_way; side: 1 left, -1 right
    m, up, back = rest; d = m @ (q.normalized() @ Vector((0, 1, 0)))
    return Euler((radians(min(LIFT_MOST, LIFT * max(0, d.z - up))), 0, radians(-side * REACH * max(-BACK_MOST, back - d.y)))).to_matrix()
def tuck_in(body):                             # the T-shirt that is still shown under the uniform is hidden too, or it comes through when a shoulder lifts
    g = body.vertex_groups['Under uniform']; me = body.data; cloth = next(i for i, s in enumerate(body.material_slots) if s.material.name == 'Shirt')
    hidden = {v.index for v in me.vertices if any(q.group == g.index and q.weight > 0 for q in v.groups)}; shown = [f for f in me.polygons if not hidden & set(f.vertices)]
    skin = {i for f in shown if f.material_index != cloth for i in f.vertices}; more = sorted({i for f in shown if f.material_index == cloth for i in f.vertices} - skin); g.add(more, 1, 'REPLACE'); return len(more)
def add(rig):
    if 'shoulder_follow.L' in rig.data.bones: return False
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); E = rig.data.edit_bones
    for t in 'LR': a = E['shoulder.' + t]; b = E.new('shoulder_follow.' + t); b.head, b.tail, b.roll = a.head, a.tail, a.roll; b.parent = a.parent; b.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT'); g = rig.pose.bones['settings']
    for t, side in (('L', 1), ('R', -1)):
        n = 'Shoulder follows ' + t; g[n] = 1.; g.id_properties_ui(n).update(min=0, max=1, soft_min=0, soft_max=1, default=1., description='1 = the collarbone moves with the arm, 0 = only by hand'); g.property_overridable_library_set(f'["{n}"]', True)
        rig.data.collections_all['Technical - do not animate'].assign(rig.data.bones['shoulder_follow.' + t]); p = rig.pose.bones['shoulder_follow.' + t]; p.rotation_mode = 'XYZ'; m, up, back = rest_way(rig.data.bones['upper_arm.' + t])
        way = lambda r: f'(2*({m[r][0]:.4f}*(x*y-w*z)+{m[r][2]:.4f}*(y*z+w*x))+{m[r][1]:.4f}*(w*w-x*x+y*y-z*z))/(w*w+x*x+y*y+z*z)'       # how far the arm points along this direction
        for axis, text in ((0, f'radians(k*(1-d)*min({LIFT_MOST},{LIFT}*max(0,{way(2)}-({up:.4f}))))'), (2, f'radians({-side}*k*(1-d)*{REACH}*max(-{BACK_MOST},{back:.4f}-{way(1)}))')):
            assert len(text) < 256, len(text); d = p.driver_add('rotation_euler', axis).driver; d.type = 'SCRIPTED'
            for v, path in (*((c, f'pose.bones["upper_arm.{t}"].rotation_quaternion[{i}]') for i, c in enumerate('wxyz')), ('k', f'pose.bones["settings"]["{n}"]'), ('d', f'pose.bones["settings"]["Drag: Hand {t}"]')):
                q = d.variables.new(); q.name = v; q.targets[0].id = rig; q.targets[0].data_path = path
            d.expression = text
        c = rig.pose.bones['shoulder.' + t].constraints.new('COPY_ROTATION'); c.name = 'Follows the arm'; c.target = rig; c.subtarget = p.name; c.mix_mode = 'BEFORE'; c.owner_space = c.target_space = 'LOCAL'
    return True
if __name__ == '__main__':
    rig = bpy.data.objects['Child rig']; new = add(rig)
    more = tuck_in(bpy.data.objects['Body'])
    if new or more: rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile()
    print('CHECK shoulders', 'added' if new else 'were already there', 'T-shirt points hidden', more, 'bones', len(rig.data.bones), 'drivers ok', all(f.driver.is_valid for f in rig.animation_data.drivers))
