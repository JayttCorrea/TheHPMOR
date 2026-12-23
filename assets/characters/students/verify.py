"""Check the saved library in memory. Do not save the test scene."""
import bpy as b, json
from pathlib import Path
from mathutils import Vector
rows=json.loads(Path(b.data.filepath).with_name('cast.json').read_text(encoding='utf8'))
def parts(key):
    return [b.data.objects[r['name']+' | '+key] for r in rows]
rigs=parts('Pose')
assert len({o.data for o in rigs})==1
assert len({o.pose.bones['Hand.L'].as_pointer() for o in rigs})==len(rows)
assert not b.data.libraries
for row,rig in zip(rows,rigs):
    for o in b.data.collections[row['name']].objects:
        if o!=rig:
            assert o.parent==rig and o.modifiers['Student deformation'].object==rig,o.name
    assert any('Badge '+row['army'] in o.name for o in b.data.collections[row['name']].objects)
for key in ['Base','Field coat','Boot.L','Cuff.R','Sleeve.L','Eye.L','Eye.R','Mouth','Hand.L','Hand.R']:
    assert len({o.data for o in parts(key)})==1,key
base=parts('Base')[0].data
assert base.get('Source')=='Mint Girl Base Body Mesh (CC0)'
assert base.get('Source SHA256')=='7453aa44b5b26bab7da0187d7ff0ec9fbe82f55d53b6b5189a822f4c83b76774'
assert 9700<len(base.vertices)<13500
from collections import Counter
for key in ['Field coat','Sleeve.L','Sleeve.R','Trouser.L','Trouser.R','Boot.L','Boot.R']:
    mesh=parts(key)[0].data
    edges=Counter(tuple(sorted(edge)) for face in mesh.polygons for edge in face.edge_keys)
    assert 1 in edges.values(),key  # open garment edges
    assert all(not any(m.type=='SOLIDIFY' for m in o.modifiers) for o in parts(key))
for key in ['Eye.L','Eye.R','Mouth']:
    materials=[o.material_slots[0].material for o in parts(key)]
    assert len(set(materials))==len(rows)
    for o,mat in zip(parts(key),materials):
        assert mat.node_tree.animation_data.drivers
        assert mat.node_tree.nodes['Editable RGBA texture'].image.packed_file
        target=mat.node_tree.animation_data.drivers[0].driver.variables[0].targets[0]
        assert target.id==o.parent
def texture_offset(o):
    combine=next(n for n in o.material_slots[0].material.node_tree.nodes if n.type=='COMBXYZ')
    return combine.inputs['X'].default_value
rigs[0]['Eye L']=2
rigs[0]['Mouth']=3
rigs[0].update_tag()
b.context.scene.frame_set(2)
b.context.view_layer.update()
assert abs(texture_offset(parts('Eye.L')[0])-.5)<.001
assert abs(texture_offset(parts('Mouth')[0])-.75)<.001
assert abs(texture_offset(parts('Eye.R')[0]))<.001
assert abs(texture_offset(parts('Eye.L')[1]))<.001
rigs[0]['Eye L']=0
rigs[0]['Mouth']=0
rigs[0].update_tag()
b.context.scene.frame_set(1)
for rig in rigs:
    hair=[o for o in rig.children if 'card' in o.name.lower()]
    assert hair
    for o in hair:
        shader=o.material_slots[0].material.node_tree.nodes.get('Principled BSDF')
        assert shader.inputs['Alpha'].is_linked
def snapshot(key):
    b.context.view_layer.update()
    deps=b.context.evaluated_depsgraph_get()
    return [(o.matrix_world @ o.evaluated_get(deps).data.vertices[0].co).copy() for o in parts(key)]
start=snapshot('Field coat')
v=parts('Field coat')[0].data.vertices[0]
old=v.co.copy()
v.co.x+=.02
v.id_data.update()
assert all((a-z).length>.001 for a,z in zip(start,snapshot('Field coat')))
v.co=old
v.id_data.update()
start=snapshot('Cuff.L')
for i,rig in enumerate(rigs):
    p=rig.pose.bones['Forearm.L']
    p.rotation_mode='XYZ'
    p.rotation_euler.x=.65
    moved=[j for j,(a,z) in enumerate(zip(start,snapshot('Cuff.L'))) if (a-z).length>.005]
    assert moved==[i],moved
    p.rotation_euler.x=0
print('Verified shared edit, local poses, bindings and badges.',len(rigs),'students,',len(rigs[0].data.bones),'bones,',sum(m.users==len(rigs) for m in b.data.meshes),'meshes with one user per student.')
print('Verified shared source mesh:',len(base.vertices),'vertices,',len(base.polygons),'faces.')
