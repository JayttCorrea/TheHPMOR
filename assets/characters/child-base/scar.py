"""Harry's scar: a branching bolt on the forehead. The inside is Harry's own skin; only the outline glows red.

  blender "../harry/Harry.blend" --background --python scar.py            adds it, if it is not there yet
  blender "../harry/Harry.blend" --background --python scar.py -- again   draws it again from the points below

Harry Scar        the line, not drawn itself. In Edit Mode, move its points (snapping: Face Project). Alt+S on a point makes it wider or narrower
Harry Scar glow   the red around it. It follows the line by itself
Glow              Object Properties > Custom Properties of "Harry Scar glow": 1 = normal, 0 = gone
"""
import bpy, random, sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
# The front of the forehead, in thousandths of the 1.9 high figure: sideways from the middle (+ is Harry's left), and up from height 1.74
MAIN = [(36, 115), (28, 107), (35, 97), (23, 82), (29, 67), (9, 50), (14, 35), (1, 19), (5, 7), (-3, -18)]
SIDE = [[(23, 82), (7, 78), (-7, 67), (-18, 68), (-33, 50), (-43, 53), (-55, 35)], [(-18, 68), (-22, 82), (-33, 85)], [(-33, 50), (-32, 35), (-40, 25)],
        [(29, 67), (47, 63), (57, 50), (73, 48), (83, 35), (98, 33), (110, 18)], [(57, 50), (67, 58), (83, 63), (92, 72)], [(73, 48), (74, 35), (67, 22)],
        [(9, 50), (-7, 44), (-15, 30), (-26, 26)], [(1, 19), (17, 10), (22, -2)]]
THICK, REACH = .0026, .017                    # half width of the skin inside the main line, and how far the red goes
RED = 'E8405F'
def linear(h): return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)

def on_head(o, rig):                          # moves with the head bone
    b = rig.data.bones['head']; o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()

def red():                                    # its own light: the same in sun and shade
    m = bpy.data.materials.new('Scar glow'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes, t.links; m.diffuse_color = linear(RED); m.surface_render_method = 'BLENDED'; m.use_transparency_overlap = False
    def math(op, a, b, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for k, v in enumerate((a, b)): L.new(v, n.inputs[k]) if hasattr(v, 'node') else setattr(n.inputs[k], 'default_value', v)
        return n.outputs[0]
    def value(kind, name): n = N.new('ShaderNodeAttribute'); n.attribute_type = kind; n.attribute_name = name; return n.outputs['Fac']
    away = value('GEOMETRY', 'away')           # 0 at the edge of the line, 1 where the red ends, less than 0 inside the line
    soft = math('POWER', math('SUBTRACT', 1, away, True), 1.8); outside = math('GREATER_THAN', away, 0); see = math('MULTIPLY', math('MULTIPLY', soft, outside), value('OBJECT', 'Glow'), True)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = linear(RED); e.label = 'Colour'; mix = N.new('ShaderNodeMixShader'); L.new(see, mix.inputs[0]); L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], mix.inputs[1]); L.new(e.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0]); return m

def follow():                                 # marks each point of the forehead piece with how far it is from the edge of the line
    g = bpy.data.node_groups.new('Scar glow', 'GeometryNodeTree'); g.is_modifier = True; I = g.interface; I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Line', in_out='INPUT', socket_type='NodeSocketObject')
    for n, v in (('Width', THICK), ('Reach', REACH)): x = I.new_socket(n, in_out='INPUT', socket_type='NodeSocketFloat'); x.default_value = v; x.min_value = .0001; x.subtype = 'DISTANCE'
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links; a, z = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); new = lambda kind: N.new('GeometryNode' + kind)
    def math(op, a_, b_=0.):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a_, b_)): L.new(v, n.inputs[k]) if hasattr(v, 'node') else setattr(n.inputs[k], 'default_value', v)
        return n.outputs[0]
    o = new('ObjectInfo'); o.transform_space = 'RELATIVE'; L.new(a.outputs['Line'], o.inputs[0]); line = o.outputs['Geometry']
    keep = new('StoreNamedAttribute'); keep.data_type = 'FLOAT'; keep.domain = 'POINT'; keep.inputs['Name'].default_value = 'wide'; L.new(line, keep.inputs[0]); L.new(new('InputRadius').outputs[0], next(i for i in keep.inputs if i.name == 'Value' and i.enabled))
    cut = new('SubdivideCurve'); cut.inputs['Cuts'].default_value = 12; L.new(keep.outputs[0], cut.inputs[0]); wire = new('CurveToMesh'); L.new(cut.outputs[0], wire.inputs[0]); wire = wire.outputs[0]
    def away():
        p = new('Proximity'); p.target_element = 'EDGES'; L.new(wire, p.inputs[0]); return p.outputs['Distance']
    far = new('DeleteGeometry'); far.domain = 'FACE'; L.new(a.outputs[0], far.inputs[0]); L.new(math('GREATER_THAN', away(), math('MULTIPLY', a.outputs['Reach'], 1.5)), far.inputs['Selection']); fine = new('SubdivideMesh'); fine.inputs['Level'].default_value = 2; L.new(far.outputs[0], fine.inputs[0])       # fine only where it is needed
    w = N.new('GeometryNodeInputNamedAttribute'); w.data_type = 'FLOAT'; w.inputs[0].default_value = 'wide'; pick = new('SampleNearest'); L.new(wire, pick.inputs[0]); s = new('SampleIndex'); s.data_type = 'FLOAT'; s.domain = 'POINT'; L.new(wire, s.inputs[0]); L.new(w.outputs[0], next(i for i in s.inputs if i.name == 'Value' and i.enabled)); L.new(pick.outputs[0], s.inputs['Index'])
    edge = math('DIVIDE', math('SUBTRACT', away(), math('MULTIPLY', next(i for i in s.outputs if i.enabled), a.outputs['Width'])), a.outputs['Reach'])
    out = new('StoreNamedAttribute'); out.data_type = 'FLOAT'; out.domain = 'POINT'; out.inputs['Name'].default_value = 'away'; L.new(fine.outputs[0], out.inputs[0]); L.new(edge, next(i for i in out.inputs if i.name == 'Value' and i.enabled)); L.new(out.outputs[0], z.inputs[0]); return g

