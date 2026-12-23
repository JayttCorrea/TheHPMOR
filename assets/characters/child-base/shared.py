"""Adds what every character shares to a base made by rig.py: colour swatches, armies, the hair tool and the wand grip.

  blender --background "Child Base new.blend" --python shared.py

It saves the same file. Only needed after making the base again from the start with rig.py. For normal changes,
edit Child Base.blend in Blender: every character is linked to it and follows.
"""
import bpy, sys
from math import radians
from pathlib import Path
from mathutils import Vector, Matrix
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'uniform')]
TALL = 1.90                                    # rig units; Body: Height scales this to metres
WANDS = HERE.parent.parent / 'props' / 'wands' / 'Wands.blend'
# swatch on the gear: (parts that use it, material, 'light' or 'shade')
SWATCHES = {'Skin': (['Body'], 'Skin', 'light'), 'Skin shade': (['Body'], 'Skin', 'shade'), 'Lips': (['Body'], 'Lips', 'light'), 'Lips shade': (['Body'], 'Lips', 'shade'),
            'Iris': (['Eye L', 'Eye R'], 'Iris', 'light'), 'Iris shade': (['Eye L', 'Eye R'], 'Iris edge', 'light'), 'Eyebrows': (['Eyebrows'], 'Eyebrows', 'light'),
            'Shirt': (['Body'], 'Shirt', 'light'), 'Shirt shade': (['Body'], 'Shirt', 'shade'), 'Shorts': (['Body'], 'Shorts', 'light'), 'Shorts shade': (['Body'], 'Shorts', 'shade'),
            'Hair': ([], 'Hair', 'light'), 'Hair shade': ([], 'Hair', 'shade'), 'Hair shine': ([], 'Hair', 'shine')}

def slider(rig, name, value, low, high, about):
    b = rig.pose.bones['settings']; b[name] = value; b.id_properties_ui(name).update(min=low, max=high, soft_min=low, soft_max=high, default=value, description=about); b.property_overridable_library_set(f'["{name}"]', True)
def drive(rig, owner, path, formula, index=-1, **uses):
    f = owner.driver_add(path, index) if index >= 0 else owner.driver_add(path); d = f.driver
    if formula: d.type = 'SCRIPTED'; d.expression = formula
    else: d.type = 'AVERAGE'
    for k, prop in uses.items():
        x = d.variables.new(); x.name = k; x.targets[0].id = rig; x.targets[0].data_path = f'pose.bones["settings"]["{prop}"]'
def follow_colour(rig, o, name):               # a part shows the colour of a swatch
    o[name] = [0., 0., 0.]; o.id_properties_ui(name).update(subtype='COLOR', min=0., max=1.)
    for k in range(3):
        f = o.driver_add(f'["{name}"]', k); f.driver.type = 'AVERAGE'; v = f.driver.variables.new(); v.targets[0].id = rig; v.targets[0].data_path = f'pose.bones["settings"]["Colour: {name}"][{k}]'

def swatches(rig):
    N = lambda m: bpy.data.materials[m].node_tree; bones = rig.pose.bones['settings']; start = {}
    def attribute(t, name): a = t.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = name; a.label = 'Swatch ' + name; return a.outputs['Color']
    for name, (parts, mat, tone) in SWATCHES.items():
        t = N(mat); n = t.nodes; ramp = n.get('Color Ramp') if mat in ('Skin', 'Lips', 'Shirt', 'Shorts') else None
        if ramp:
            if 'Two tones' not in n:           # the ramp only decides light or shade; the colours come from the swatches
                e = ramp.color_ramp.elements; start[mat] = (e[1].color[:3], e[0].color[:3]); goes = [l.to_socket for l in ramp.outputs[0].links]
                x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.name = x.label = 'Two tones'; e[0].color, e[1].color = (0, 0, 0, 1), (1, 1, 1, 1); t.links.new(ramp.outputs[0], x.inputs[0]); [t.links.new(x.outputs[2], s) for s in goes]
            value = start[mat][tone == 'shade']; t.links.new(attribute(t, name), n['Two tones'].inputs[7 if tone == 'light' else 6])
        elif tone == 'light':
            c = n['Color']; value = c.outputs[0].default_value[:3]; goes = [l.to_socket for l in c.outputs[0].links]; a = attribute(t, name); [t.links.new(a, s) for s in goes]; n.remove(c)
        else: s = n['Mix'].inputs[6] if tone == 'shade' else n['Shine'].inputs[7]; value = s.default_value[:3]; t.links.new(attribute(t, name), s)
        key = 'Colour: ' + name; bones[key] = [float(v) for v in value]; bones.id_properties_ui(key).update(subtype='COLOR', min=0., max=1., default=[float(v) for v in value], description='Colour of this character'); bones.property_overridable_library_set(f'["{key}"]', True)
        for p in parts: follow_colour(rig, bpy.data.objects[p], name)

