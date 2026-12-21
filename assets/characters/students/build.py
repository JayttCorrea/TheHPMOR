"""Build a linked student library in a fresh Blender process. See README.md."""
import bpy as b, sys, json, math, random
from math import sin,cos,pi
from mathutils import Vector, Euler
from pathlib import Path

here=Path(__file__).resolve().parent
target=here/'Students.blend'
if target.exists():
    raise FileExistsError('Use an empty staging folder to preserve local edits.')
cast=json.loads((here/'cast.json').read_text(encoding='utf8'))
base=Path(sys.argv[sys.argv.index('--')+1])
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
with b.data.libraries.load(str(base)) as (available, selected):
    selected.objects=['GEO-body_male_stylized']
source=selected.objects[0].data
source.name='Student | shared anatomy'
def collection(name):
    c=b.data.collections.new(name)
    scene.collection.children.link(c)
    return c
def obj(name,data):
    o=b.data.objects.new(name,data)
    group.objects.link(o)
    return o
def material(color):
    m=b.data.materials.get(color)
    if not m:
        m=b.data.materials.new(color)
        m.diffuse_color=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=m.diffuse_color
        bs.inputs['Roughness'].default_value=.76
    return m

# Local offsets follow the source mesh. All students share this rest skeleton.
group=collection(cast[0]['name'])
arm=b.data.armatures.new('Student | common skeleton')
rig=obj('Rig',arm)
b.context.view_layer.objects.active=rig
rig.select_set(True)
b.ops.object.mode_set(mode='EDIT')
def bone(name,a,z,parent=None):
    e=arm.edit_bones.new(name)
    e.head=a
    e.tail=z
    if parent:
        e.parent=arm.edit_bones[parent]
bone('Root',(0,0,0),(0,0,.18))
bone('Pelvis',(0,0,.78),(0,0,.95),'Root')
bone('Spine',(0,0,.95),(0,0,1.18),'Pelvis')
bone('Chest',(0,0,1.18),(0,0,1.41),'Spine')
bone('Head',(0,0,1.435),(0,0,1.81),'Chest')
bone('Jaw',(0,-.06,1.56),(0,-.06,1.61),'Head')
for s,side in [(1,'.L'),(-1,'.R')]:
    bone('Smile'+side,(s*.035,-.14,1.54),(s*.035,-.14,1.56),'Head')
    bone('Upper arm'+side,(s*.18,0,1.37),(s*.317,.032,1.137),'Chest')
    bone('Forearm'+side,(s*.317,.032,1.137),(s*.395,-.005,.92),'Upper arm'+side)
    bone('Hand'+side,(s*.395,-.005,.92),(s*.4,-.03,.77),'Forearm'+side)
    bone('Thigh'+side,(s*.083,0,.835),(s*.085,-.025,.51),'Pelvis')
    bone('Shin'+side,(s*.085,-.025,.51),(s*.1,.01,.105),'Thigh'+side)
    bone('Foot'+side,(s*.1,.01,.105),(s*.11,-.145,.053),'Shin'+side)
    bone('Eye'+side,(s*.04066,-.0843,1.63),(s*.04066,-.1243,1.63),'Head')
    bone('Brow'+side,(s*.046,-.146,1.671),(s*.046,-.146,1.694),'Head')
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='STICK'
rig.show_in_front=True
# Vertex groups are shared by linked meshes. Keep their order identical.
def bind(o,weights):
    o.parent=rig
    bins={}
    for i,v in enumerate(o.data.vertices):
        for key,w in weights(*v.co).items():
            if w>0: bins.setdefault((key,round(w,4)),[]).append(i)
    for (key,w),ids in bins.items():
        g=o.vertex_groups.get(key) or o.vertex_groups.new(name=key)
        g.add(ids,w,'REPLACE')
    mod=o.modifiers.new('Student deformation','ARMATURE')
    mod.object=rig
    mod.use_deform_preserve_volume=True
    return o
def mix(a,z,t):
    t=min(1,max(0,t))
    return {a:1-t,z:t}
