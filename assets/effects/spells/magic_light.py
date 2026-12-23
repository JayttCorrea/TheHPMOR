"""Lets the toon materials show coloured light, so a red spell paints faces, clothes and trees red for a moment.

  blender "Child Base.blend" --background --python magic_light.py        (also for Wands.blend and Placeholders.blend)

It adds one node group, "Magic light", at the end of every material. White sunlight looks exactly as before; only coloured
lamps add colour. A scene can also have a property "Magic dusk" (0 to 1): the world gets darker, spells do not.
Characters are linked to Child Base.blend, so all of them follow. Safe to run again.
"""
import bpy
SKIP = ('Core', 'Flame', 'Glow', 'Goggles', 'Green glass', 'Magic', 'Purple', 'Rain', 'Shield', 'Wall', 'Label')
MOST = .64                                           # how much a very strong coloured lamp covers the own colour of a thing
g = bpy.data.node_groups.get('Magic light') or bpy.data.node_groups.new('Magic light', 'ShaderNodeTree'); g.use_fake_user = True; g.nodes.clear()
if not g.interface.items_tree:
    for n, d in (('Colour', 'INPUT'), ('Light', 'INPUT'), ('Colour', 'OUTPUT')): q = g.interface.new_socket(n, in_out=d, socket_type='NodeSocketColor'); d == 'INPUT' and setattr(q, 'default_value', (0, 0, 0, 1))
N, L = g.nodes.new, g.links.new
def math(op, a, b):
    m = N('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)): L(v, m.inputs[i]) if hasattr(v, 'links') else setattr(m.inputs[i], 'default_value', v)
    return m.outputs[0]
def vec(op, a, b, k=None):
    m = N('ShaderNodeVectorMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is not None: L(v, m.inputs[i]) if hasattr(v, 'links') else setattr(m.inputs[i], 'default_value', v)
    if k is not None: L(k, m.inputs['Scale']) if hasattr(k, 'links') else setattr(m.inputs['Scale'], 'default_value', k)
    return m.outputs[0]
def mix(f, a, b):
    m = N('ShaderNodeMix'); m.data_type = 'RGBA'; L(f, m.inputs[0]); L(a, m.inputs[6]); L(b, m.inputs[7]); return m.outputs[2]
i, o = N('NodeGroupInput'), N('NodeGroupOutput'); s = N('ShaderNodeSeparateColor'); L(i.outputs['Light'], s.inputs[0]); r, gr, b = s.outputs
low = math('MINIMUM', math('MINIMUM', r, gr), b); high = math('MAXIMUM', math('MAXIMUM', r, gr), b); much = math('SUBTRACT', high, low); c = N('ShaderNodeCombineXYZ'); [L(low, x) for x in c.inputs]
hue = vec('SCALE', vec('SUBTRACT', i.outputs['Light'], c.outputs[0]), None, math('DIVIDE', 1, math('MAXIMUM', much, .001)))
tones = math('MULTIPLY', math('SUBTRACT', 1, math('POWER', 2.718, math('MULTIPLY', much, -1.8))), MOST)      # smooth, like real light: strong near the lamp, then less and less
burnt = math('MULTIPLY', math('MINIMUM', math('MAXIMUM', math('SUBTRACT', much, 1.2), 0), 3), .22); w = N('ShaderNodeCombineXYZ'); [L(burnt, x) for x in w.inputs]      # very near the lamp everything turns white
a = N('ShaderNodeAttribute'); a.attribute_type = 'VIEW_LAYER'; a.attribute_name = 'Magic dusk'
night = mix(a.outputs['Fac'], i.outputs['Colour'], vec('MULTIPLY', i.outputs['Colour'], (.20, .25, .42)))
L(mix(tones, night, vec('ADD', vec('ADD', vec('SCALE', i.outputs['Colour'], None, .45), vec('SCALE', hue, None, .60)), w.outputs[0])), o.inputs[0])
for k, n in enumerate(g.nodes): n.location = (k % 7 * 190, -(k // 7) * 220)
done = []
for m in bpy.data.materials:
    t = m.node_tree
    if m.library or not t or m.name.startswith(SKIP) or any(n.type == 'GROUP' and n.node_tree == g for n in t.nodes): continue
    e = [n for n in t.nodes if n.type == 'EMISSION']
    if len(e) != 1: continue
    e = e[0]; q = t.nodes.new('ShaderNodeGroup'); q.node_tree = g; q.label = 'Magic light'; q.location = (e.location.x - 40, e.location.y - 180)
    if e.inputs[0].is_linked: t.links.new(e.inputs[0].links[0].from_socket, q.inputs['Colour'])
    else: q.inputs['Colour'].default_value = e.inputs[0].default_value
    lit = [n for n in t.nodes if n.type == 'SHADERTORGB' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type == 'BSDF_DIFFUSE']
    if lit: t.links.new(lit[0].outputs[0], q.inputs['Light'])
    t.links.new(q.outputs[0], e.inputs[0]); done.append(m.name)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(); print('CHECK magic light added to', len(done), 'materials')
