"""The colours of the forest and the fog, for every scene at once.

  blender Placeholders.blend --background --python forest_look.py

Change the numbers below and run it again, or change them by hand in Placeholders.blend: the fog is the node group
"Forest fog", used by all forest materials. The scenes read this file, so they all follow.
"""
import bpy
FOG_STARTS = 15                                      # metres from the camera: nearer than this there is no fog at all
FOG_FULL = 36                                        # metres: from here on only fog is left
FOG_MOST = 1.0                                       # how much the fog covers there (0 nothing, 1 everything)
COLOURS = {                                          # in the light, in the shade
 'Forest floor': ('8FA857', '728C48'), 'Leaves': ('6BA548', '4C8239'), 'Leaves dark': ('508B3F', '3B6D33'), 'Fallen leaves': ('B7A24A', '94843F')}
def rgb(h): return (*[((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in bytes.fromhex(h)], 1)
g = bpy.data.node_groups.get('Forest fog')
if not g:
    g = bpy.data.node_groups.new('Forest fog', 'ShaderNodeTree'); g.interface.new_socket('Colour', in_out='INPUT', socket_type='NodeSocketColor'); g.interface.new_socket('Colour', in_out='OUTPUT', socket_type='NodeSocketColor')
    n = g.nodes; i = n.new('NodeGroupInput'); o = n.new('NodeGroupOutput'); c = n.new('ShaderNodeCameraData'); r = n.new('ShaderNodeMapRange'); m = n.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.name = 'Fog colour'; r.name = r.label = 'Fog distance'; r.interpolation_type = 'SMOOTHSTEP'
    for k, q in enumerate((c, i, r, m, o)): q.location = (k * 200, -150 if q is i else 0)
    l = g.links.new; l(c.outputs['View Distance'], r.inputs[0]); l(r.outputs[0], m.inputs[0]); l(i.outputs[0], m.inputs[6]); l(m.outputs[2], o.inputs[0])
r, m = g.nodes['Fog distance'], g.nodes['Fog colour']; g.use_fake_user = True
for k, v in ((1, FOG_STARTS), (2, FOG_FULL), (3, 0), (4, FOG_MOST)): r.inputs[k].default_value = v
for a in bpy.data.materials:
    t = a.node_tree; old = [n for n in t.nodes if n.type == 'MAP_RANGE'] if t else []
    if old and any(n.type == 'CAMERA' for n in t.nodes):              # the old fog of this material: replace it by the shared one
        x = next(l.to_node for l in old[0].outputs[0].links); m.inputs[7].default_value = x.inputs[7].default_value; q = t.nodes.new('ShaderNodeGroup'); q.node_tree = g; q.location = x.location
        came, went = x.inputs[6].links[0].from_socket, [l.to_socket for l in x.outputs[2].links]; t.links.new(came, q.inputs[0]); [t.links.new(q.outputs[0], s) for s in went]
        for n in [x, old[0]] + [n for n in t.nodes if n.type == 'CAMERA']: t.nodes.remove(n)
    if a.name in COLOURS:
        x = t.nodes['Mix']; light, shade = map(rgb, COLOURS[a.name]); x.inputs[7].default_value, x.inputs[6].default_value = (light, shade)
print('CHECK fog on:', sorted(a.name for a in bpy.data.materials if a.node_tree and any(n.type == 'GROUP' and n.node_tree == g for n in a.node_tree.nodes)))
for a in COLOURS: x = bpy.data.materials[a].node_tree.nodes['Mix']; print('CHECK', a, 'both ends free:', not x.inputs[6].is_linked, not x.inputs[7].is_linked)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile()