def spine(x,y,z):
    if z<1.1: return mix('Pelvis','Spine',(z-.9)/.17)
    return mix('Spine','Chest',(z-1.1)/.16)
def sleeve(x,y,z):
    side='.L' if x>0 else '.R'
    if z>1.27: return mix('Chest','Upper arm'+side,(abs(x)-.105)/.135)
    if z<1.01: return mix('Hand'+side,'Forearm'+side,(z-.878)/.1)
    return mix('Forearm'+side,'Upper arm'+side,(z-1.055)/.16)
def leg(x,y,z):
    side='.L' if x>0 else '.R'
    if z>.70:return mix('Thigh'+side,'Pelvis',(z-.72)/.16)
    if z<.21:return mix('Foot'+side,'Shin'+side,(z-.064)/.11)
    return mix('Shin'+side,'Thigh'+side,(z-.43)/.16)
def anatomy(x,y,z):
    if 1.46<z<1.61 and y<-.044:
        jaw=min(1,(1.61-z)/.065,(z-1.46)/.03,(-y-.044)/.06)
        smile=math.exp(-((abs(x)-.033)/.021)**2-((z-1.539)/.019)**2-((y+.147)/.031)**2)
        return {'Jaw':jaw*(1-smile),'Smile'+('.L' if x>0 else '.R'):smile,'Head':(1-jaw)*(1-smile)}
    if z>1.44 or (z>1.37 and abs(x)<.10):
        return mix('Chest','Head',(z-1.39)/.078)
    if abs(x)>.2 or (z>1.21 and abs(x)>.11):return sleeve(x,y,z)
    return leg(x,y,z) if z<.88 else spine(x,y,z)
def tint(o,color):
    if not o.data.materials:o.data.materials.append(material('838383'))
    o.material_slots[0].link='OBJECT'
    o.material_slots[0].material=material(color)
def smooth(m):
    for p in m.polygons:p.use_smooth=True
body=obj('Base',source)
smooth(source)
exposed=body.vertex_groups.new(name='Visible in uniform')
exposed.add([v.index for v in source.vertices if (v.co.z>1.355 and (abs(v.co.x)<.081 or v.co.z>1.46)) or
             (abs(v.co.x)>.32 and v.co.z<.955)],1,'REPLACE')
mask=body.modifiers.new('Hide covered anatomy','MASK')
mask.vertex_group=exposed.name
bind(body,anatomy)

# Each garment is an editable set of elliptical rings. Ring = z, x, y, half-width, depth.
shared=[]
def piece(name,V,F,color,driver='Head',sub=1,common=True):
    m=b.data.meshes.new(name)
    m.from_pydata(V,[],F)
    m.update()
    smooth(m)
    o=obj(name,m)
    bind(o,driver if callable(driver) else lambda *p:{driver:1})
    if sub:
        mod=o.modifiers.new('Smooth silhouette','SUBSURF')
        mod.levels=mod.render_levels=sub
    if common: shared.append((o,name,color))
    else:tint(o,color)
    return o
def loft(name,rings,color,driver='Head',n=20,common=True):
    V=[(x+a*cos(i*2*pi/n),y+d*sin(i*2*pi/n),z) for z,x,y,a,d in rings for i in range(n)]
    F=[tuple(reversed(range(n))),tuple(range(len(V)-n,len(V)))]
    for k in range(0,len(V)-n,n):
        for i in range(n):
            j=(i+1)%n
            F.append((k+i,k+j,k+n+j,k+n+i))
    return piece(name,V,F,color,driver,1,common)
def oval(name,centre,radii,color,driver='Head',rotation=(0,0,0),common=True):
    V=[];F=[]
    R=Euler(rotation).to_matrix()
    for j in range(11):
        a=pi*(.01+.98*j/10-.5)
        for i in range(16):
            t=pi*i/8
            V.append(Vector(centre)+R@Vector((radii[0]*cos(a)*cos(t),radii[1]*cos(a)*sin(t),radii[2]*sin(a))))
            if j:
                k=(j-1)*16
                u=(i+1)%16
                F.append((k+i,k+u,k+16+u,k+16+i))
    F.extend([tuple(reversed(range(16))),tuple(range(160,176))])
    return piece(name,V,F,color,driver,1,common)

