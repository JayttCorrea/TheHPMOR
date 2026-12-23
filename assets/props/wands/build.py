"""Makes Wands.blend: one base wand and the wands the books describe.

  blender --background "../../characters/child-base/Child Base.blend" --python build.py -- "Wands new.blend"

Every wand uses the same mesh ("Wand base") and the same detail tool ("Wand details"). Edit either one in
Blender and all wands change. Only what sets a wand apart, its sliders, belongs to that wand.
This script is only needed to start again. It never replaces a file.
"""
import bpy, sys
from math import cos, sin, pi
from pathlib import Path
from mathutils import Vector
out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
if out.exists(): raise FileExistsError('Choose a new file name; existing edits are never replaced.')
INCH = .0254; BASE = 11 * INCH                 # the base mesh is an 11 inch wand
def linear(h): return [((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3295 for c in bytes.fromhex(h)] + [1]
# name: (sliders that differ from the base, what the books say)
WANDS = {
    'Plain wand': ({}, 'The base wand, for everyone whose wand no book describes.'),
    'Harry wand': ({'Length in inches': 11, 'Wood': 'E3CFA4', 'Handle': 'CDB27F', 'Scratches': .30}, 'Holly, eleven inches, phoenix feather (chapters 54 and 86); tiny scratches and smudges (chapter 91).'),
    'Hermione wand': ({'Length in inches': 10.75, 'Wood': '9A6238', 'Handle': '7C4A29', 'Twist': .8}, 'Vinewood, ten and three quarter inches (chapter 122). Core in the original books: dragon heartstring.'),
    'Draco wand': ({'Length in inches': 10, 'Thickness': .92, 'Wood': '7E4638', 'Handle': '55291F'}, 'Original books: hawthorn, ten inches, unicorn hair, reasonably springy.'),
    'Ron wand': ({'Wood': 'C9AE82', 'Handle': 'B39464', 'Chips': .85, 'Scratches': .5, 'Core showing': 1.0}, "Original books: his brother Charlie's old wand, ash; chipped, with the unicorn hair showing at the tip."),
    'Neville wand': ({'Wood': '6F5138', 'Handle': '5B402B', 'Scratches': .75, 'Chips': .25}, "Original books: his father's old wand. Wood and length are not given."),
}
SLIDERS = [  # name, start, low, high, help
    ('Length in inches', 11, 7, 16, 'Real length; one inch is 2.54 cm'), ('Thickness', 1, .6, 1.6, 'Thin to thick'),
    ('Bend', 0, -1, 1, 'Curves the shaft'), ('Twist', 0, 0, 1, 'A ridge that winds around the shaft'),
    ('Chips', 0, 0, 1, 'Pieces missing from the edges'), ('Scratches', 0, 0, 1, 'Dark worn marks'), ('Core showing', 0, 0, 1, 'White hairs sticking out of the tip')]
COLOURS = [('Wood', '8A5A36'), ('Handle', '6B4227')]

bpy.ops.wm.save_as_mainfile(filepath=str(out)); old = bpy.data.collections['Child']; keep = {m: bpy.data.materials[m] for m in ('Ribbon', 'Ink')}
for m in keep.values(): m.use_fake_user = True
for o in list(old.all_objects): bpy.data.objects.remove(o)
for c in [*old.children_recursive, old]: bpy.data.collections.remove(c)
scene = bpy.context.scene; ink = keep['Ink']; wood = keep['Ribbon']; wood.name = 'Wand wood'
t = wood.node_tree; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Wand colour'; mix = t.nodes['Mix']; t.links.new(a.outputs['Color'], mix.inputs[7])
dark = t.nodes.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'; dark.inputs[0].default_value = 1; dark.inputs[7].default_value = (.42, .36, .42, 1); dark.name = dark.label = 'Shaded tone'
t.links.new(a.outputs['Color'], dark.inputs[6]); t.links.new(dark.outputs[2], mix.inputs[6]); t.nodes.remove(t.nodes['Color'])
hair = wood.copy(); hair.name = 'Wand core'; q = hair.node_tree; q.nodes['Attribute.001'].attribute_name = 'none'
rgb = q.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (1, 1, 1, 1); q.links.new(rgb.outputs[0], q.nodes['Mix'].inputs[7]); q.links.new(rgb.outputs[0], q.nodes['Shaded tone'].inputs[6]); q.nodes['Shaded tone'].inputs[7].default_value = (.7, .74, .82, 1)

# ---------------------------------------------------------------- the base mesh: handle at 0, tip along +Y
SIDES = 12
PROFILE = [(0, .0040), (.004, .0066), (.010, .0074), (.018, .0068), (.024, .0056), (.036, .0062), (.050, .0067), (.064, .0064), (.076, .0056), (.080, .0070), (.084, .0070), (.088, .0052),
           (.105, .0050), (.125, .0048), (.145, .0046), (.165, .0043), (.185, .0040), (.205, .0037), (.225, .0034), (.245, .0031), (.262, .0028), (.272, .0026), (.2775, .0021), (BASE, .0012)]
V = [(cos(2 * pi * k / SIDES) * r, y, sin(2 * pi * k / SIDES) * r) for y, r in PROFILE for k in range(SIDES)]
F = [(i * SIDES + k, (i + 1) * SIDES + k, (i + 1) * SIDES + (k + 1) % SIDES, i * SIDES + (k + 1) % SIDES) for i in range(len(PROFILE) - 1) for k in range(SIDES)]
F += [tuple(range(SIDES)), tuple(reversed(range(len(V) - SIDES, len(V))))]
me = bpy.data.meshes.new('Wand base'); me.from_pydata(V, [], F); me.materials.append(wood); me.materials.append(ink); me.materials.append(hair); me.use_fake_user = True
part = me.attributes.new('Handle part', 'FLOAT', 'POINT')
for v in me.vertices: part.data[v.index].value = float(v.co.y < .086)
me.update()

# ---------------------------------------------------------------- the detail tool
g = bpy.data.node_groups.new('Wand details', 'GeometryNodeTree'); g.is_modifier = True; N, L = g.nodes, g.links; face = g.interface; ids = {}
face.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); face.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
for n, start, low, high, tip in SLIDERS: s = face.new_socket(n, in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value, s.min_value, s.max_value, s.description = start, low, high, tip; ids[n] = s.identifier
for n, h in COLOURS: s = face.new_socket(n, in_out='INPUT', socket_type='NodeSocketColor'); s.default_value = linear(h); ids[n] = s.identifier
gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); I = lambda n: gi.outputs[n]
def put(i, v):
    if isinstance(v, bpy.types.NodeSocket): L.new(v, i)
    elif v is not None: i.default_value = v
def node(kind, *values, out=0, **settings):
    n = N.new(kind)
    for k, v in settings.items(): setattr(n, k, v)
    for i, v in zip([i for i in n.inputs if i.enabled], values): put(i, v)
    outs = [o for o in n.outputs if o.enabled]; return outs[out] if isinstance(out, int) else next(o for o in outs if o.name == out)
m = lambda op, a, b=None, c=None: node('ShaderNodeMath', a, b, c, operation=op)
vec = lambda op, a, b=None: node('ShaderNodeVectorMath', a, b, operation=op)
def ramp(x, a, b, c=0., d=1.): n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [put(n.inputs[k], v) for k, v in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (x, a, b, c, d))]; return n.outputs['Result']
def scaled(v, k): n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; put(n.inputs[0], v); put(n.inputs['Scale'], k); return n.outputs[0]
def move(geo, offset=None, position=None): n = N.new('GeometryNodeSetPosition'); L.new(geo, n.inputs['Geometry']); offset and L.new(offset, n.inputs['Offset']); position and L.new(position, n.inputs['Position']); return n.outputs[0]
def named(n, kind='FLOAT'): a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = kind; a.inputs['Name'].default_value = n; return a.outputs['Attribute']
def noise(where, size, seed): n = N.new('ShaderNodeTexNoise'); L.new(vec('ADD', where, (seed, seed * 3.1, seed * 7.7)), n.inputs['Vector']); n.inputs['Scale'].default_value = size; n.inputs['Detail'].default_value = 1; return n.outputs[0]
pos = node('GeometryNodeInputPosition'); nor = node('GeometryNodeInputNormal')
sub = N.new('GeometryNodeSubdivideMesh'); L.new(gi.outputs['Geometry'], sub.inputs[0]); sub.inputs[1].default_value = 2; geo = sub.outputs[0]
cap = N.new('GeometryNodeCaptureAttribute'); cap.capture_items.new('VECTOR', 'Value'); L.new(geo, cap.inputs[0]); L.new(pos, cap.inputs['Value']); geo, rest = cap.outputs[0], cap.outputs['Value']   # details stay put when the wand is stretched
xyz = N.new('ShaderNodeSeparateXYZ'); L.new(rest, xyz.inputs[0]); X, Y, Z = xyz.outputs; shaft = ramp(Y, .088, .110); tip = ramp(Y, .262, .276, 1., 0.)
# twist: a ridge that winds around the shaft
angle = m('ARCTAN2', Z, X); wind = m('SINE', m('ADD', m('MULTIPLY', angle, 2.0), m('MULTIPLY', Y, 95.0)))
geo = move(geo, scaled(nor, m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', wind, .0011), I('Twist')), m('MULTIPLY', shaft, tip))))
# chips: bites out of the surface
bite = ramp(noise(vec('MULTIPLY', rest, (1, .55, 1)), 105, 2.0), m('SUBTRACT', .80, m('MULTIPLY', I('Chips'), .22)), m('SUBTRACT', .84, m('MULTIPLY', I('Chips'), .22))); bite = m('MULTIPLY', bite, m('GREATER_THAN', I('Chips'), .001))
geo = move(geo, scaled(nor, m('MULTIPLY', bite, -.0016)))
# colour: wood, handle, scratches, chipped spots paler
def blend(k, a, b): n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; put(n.inputs[0], k); put(n.inputs[6], a); put(n.inputs[7], b); return n.outputs[2]
colour = blend(named('Handle part'), I('Wood'), I('Handle'))
marks = m('GREATER_THAN', noise(vec('MULTIPLY', rest, (1, .16, 1)), 260, 5.0), m('SUBTRACT', .76, m('MULTIPLY', I('Scratches'), .15))); marks = m('MULTIPLY', marks, m('GREATER_THAN', I('Scratches'), .001))
def tint(c, k): n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs[0].default_value = 1; put(n.inputs[6], c); n.inputs[7].default_value = k; return n.outputs[2]
colour = blend(marks, colour, tint(colour, (.45, .40, .40, 1))); colour = blend(bite, colour, blend(.55, colour, tuple(linear('EAD7B0'))))
st = N.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT_COLOR'; st.domain = 'POINT'; L.new(geo, st.inputs['Geometry']); st.inputs['Name'].default_value = 'Wand colour'; L.new(colour, next(i for i in st.inputs if i.name == 'Value' and i.enabled)); geo = st.outputs[0]
# core: a few white hairs at the tip
hairs = []
for dx, dz, length, lean in ((.0006, .0002, .017, .006), (-.0005, .0006, .013, -.006), (0, -.0007, .020, .001)):
    c = N.new('GeometryNodeCurvePrimitiveBezierSegment'); c.inputs['Resolution'].default_value = 8
    for i, p in zip([i for i in c.inputs if i.type == 'VECTOR'], ((dx, BASE - .004, dz), (dx, BASE + .3 * length, dz), (dx + lean * .3, BASE + .7 * length, dz + lean * .3), (dx + lean, BASE + length, dz + lean * .7))): i.default_value = p
    hairs.append(c.outputs[0])
j = N.new('GeometryNodeJoinGeometry'); [L.new(h, j.inputs[0]) for h in hairs]; circle = N.new('GeometryNodeCurvePrimitiveCircle'); circle.inputs['Resolution'].default_value = 6; next(i for i in circle.inputs if i.name == 'Radius' and i.enabled).default_value = .00055
cm = N.new('GeometryNodeCurveToMesh'); L.new(j.outputs[0], cm.inputs['Curve']); L.new(circle.outputs[0], cm.inputs['Profile Curve']); cm.inputs['Fill Caps'].default_value = True
mt = N.new('GeometryNodeSetMaterial'); L.new(cm.outputs[0], mt.inputs[0]); mt.inputs['Material'].default_value = hair
sw = N.new('GeometryNodeSwitch'); sw.input_type = 'GEOMETRY'; L.new(m('GREATER_THAN', I('Core showing'), .01), sw.inputs[0]); L.new(mt.outputs[0], next(i for i in sw.inputs if i.name == 'True' and i.enabled)); j2 = N.new('GeometryNodeJoinGeometry'); L.new(sw.outputs[0], j2.inputs[0]); L.new(geo, j2.inputs[0]); geo = j2.outputs[0]
# size and bend
xyz2 = N.new('ShaderNodeSeparateXYZ'); L.new(pos, xyz2.inputs[0]); x, y, z = xyz2.outputs; long = m('DIVIDE', I('Length in inches'), 11.0); far = m('MAXIMUM', m('SUBTRACT', y, .088), 0.0)
grow = m('MULTIPLY', far, m('DIVIDE', m('SUBTRACT', m('MULTIPLY', long, BASE), .088), BASE - .088))              # the handle keeps its size; the shaft takes up the length
curve_ = m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', grow, grow), 1.6), I('Bend')); new = N.new('ShaderNodeCombineXYZ')
L.new(m('MULTIPLY', x, I('Thickness')), new.inputs[0]); L.new(m('ADD', m('MINIMUM', y, .088), grow), new.inputs[1]); L.new(m('ADD', m('MULTIPLY', z, I('Thickness')), curve_), new.inputs[2]); geo = move(geo, None, new.outputs[0])
ss = N.new('GeometryNodeSetShadeSmooth'); L.new(geo, ss.inputs[0]); geo = ss.outputs[0]
# ink outline: a slightly larger copy, turned inside out
shell = N.new('GeometryNodeFlipFaces'); L.new(move(geo, scaled(nor, .0011)), shell.inputs[0]); im = N.new('GeometryNodeSetMaterial'); L.new(shell.outputs[0], im.inputs[0]); im.inputs['Material'].default_value = ink
j3 = N.new('GeometryNodeJoinGeometry'); L.new(im.outputs[0], j3.inputs[0]); L.new(geo, j3.inputs[0]); L.new(j3.outputs[0], go.inputs[0])

# ---------------------------------------------------------------- the wands
home = bpy.data.collections.new('Wands'); scene.collection.children.link(home); black = bpy.data.materials['Ink'].copy(); black.name = 'Label'; black.use_backface_culling = False
labels = bpy.data.collections.new('Labels'); scene.collection.children.link(labels)
for i, (name, (sliders, about)) in enumerate(WANDS.items()):
    c = bpy.data.collections.new(name); home.children.link(c); o = bpy.data.objects.new(name, me); c.objects.link(o)
    k = o.modifiers.new('Wand details', 'NODES'); k.node_group = g
    for n, v in sliders.items(): getattr(k.properties.inputs, ids[n]).value = linear(v) if isinstance(v, str) else float(v)
    # standing in a row to look at; a collection is used from its own origin, so shots get the wand at its handle
    o.location = (0, 0, 0); c.asset_mark(); c.asset_data.description = about; c.instance_offset = (i * .09, 0, 0); o.location.x = i * .09; o['Books'] = about
    f = bpy.data.curves.new(name + ' label', 'FONT'); f.body = name.replace(' wand', ''); f.size = .017; f.align_x = 'CENTER'; q = bpy.data.objects.new(name + ' label', f); q.location = (i * .09, -.03, 0); labels.objects.link(q); f.materials.append(black)
for m_ in list(bpy.data.materials):
    if m_ not in (wood, ink, hair, black): bpy.data.materials.remove(m_)
bpy.data.orphans_purge(do_recursive=True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D': q = area.spaces.active.region_3d; q.view_rotation = (1, 0, 0, 0); q.view_location = (.225, .13, 0); q.view_distance = .75; q.view_perspective = 'ORTHO'
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(out)); print('CHECK saved', out.name, [o.name for o in bpy.data.objects], [m.name for m in bpy.data.materials])