def armies_(rig, body):
    import armies
    slider(rig, 'Outfit: Army', 0, 0, 2, '0 Chaos Legion, 1 Dragon Army, 2 Sunshine Regiment: patch, ribbon and glove')
    slider(rig, 'Outfit: Glove', 1, 0, 1, 'Dragon Army only: glove on the left hand'); slider(rig, 'Outfit: Padlock', 1, 0, 1, 'Dragon Army only: padlock on the glove; 0 when it has been unlocked')
    leather, strap, lock, hide = armies.glove(rig, body, bpy.data.collections['Uniform']); use = dict(u='Outfit: Uniform', a='Outfit: Army', g='Outfit: Glove')
    for o in (leather, strap, lock):
        for p in ('hide_viewport', 'hide_render'): drive(rig, o, p, 'not (u and g and a == 1' + (' and p)' if o is lock else ')'), **use, **({'p': 'Outfit: Padlock'} if o is lock else {}))
    for p in ('show_viewport', 'show_render'): drive(rig, hide, p, 'u and g and a == 1', **use)
    armies.looks()
    for n in ('Army patch', 'Arm ribbon'): o = bpy.data.objects[n]; o['Army'] = 0.; drive(rig, o, '["Army"]', None, a='Outfit: Army')

# How a hand holds the wand, worked out from drawings and photographs of hands: the wand crosses the palm from the heel of the hand
# to the first finger; that finger and the thumb lie along it, the others curl around it.
WAND_END, WAND_WAY = Vector((-0.0433, 0.0119, 0.0222)), Vector((0.6668, 0.7406, 0.0831))     # in the space of the right hand bone
SLIDE = .062                                   # from the end of the handle to the yellow ring's pivot
HOLD = {  # bends in degrees, the first number is the natural bend of the joint
    'index.1': (7, 0, -6), 'index.2': (5, 0, 0), 'index.3': (3, 0, 0), 'middle.1': (50, 0, 1), 'middle.2': (41, 0, 0), 'middle.3': (26, 0, 0), 'ring.1': (84, 0, 10), 'ring.2': (40, 0, 0), 'ring.3': (17, 0, 0), 'little.1': (90, 0, 3), 'little.2': (45, 0, 0), 'little.3': (16, 0, 0), 'thumb.1': (13, -14, 28), 'thumb.2': (0, 0, 0), 'thumb.3': (-15, 0, 0)}
def hold_pose(rig):                            # an ordinary action: frame 0 open hand, frame 10 the hold. Edit it like any pose
    act = bpy.data.actions.new('Wand hold'); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
    for t, side in (('R', 1), ('L', -1)):
        for n, (x, y, z) in HOLD.items():
            p = rig.pose.bones[f'{n}.{t}']; p.rotation_mode = 'XYZ'
            for frame, k in ((0, 0), (10, 1)): p.rotation_euler = [radians(v) * k for v in (x, y * side, z * side)]; p.keyframe_insert('rotation_euler', frame=frame, group=p.name)
            p.rotation_euler = (0, 0, 0)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for f in bag.fcurves:
                    for k in f.keyframe_points: k.interpolation = 'LINEAR'
    slot = rig.animation_data.action_slot; rig.animation_data.action = None
    for t, hand in (('R', 'Wand: Right hand'), ('L', 'Wand: Left hand')):
        b = rig.pose.bones['fingers.' + t]; b['Hold wand'] = 1.; b.id_properties_ui('Hold wand').update(min=0, max=1, soft_min=0, soft_max=1, default=1., description='The fingers close around the wand while this hand has it. 0 = pose them yourself'); b.property_overridable_library_set('["Hold wand"]', True)
        for n in HOLD:
            c = rig.pose.bones[f'{n}.{t}'].constraints.new('ACTION'); c.name = 'Wand hold'; c.action = act; c.action_slot = slot; c.use_eval_time = True; c.frame_start, c.frame_end = 0, 10; c.mix_mode = 'AFTER_SPLIT'; c.target_space = 'LOCAL'
            f = c.driver_add('eval_time').driver; f.type = 'SCRIPTED'; f.expression = 'h * w * g'
            for v, bone, prop in (('h', 'settings', hand), ('w', 'settings', 'Outfit: Wand'), ('g', 'fingers.' + t, 'Hold wand')): q = f.variables.new(); q.name = v; q.targets[0].id = rig; q.targets[0].data_path = f'pose.bones["{bone}"]["{prop}"]'