coat='344B49'
cloth=material(coat)
nodes=cloth.node_tree.nodes
connect=cloth.node_tree.links.new
coords=nodes.new('ShaderNodeTexCoord')
noise=nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=12
noise.inputs['Detail'].default_value=2
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.interpolation='CONSTANT'
ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
for pos,col in [(0,'263936'),(.43,'344B43'),(.55,'41554A'),(.65,'4A5E49')]:
    element=ramp.color_ramp.elements.new(pos) if pos else ramp.color_ramp.elements[0]
    element.color=material(col).diffuse_color
coords.location=(-890,60)
noise.location=(-680,60)
ramp.location=(-400,60)
connect(coords.outputs['Object'],noise.inputs['Vector'])
connect(noise.outputs['Fac'],ramp.inputs['Fac'])
connect(ramp.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
dark='202C33'
leather='4C3631'
brass='E1B56A'
loft('Field coat',[(z,0,y,a,d) for z,y,a,d in [
(.76,-.01,.184,.132),(.77,-.01,.187,.134),(.87,-.008,.16,.128),(.96,-.02,.157,.137),
(1.01,-.02,.162,.139),(1.18,-.018,.194,.158),(1.33,0,.217,.15),
(1.40,0,.214,.124),(1.45,0,.135,.089),(1.46,0,.068,.065)]],coat,spine)
def band(name,z,w,d,h,c,driver=spine,x=0,y=-.01):
    loft(name,[(z+t*h,x,y,w,d) for t in (-.5,-.44,.44,.5)],c,driver)
band('Belt',.933,.171,.15,.064,leather,y=-.017)
band('Collar',1.44,.116,.107,.079,'team','Chest')
band('Collar piping',1.471,.118,.109,.012,dark,'Chest')
band('Hem',.79,.189,.137,.024,'team')
oval('Buckle',(0,-.17,.933),(.043,.012,.028),brass,spine)
for j in range(5):
    oval('Button '+str(j),(0,[-.165,-.174,-.177,-.168,-.15][j],1.018+j*.082),(.011,.009,.011),brass,spine)
for s,side in [(1,'.L'),(-1,'.R')]:
    loft('Sleeve'+side,[(z,s*x,y,w,d) for z,x,y,w,d in [
    (.90,.392,-.008,.057,.063),(.92,.392,-.008,.061,.066),(1.02,.36,.02,.075,.08),
    (1.12,.323,.034,.071,.079),(1.14,.319,.033,.082,.086),(1.20,.29,.02,.073,.079),
    (1.35,.203,.002,.092,.112),(1.407,.184,0,.084,.094),(1.434,.171,0,.04,.06)]],coat,sleeve)
    band('Cuff'+side,.928,.066,.07,.053,'team',sleeve,s*.39,-.004)
    oval('Epaulette'+side,(s*.201,0,1.419),(.087,.096,.031),'team',sleeve,(0,s*.46,0))
    oval('Shoulder stud'+side,(s*.155,-.038,1.46),(.01,.01,.007),brass,sleeve)
    band('Pouch'+side,.925,.049,.041,.111,'664A38',spine,s*.124,-.118)
    band('Pouch flap'+side,.951,.052,.044,.048,leather,spine,s*.124,-.118)
    oval('Snap'+side,(s*.124,-.162,.944),(.008,.005,.008),brass,spine)
    loft('Trouser'+side,[(z,s*x,y,w,d) for z,x,y,w,d in [
    (.21,.10,.02,.066,.071),(.29,.1,.016,.075,.08),(.32,.1,.01,.084,.09),
    (.36,.1,.01,.073,.081),(.48,.09,-.01,.073,.08),(.5,.09,-.017,.081,.088),
    (.53,.09,-.016,.075,.08),(.75,.086,-.008,.089,.105),(.86,.082,0,.09,.11)]],dark,leg)
    band('Boot shaft'+side,.205,.072,.082,.2,leather,leg,s*.101,.01)
    band('Boot trim'+side,.289,.077,.088,.042,dark,leg,s*.101,.01)
    oval('Boot'+side,(s*.107,-.05,.084),(.086,.164,.083),leather,'Foot'+side)
    band('Sole'+side,.026,.088,.167,.047,'181E23','Foot'+side,s*.107,-.05)
    oval('Eye'+side,(s*.04066,-.0843,1.63),(.0385,.037,.0385),'FFF6EA','Eye'+side)
    oval('Iris'+side,(s*.04066,-.120,1.631),(.017,.005,.018),'eyes','Eye'+side)
    oval('Pupil'+side,(s*.04066,-.124,1.631),(.009,.003,.011),'181722','Eye'+side)
    oval('Glint'+side,(s*.04066-.005,-.127,1.637),(.0038,.002,.0038),'FFFFFF','Eye'+side)
    oval('Brow'+side,(s*.046,-.144,1.668),(.035,.008,.006),'brows','Brow'+side,(0,0,-s*.28))
oval('Patch',(.095,-.138,1.274),(.053,.013,.054),dark,'Chest',(0,0,.39))
oval('Patch field',(.099,-.15,1.274),(.045,.006,.046),'team','Chest',(0,0,.39))

def badge(team):
    # Team shapes are linked across wearers, separate from the jacket.
    n={'Chaos':4,'Dragon':3,'Sunshine':16}[team]
    V=[(.103,-.157,1.274)]
    for i in range(n):
        a=2*pi*i/n
        r=.032 if n!=16 or i%2==0 else .017
        V.append((.103+r*sin(a),-.157+.38*r*sin(a),1.274+r*cos(a)))
    piece('Badge '+team,V,[(0,1+(i+1)%n,1+i) for i in range(n)],'FFF3CB','Chest',0,False)

def hair(row):
    style=row['style']
    c=row['hair']
    rng=random.Random(style)
    def lock(x,y,z,w,d,h,angle=0):
        oval('Lock',(x,y,z),(w,d,h),c,'Head',(0,angle,0),False)
    loft('Hair cap',[(1.535,0,.067,.075,.04),(1.59,0,.05,.132,.078),
         (1.665,0,.008,.144,.127),(1.708,0,-.014,.143,.155),
         (1.775,0,-.014,.121,.14),(1.818,0,-.012,.067,.09),
         (1.824,0,-.01,.016,.02)],c,common=False)
    if style=='curls':
        for j in range(13):
            t=pi*j/12
            for k in range(4):
                lock(.165*cos(t)+rng.uniform(-.018,.018),.145*sin(t)-.033,1.39+.103*k+rng.uniform(-.03,.03),.061,.075,.104,rng.uniform(-.48,.48))
        for s in (-1,1):
            for j in range(4):
                lock(s*(.035+.036*j),-.108+.009*j,1.768-j*.024,.046,.065,.098,-s*.65)
    if style in ('tousled','crop'):
        for i in range(9):
            x=(i-4)*.029
            a=rng.uniform(-.7,.7) if style=='tousled' else .67
            lock(x,-.134+4*x*x,1.731+rng.uniform(-.014,.024),.029,.044,.078 if style=='tousled' else .062,a)
        if style=='tousled':
            for i in range(10):
                lock(rng.uniform(-.109,.109),rng.uniform(-.06,.06),1.789,.025,.049,.084,rng.uniform(-1.2,1.2))
    if style=='sweep':
        for j in range(6):
            lock(-.05+j*.016,-.105+.014*j,1.744+.008*j,.123,.055,.047,-.32)
    if style=='short':
        lock(0,-.116,1.728,.124,.048,.044)
    if row.get('glasses'):
        for s in (-1,1):
            V=[];F=[]
            for i in range(48):
                a=i*pi/24
                for j in range(8):
                    t=j*pi/4
                    r=.043+.0036*cos(t)
                    V.append((s*.049+r*cos(a),-.161+.0036*sin(t),1.628+r*sin(a)))
                    k=i*8;u=(i+1)%48*8;v=(j+1)%8
                    F.append((k+j,k+v,u+v,u+j))
            piece('Round frame',V,F,dark,common=False)
            oval('Temple',(s*.11,-.086,1.634),(.004,.082,.004),dark,'Head',(0,0,-s*.25),False)
        oval('Bridge',(0,-.162,1.634),(.014,.005,.004),dark,common=False)

shared.append((body,'Base','skin'))
teams={'Chaos':'B44737','Dragon':'4389A1','Sunshine':'EFAE35'}
badges={}
for index,row in enumerate(cast):
    name=row['name']
    if index:
        group=collection(name)
        rig=obj(name+' rig',arm)
        rig.show_in_front=True
    rig.name=name+' | Pose'
    rig['Army']=row['army']
    scale=row['height']/1.8
    rig.scale=(scale*row['width'],scale,scale)
    rig.location.x=(index-(len(cast)-1)/2)*.868
    b.context.view_layer.update()
    rig.pose.bones['Head'].scale=(row['face']/row['width']**.62,1.04,1.05)
    rig.pose.bones['Jaw'].scale.x=row.get('jaw',1)
    row['brows']=row.get('brows',row['hair'])
    for s,side in [(1,'.L'),(-1,'.R')]:
        rig.pose.bones['Smile'+side].location.y=row.get('smile',0)
        pb=rig.pose.bones['Brow'+side]
        pb.rotation_mode='XYZ'
        pb.rotation_euler.z=s*row['brow']
    for template,key,c in shared:
        if index:
            o=template.copy()
            group.objects.link(o)
            o.parent=rig
            o.modifiers['Student deformation'].object=rig
        else:o=template
        o.name=name+' | '+key
        tint(o,teams[row['army']] if c=='team' else row.get(c,c))
    hair(row)
    team=row['army']
    if team in badges:
        o=badges[team].copy()
        group.objects.link(o)
        o.parent=rig
        o.modifiers['Student deformation'].object=rig
    else:
        badge(team)
        badges[team]=group.objects[-1]
    for o in group.objects:
        if not o.name.startswith(name+' | '):o.name=name+' | '+o.name
    rig.select_set(False)

group=collection('Studio | preview only')
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.38,.43,.54)
def aim(o,at):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,at,power,size):
    l=b.data.lights.new(name,'AREA')
    l.energy=power
    l.shape='DISK'
    l.size=size
    o=obj(name,l)
    o.location=at
    aim(o,(0,0,1))
light('Warm key',(-3,-4,5),370,4)
light('Soft fill',(3,-2,2.6),150,3)
light('Rim',(0,2,4),460,3)
cam=obj('Lineup',b.data.cameras.new('Lineup'))
cam.location=(0,-8,1.7)
aim(cam,(0,0,.765))
cam.data.type='ORTHO'
cam.data.ortho_scale=max(4.52,len(cast)*.9)
scene.camera=cam
m=b.data.meshes.new('Backdrop')
profile=[(-8,0),(1,0)]+[(1+sin(i*pi/24),1-cos(i*pi/24)) for i in range(1,13)]+[(2,8)]
m.from_pydata([(x,y,z) for y,z in profile for x in (-12,12)],[],[(i,i+1,i+3,i+2) for i in range(0,len(profile)*2-2,2)])
smooth(m)
tint(obj('Backdrop',m),'9DAFB7')
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.render.resolution_x=1800
scene.render.resolution_y=810
scene.render.resolution_percentage=100
scene.render.filepath='//Lineup.png'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active
        v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL'
        v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_camera_zoom=9
        v.region_3d.view_distance=4
b.context.view_layer.objects.active=b.data.objects[cast[0]['name']+' | Pose']
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
