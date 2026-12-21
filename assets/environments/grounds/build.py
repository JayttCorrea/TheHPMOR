"""Run in a fresh Blender process. See README.md."""
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from grounds import *

target=root/'Grounds.blend'
if target.exists():
    raise FileExistsError('Build in an empty staging directory to preserve your edits.')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('Sky')
scene.world.color=(.22,.28,.34)
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.render.resolution_x,scene.render.resolution_y=1680,1200
scene.render.resolution_percentage=100
layers={}
def obj(group,name,data,at):
    if group not in layers:
        layers[group]=bpy.data.collections.new(group)
        scene.collection.children.link(layers[group])
    o=bpy.data.objects.new(name,data)
    layers[group].objects.link(o)
    o.location=at
    return o

def point(x,y,z):
    return (x-castle[0],castle[1]-y,z)

def mesh(group,name,V,F,color):
    m=bpy.data.meshes.new(name)
    origin=Vector(V[0])
    m.from_pydata([Vector(p)-origin for p in V],[],F)
    m.update()
    mat=bpy.data.materials.get(color)
    if not mat:
        mat=bpy.data.materials.new(color)
        mat.diffuse_color=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        if mat.node_tree is None:
            mat.use_nodes=True
        shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=mat.diffuse_color
        shader.inputs['Roughness'].default_value=.92
    m.materials.append(mat)
    return obj(group,name,m,origin)

def solid(V,F,ring,z,h,scale=1):
    k,n=len(V),len(ring)
    cx,cy=np.mean(ring,axis=0)
    for a,d in [(1,z),(scale,z+h)]:
        V.extend(point(cx+(x-cx)*a,cy+(y-cy)*a,d) for x,y in ring)
    F.extend([tuple(range(k,k+n)),tuple(reversed(range(k+n,k+2*n)))])
    for i in range(n):
        j=(i+1)%n
        F.append((k+j,k+i,k+n+i,k+n+j))

def block(group,name,ring,z,h,color,scale=1):
    V,F=[],[]
    solid(V,F,ring,z,h,scale)
    return mesh(group,name,V,F,color)

# Sample the signed distance from the shore. Heights are relative to lake level.
step=5
Y,X=np.mgrid[0:height+1:step,0:width+1:step].astype(float)
wet=np.zeros_like(X,dtype=bool)
dist=np.full_like(X,1e9)
for (a,b),(c,d) in zip(lake,lake[1:]+lake[:1]):
    u,v=c-a,d-b
    if v:
        wet ^= ((b>Y)!=(d>Y)) & (X<a+(Y-b)*u/v)
    t=np.clip(((X-a)*u+(Y-b)*v)/(u*u+v*v),0,1)
    dist=np.minimum(dist,(X-a-u*t)**2+(Y-b-v*t)**2)
dist=np.sqrt(dist)
relief=22+6*np.sin(X/105)*np.cos(Y/90)+32*np.clip((X-1440)/620,0,1)
plateau=np.clip(2.1-(((X-1030)/183)**4+((Y-810)/122)**4)**.25,0,1)
plateau=plateau**2*(3-2*plateau)
Z=(1-plateau)*relief*np.minimum(dist/130,1)+plateau*52*np.minimum(dist/25,1)
field=np.clip(4-3*np.hypot((X-pitch[0])/77,(Y-pitch[1])/110),0,1)
Z=Z*(1-field)+21*field
Z[wet]=-np.minimum(12,dist[wet]*.55)
rows,cols=Z.shape
def ground(x,y):
    i,j=min(int(x/step),cols-2),min(int(y/step),rows-2)
    s,t=x/step-i,y/step-j
    return (1-t)*((1-s)*Z[j,i]+s*Z[j,i+1])+t*((1-s)*Z[j+1,i]+s*Z[j+1,i+1])
terrain=mesh('01 Landscape','Hills and lake bed',list(zip(X.ravel()-castle[0],castle[1]-Y.ravel(),Z.flat)),
    [(i,i+cols,i+cols+1,i+1) for i in range(cols*(rows-1)) if i%cols!=cols-1],'abb574')
for f in terrain.data.polygons:
    f.use_smooth=True
mesh('01 Landscape','Great Lake',[point(x,y,0) for x,y in [(0,0),(0,height),(width,height),(width,0)]],[(0,1,2,3)],'357988')

