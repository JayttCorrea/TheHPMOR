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
for key in ['Base','Field coat','Boot.L','Brow.R','Cuff.R','Sleeve.L']:
    assert len({o.data for o in parts(key)})==1,key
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