def add(rig, body, home, name='Harry', again=False):
    for n in (f'{name} Scar', f'{name} Scar glow'):
        if n in bpy.data.objects:
            if not again: return False
            bpy.data.objects.remove(bpy.data.objects[n])
    if again: bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    old = {m: m.show_viewport for m in body.modifiers}
    for m in old: m.show_viewport = m.type == 'SUBSURF'
    bpy.context.view_layer.update(); me = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; co = [v.co.copy() for v in me.vertices]; skin = BVHTree.FromPolygons(co, [p.vertices[:] for p in me.polygons])
    for m, on in old.items(): m.show_viewport = on
    bpy.context.view_layer.update()
    def spot(x, z, lift): q, n, _, _ = skin.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); return q + n * lift if q else None
    # ---- the line
    dice = random.Random(7); c = bpy.data.curves.new(f'{name} Scar', 'CURVE'); c.dimensions = '3D'
    for pts, a, b in [(MAIN, 1.1, .5), *((s, .62, .22) for s in SIDE)]:
        way = []
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]): k = dice.uniform(-.16, .16); way += [(x0, z0), ((x0 + x1) / 2 - (z1 - z0) * k, (z0 + z1) / 2 + (x1 - x0) * k)]        # one small kink in every stretch
        way.append(pts[-1]); s = c.splines.new('POLY'); s.points.add(len(way) - 1)
        for i, (p, (x, z)) in enumerate(zip(s.points, way)): p.co = (*spot(x / 1000, 1.74 + z / 1000, .0012), 1); p.radius = a + (b - a) * i / (len(way) - 1)
    line = bpy.data.objects.new(f'{name} Scar', c); home.objects.link(line); on_head(line, rig)
    # ---- the glow: a fine piece of the forehead just above the skin
    W, H, step = (-.085, .135), (1.700, 1.885), .0024; nx, nz = int((W[1] - W[0]) / step), int((H[1] - H[0]) / step); P = [spot(W[0] + i * step, H[0] + j * step, .0012) for j in range(nz) for i in range(nx)]
    m = bpy.data.meshes.new(f'{name} Scar glow'); faces = [f for f in ((j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)) if all(P[v] for v in f)]; used = {v: k for k, v in enumerate(sorted({v for f in faces for v in f}))}; m.from_pydata([P[v] for v in used], [], [[used[v] for v in f] for f in faces]); m.materials.append(red())
    for f in m.polygons: f.use_smooth = True
    glow = bpy.data.objects.new(f'{name} Scar glow', m); home.objects.link(glow); on_head(glow, rig); k = glow.modifiers.new('Follow the scar', 'NODES'); k.node_group = follow(); ids = {i.name: i.identifier for i in k.node_group.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}
    for n, v in (('Line', line), ('Width', THICK), ('Reach', REACH)): getattr(k.properties.inputs, ids[n]).value = v
    glow['Glow'] = 1.; glow.id_properties_ui('Glow').update(min=0, max=1, soft_min=0, soft_max=1, default=1., description='1 = normal, 0 = gone'); glow.property_overridable_library_set('["Glow"]', True)
    glow.hide_select = False; bpy.context.view_layer.update(); return True
if __name__ == '__main__':
    name = 'Harry'; again = 'again' in sys.argv; new = add(bpy.data.objects[f'{name} rig'], bpy.data.objects[f'{name} Body'], bpy.data.collections[f'{name} hair and accessories'], name, again)
    if new: bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile()
    print('CHECK scar', 'made' if new else 'was already there')