def route(name,pts,r,color,offset=0.55,group='02 Paths'):
    curve=bpy.data.curves.new(name,'CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=r
    curve.bevel_resolution=1
    coords=[]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        count=int(hypot(c-a,d-b)/4)+1
        coords.extend((a+(c-a)*i/count,b+(d-b)*i/count) for i in range(count))
    coords.append(pts[-1])
    s=curve.splines.new('POLY')
    s.points.add(len(coords)-1)
    for p,(x,y) in zip(s.points,coords):
        p.co=(*point(x,y,ground(x,y)+offset if offset!=None else 1),1)
    o=obj(group,name,curve,(0,0,0))
    o.scale.z=.2
    for p in s.points:
        p.co.z*=5
    curve.materials.append(bpy.data.materials[color])
    return o
def box(x,y,w,d):
    return [(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]
shell='03 Castle exterior'
sites='04 Grounds and village'
for name,x,y,w,d,h in buildings:
    group=shell if h>=30 else sites
    z=ground(x,y)
    ring=box(x,y,w,d)
    block(group,name,ring,z-4,h+4,'e7cb99')
    block(group,name+' roof',ring,z+h,h*.3,'88cacc' if name.startswith('Glass') else 'a95237',.6)
for i,(x,y,r,h) in enumerate(towers):
    ring=oval(x,y,r,r)[::5]
    block(shell,'Tower '+str(i+1),ring,44,h+8,'e7cb99')
    block(shell,'Spire '+str(i+1),ring,52+h,r*1.8,'365469',.02)
for name,pts in roads.items():
    route(name,pts,4 if 'road' in name else 2,'e7cb99')
route('Railway',rail,2,'365469')
route('West boundary',wall[:4],2,'365469',2)
route('Forest boundary',wall[4:],2,'365469',2)
route('Boat crossing',boats,1,'e7cb99',None,'06 Guides').hide_render=True
x,y=pitch
z=max(ground(a,b) for a,b in oval(x,y,75,108))+1
block(sites,'Pitch',oval(x,y,73,106),z-18,18,'68934f')
for i,(a,b) in enumerate(oval(x,y,73,106)[::5]):
    block(sites,'Stand %02d'%i,box(a,b,14,16),z-8,23,'a95237' if i%2 else '365469')
for i,(a,b) in enumerate(oval(x,y,57,91)[::20]):
    block(sites,'Pitch marker '+str(i),box(a,b,2,2),z,12,'e7cb99')
for i,(x,y,w,h) in enumerate(clearings):
    guide=obj('06 Guides','ABC'[i]+' - '+['Duel','Potion','Chase'][i],None,point(x,y,ground(x,y)+2))
    guide.empty_display_type='CIRCLE'
    guide.scale=(w,h,1)

for i,color in enumerate(['345e43','547849','6c8948','3c6c50']):
    V,F=[],[]
    for x,y,h in trees[i::4]:
        r=h*.39
        solid(V,F,[(x+r*cos(j*pi/3),y+r*sin(j*pi/3)) for j in range(6)],ground(x,y)-2,h+2,.06)
    mesh('05 Trees','Canopy '+str(i+1),V,F,color)
x,y=willow
block('05 Trees','Willow trunk',box(x,y,5,5),ground(x,y)-1,15,'a95237')
block('05 Trees','Whomping Willow',oval(x,y,21,21),ground(x,y)+6,18,'889b42',.43)
sun=bpy.data.lights.new('Afternoon','SUN')
sun.energy=2.7
obj('07 Views','Afternoon',sun,(0,0,400)).rotation_euler=(.45,-.5,-.2)
def camera(name,at,look,size):
    data=bpy.data.cameras.new(name)
    data.type='ORTHO'
    data.ortho_scale=size
    data.clip_end=6000
    o=obj('07 Views',name,data,at)
    o.rotation_euler=(Vector(look)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return o
scene.camera=camera('Atlas',(50,60,2600),(50,60,0),2180)
camera('From the lake',(600,-1500,900),(40,80,32),870)
camera('Forest study',(810,-380,670),(680,280,30),840)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.clip_end=8000
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=9
        space.region_3d.view_distance=1450
assert all(abs(ground(x,y)-52)<.01 for x,y,r,h in towers)
print('Trees',len(trees),'Objects',len(scene.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