def wand(rig, home):
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); E = rig.data.edit_bones; M = E['hand.R'].matrix.copy(); R = M.to_3x3()
    def bone(name, parent, at, along, palm):
        b = E.new(name); b.head = at; b.tail = at + along * .09; b.align_roll(palm); b.parent = E[parent]; b.use_deform = False; return b
    first = (M @ (WAND_END + WAND_WAY * SLIDE), (R @ WAND_WAY).normalized(), (R @ Vector((0, 0, 1))).normalized()); flip = lambda v: Vector((-v.x, v.y, v.z))
    bone('grip.R', 'hand.R', *first); bone('grip.L', 'hand.L', *map(flip, first))
    bone('wand holder', 'root', *first); bone('wand', 'wand holder', *first); bpy.ops.object.mode_set(mode='OBJECT')
    cols = rig.data.collections_all
    for b in ('grip.R', 'grip.L', 'wand holder'): cols['Technical - do not animate'].assign(rig.data.bones[b])
    cols['Arms - rotate joints'].assign(rig.data.bones['wand']); cols['Arms - drag hand'].assign(rig.data.bones['wand'])
    p = rig.pose.bones['wand']; p.rotation_mode = 'XYZ'; p.lock_scale = (True,) * 3; p.custom_shape = bpy.data.objects['Control ring']; p.use_custom_shape_bone_size = False; p.custom_shape_scale_xyz = (.035,) * 3; p.custom_shape_translation = (0, .16, 0); p.custom_shape_wire_width = 3
    c = rig.data.bones['wand'].color; c.palette = 'CUSTOM'; c.custom.normal, c.custom.select, c.custom.active = (.98, .80, .20), (.99, .9, .6), (1, 1, 1)
    slider(rig, 'Outfit: Wand', 0, 0, 1, 'Show the wand'); slider(rig, 'Wand: Right hand', 1., 0, 1, '1 = the right hand holds the wand'); slider(rig, 'Wand: Left hand', 0., 0, 1, '1 = the left hand holds the wand. Both at 0 = nobody holds it')
    for t, s in (('R', 'Wand: Right hand'), ('L', 'Wand: Left hand')):
        k = rig.pose.bones['wand holder'].constraints.new('COPY_TRANSFORMS'); k.name = s; k.target = rig; k.subtarget = 'grip.' + t; drive(rig, k, 'influence', None, i=s)
    hold_pose(rig)
    o = bpy.data.objects.new('Wand', None); home.objects.link(o); o.empty_display_size = .02; o.instance_type = 'COLLECTION'
    with bpy.data.libraries.load(str(WANDS), link=True, relative=True) as (a, b): b.collections = ['Plain wand']
    o.instance_collection = b.collections[0]; q = rig.data.bones['wand']; o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'wand'; o.matrix_parent_inverse = Matrix.Translation((0, -q.length, 0)); o.location = (0, -SLIDE, 0); o.hide_select = True
    for k in range(3): drive(rig, o, 'scale', f'{TALL} / h', k, h='Body: Height')              # the wand keeps its real size on a taller child
    for p in ('hide_viewport', 'hide_render'): drive(rig, o, p, 'not w', w='Outfit: Wand')

def prepare():
    import hair, look_at, effort, shoulder
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    rig = bpy.data.objects['Child rig']; body = bpy.data.objects['Body']; hair.prepare(rig, bpy.data.collections['Hair and accessories']); armies_(rig, body); swatches(rig); wand(rig, bpy.data.collections['Child']); look_at.add(rig); effort.add(rig); shoulder.add(rig); shoulder.tuck_in(body)
    bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='POSE')
if __name__ == '__main__':
    if 'Colour: Skin' in bpy.data.objects['Child rig'].pose.bones['settings']: raise RuntimeError('This base already has the shared parts.')
    prepare(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(); print('CHECK shared parts added to', bpy.data.filepath, 'bones', len(bpy.data.objects['Child rig'].data.bones))
