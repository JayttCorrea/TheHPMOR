"""Build a linked student library in a fresh Blender process. See README.md."""
import bpy as b, bmesh, sys, json, math, random
import hashlib
from math import sin,cos,pi
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
from pathlib import Path

here=Path(__file__).resolve().parent
target=here/'Students.blend'
if target.exists():
    raise FileExistsError('Use an empty staging folder to preserve local edits.')
cast=json.loads((here/'cast.json').read_text(encoding='utf8'))
base=Path(sys.argv[sys.argv.index('--')+1])
hand_library=Path(sys.argv[sys.argv.index('--')+2])
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
# Map the established costume and rig landmarks onto the selected child proportions.
old_heights=(0,.12,.30,.51,.78,.95,1.18,1.37,1.435,1.48,1.81)
child_heights=(0,.105,.23,.39,.67,.855,1.06,1.235,1.31,1.365,1.80)
def interpolate(value, inputs, outputs):
    for i in range(len(inputs)-1):
        if value<=inputs[i+1] or i==len(inputs)-2:
            t=(value-inputs[i])/(inputs[i+1]-inputs[i])
            return outputs[i]+t*(outputs[i+1]-outputs[i])
def head_factor(z):
    return max(0,min(1,(z-1.40)/.08))
def arm_offset(x,z):
    return -.029*max(0,min(1,(abs(x)-.24)/.14))*max(0,min(1,(1.33-z)/.22))
def fit_point(x,y,z):
    k=head_factor(z)
    return (x*(1.16+.16*k),y*(1.17+.18*k)+arm_offset(x,z),
            interpolate(z,old_heights,child_heights))
def unfit_point(x,y,z):
    h=interpolate(z,child_heights,old_heights)
    k=head_factor(h)
    old_x=x/(1.16+.16*k)
    return old_x,(y-arm_offset(old_x,h))/(1.17+.18*k),h

b.ops.import_scene.gltf(filepath=str(base))
imported=[o for o in b.context.selected_objects if o.type=='MESH']
assert len(imported)==1, 'Expected the original single-mesh child GLB.'
original=imported[0]
source=original.data.copy()
source.name='Student | shared child anatomy'
source['Source']='Mint Girl Base Body Mesh (CC0)'
source['Source SHA256']=hashlib.sha256(base.read_bytes()).hexdigest()
points=[original.matrix_world @ v.co for v in source.vertices]
lo=Vector(tuple(min(v[i] for v in points) for i in range(3)))
hi=Vector(tuple(max(v[i] for v in points) for i in range(3)))
center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
factor=1.8/(hi.z-lo.z)
for vertex,point in zip(source.vertices,points):
    vertex.co=(point-center)*factor
b.data.objects.remove(original,do_unlink=True)
source.materials.clear()
# Weld imported UV-seam duplicates so sculpting and skinning remain continuous.
bm=bmesh.new()
bm.from_mesh(source)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.00001)
bm.to_mesh(source)
bm.free()
source.update()
# Preserve the selected blank face. Expression details are painted RGBA layers.
def gaussian(x,z,cx,cz,rx,rz):
    return math.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)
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
def bone(name,a,z,parent=None,native=False):
    e=arm.edit_bones.new(name)
    e.head=a if native else fit_point(*a)
    e.tail=z if native else fit_point(*z)
    if parent:
        e.parent=arm.edit_bones[parent]
bone('Root',(0,0,0),(0,0,.18))
bone('Pelvis',(0,0,.78),(0,0,.95),'Root')
bone('Spine',(0,0,.95),(0,0,1.18),'Pelvis')
bone('Chest',(0,0,1.18),(0,0,1.41),'Spine')
bone('Head',(0,0,1.435),(0,0,1.81),'Chest')
bone('Jaw',(0,-.065,1.405),(0,-.065,1.475),'Head',True)
for s,side in [(1,'.L'),(-1,'.R')]:
    bone('Smile'+side,(s*.041,-.166,1.421),(s*.041,-.166,1.445),'Head',True)
    bone('Upper arm'+side,(s*.18,0,1.37),(s*.317,.032,1.137),'Chest')
    bone('Forearm'+side,(s*.317,.032,1.137),(s*.395,-.005,.92),'Upper arm'+side)
    bone('Hand'+side,(s*.395,-.005,.92),(s*.4,-.03,.77),'Forearm'+side)
    bone('Thigh'+side,(s*.083,0,.835),(s*.085,-.025,.51),'Pelvis')
    bone('Shin'+side,(s*.085,-.025,.51),(s*.1,.01,.105),'Thigh'+side)
    bone('Foot'+side,(s*.1,.01,.105),(s*.11,-.145,.053),'Shin'+side)
    bone('Eye'+side,(s*.060,-.153,1.565),(s*.060,-.195,1.565),'Head',True)
    bone('Brow'+side,(s*.062,-.178,1.616),(s*.062,-.178,1.643),'Head',True)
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
exposed.add([v.index for v in source.vertices if
             v.co.z>1.295 and (abs(v.co.x)<.09 or v.co.z>1.35)],1,'REPLACE')
mask=body.modifiers.new('Hide covered anatomy','MASK')
mask.vertex_group=exposed.name
def child_weights(x,y,z):
    if z>1.35:
        return {'Head':1}
    return anatomy(*unfit_point(x,y,z))
bind(body,child_weights)
face_surface=BVHTree.FromPolygons([v.co for v in source.vertices],
                                  [tuple(p.vertices) for p in source.polygons])
def face_y(x,z):
    point,_,_,_=face_surface.ray_cast(Vector((x,-.5,z)),Vector((0,1,0)))
    return point.y if point else -.16

# Each garment is an editable set of elliptical rings. Ring = z, x, y, half-width, depth.
shared=[]
def piece(name,V,F,color,driver='Head',sub=1,common=True,native=False):
    m=b.data.meshes.new(name)
    m.from_pydata(V,[],F)
    m.update()
    smooth(m)
    o=obj(name,m)
    bind(o,driver if callable(driver) else lambda *p:{driver:1})
    if not native:
        for v in m.vertices:
            v.co=fit_point(*v.co)
    if sub:
        mod=o.modifiers.new('Smooth silhouette','SUBSURF')
        mod.levels=mod.render_levels=sub
    if common: shared.append((o,name,color))
    else:tint(o,color)
    return o
def loft(name,rings,color,driver='Head',n=20,common=True,sheet=True):
    V=[(x+a*cos(i*2*pi/n),y+d*sin(i*2*pi/n),z) for z,x,y,a,d in rings for i in range(n)]
    F=[] if sheet else [tuple(reversed(range(n))),tuple(range(len(V)-n,len(V)))]
    for k in range(0,len(V)-n,n):
        for i in range(n):
            j=(i+1)%n
            F.append((k+i,k+j,k+n+j,k+n+i))
    result=piece(name,V,F,color,driver,1,common)
    if sheet:result.data['Construction']='Open, single-surface cloth'
    return result
def oval(name,centre,radii,color,driver='Head',rotation=(0,0,0),common=True,native=False):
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
    return piece(name,V,F,color,driver,1,common,native)

# Reuse the detailed hands from the earlier library for grips and gestures.
# The selected source's simplified hands stay in the non-destructive body mask.
with b.data.libraries.load(str(hand_library)) as (available,selected):
    selected.objects=['GEO-body_male_stylized']
hand_source=selected.objects[0].data
for s,side in [(1,'.L'),(-1,'.R')]:
    indices=[v.index for v in hand_source.vertices if s*v.co.x>.30 and v.co.z<.985]
    remap={index:i for i,index in enumerate(indices)}
    faces=[tuple(remap[i] for i in polygon.vertices) for polygon in hand_source.polygons
           if all(i in remap for i in polygon.vertices)]
    hand=piece('Hand'+side,[hand_source.vertices[i].co.copy() for i in indices],
               faces,'skin',anatomy,0)
    hand.data['Source']='Blender Studio Human Base Meshes v1.4.1 (CC0)'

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

# Single-layer clothing: the source body is hidden underneath. All hem edges
# remain open and the garments have no Solidify modifier or thickness.
coat_obj=loft('Field coat',[(z,0,y,a,d) for z,y,a,d in [
(.76,-.01,.166,.114),(.78,-.01,.168,.116),(.87,-.008,.146,.113),
(.96,-.02,.143,.119),(1.01,-.02,.147,.122),(1.18,-.018,.176,.142),
(1.33,0,.195,.130),(1.40,0,.191,.109),(1.45,0,.124,.082),(1.46,0,.068,.065)]],coat,spine)
def band(name,z,w,d,h,c,driver=spine,x=0,y=-.01):
    return loft(name,[(z+t*h,x,y,w,d) for t in (-.5,-.44,.44,.5)],c,driver)
belt=band('Belt',.933,.154,.133,.057,leather,y=-.017)
band('Collar',1.44,.108,.096,.063,'team','Chest')
band('Collar piping',1.469,.110,.098,.010,dark,'Chest')
band('Hem',.786,.17,.119,.020,'team')

def mesh_surface(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices],
                               [tuple(p.vertices) for p in o.data.polygons])
coat_surface=mesh_surface(coat_obj)
belt_surface=mesh_surface(belt)
def onto(surface,x,z,offset=.004):
    hit,_,_,_=surface.ray_cast(Vector((x,-.7,z)),Vector((0,1,0)))
    return hit.y-offset if hit else -.18
def flat_disc(name,surface,center,rx,rz,color,shape=24,common=True,driver='Chest',offset=.005):
    x,z=center
    V=[(x,onto(surface,x,z,offset),z)]
    for i in range(shape):
        a=2*pi*i/shape
        xx=x+rx*sin(a); zz=z+rz*cos(a)
        V.append((xx,onto(surface,xx,zz,offset),zz))
    return piece(name,V,[(0,1+(i+1)%shape,1+i) for i in range(shape)],color,driver,0,common,True)
flat_disc('Buckle',belt_surface,(0,fit_point(0,0,.933)[2]),.038,.019,brass,driver='Spine')
for j in range(5):
    flat_disc('Button '+str(j),coat_surface,(0,fit_point(0,0,1.018+j*.080)[2]),.010,.010,brass,driver='Spine')

for s,side in [(1,'.L'),(-1,'.R')]:
    loft('Sleeve'+side,[(z,s*x,y,w,d) for z,x,y,w,d in [
        (.90,.392,-.008,.050,.053),(.92,.392,-.008,.054,.055),(1.02,.36,.02,.062,.067),
        (1.12,.323,.034,.065,.067),(1.14,.319,.033,.068,.072),(1.20,.29,.02,.064,.069),
        (1.35,.203,.002,.082,.095),(1.385,.164,0,.065,.078),(1.401,.107,0,.047,.057)]],coat,sleeve)
    band('Cuff'+side,.928,.060,.061,.044,'team',sleeve,s*.39,-.004)
    loft('Epaulette'+side,[(1.349,s*.204,0,.085,.098),(1.375,s*.176,0,.075,.089),
                          (1.399,s*.108,0,.050,.060)],'team',sleeve,n=20)
    loft('Trouser'+side,[(z,s*x,y,w,d) for z,x,y,w,d in [
        (.21,.10,.02,.060,.064),(.29,.1,.016,.065,.070),(.32,.1,.01,.072,.076),
        (.36,.1,.01,.067,.073),(.48,.09,-.01,.064,.071),(.5,.09,-.017,.072,.078),
        (.53,.09,-.016,.069,.074),(.75,.081,-.008,.073,.087),(.86,.077,0,.073,.093)]],dark,leg)
    band('Boot shaft'+side,.205,.067,.077,.20,leather,leg,s*.101,.01)
    band('Boot trim'+side,.289,.070,.081,.035,dark,leg,s*.101,.01)
    loft('Boot'+side,[(z,s*.107,y,w,d) for z,y,w,d in [
        (.015,-.050,.082,.159),(.040,-.050,.083,.159),
        (.085,-.052,.080,.152),(.116,-.015,.072,.105),(.145,.008,.063,.072)]],
        leather,'Foot'+side)
    band('Sole'+side,.024,.085,.163,.037,dark,'Foot'+side,s*.107,-.05)
flat_disc('Patch',coat_surface,(.108,fit_point(0,0,1.274)[2]),.053,.052,dark,offset=.007)
flat_disc('Patch field',coat_surface,(.108,fit_point(0,0,1.274)[2]),.043,.042,'team',offset=.010)

def badge(team):
    n={'Chaos':4,'Dragon':3,'Sunshine':16}[team]
    x=.108
    z=fit_point(0,0,1.274)[2]
    V=[(x,onto(coat_surface,x,z,.016),z)]
    for i in range(n):
        a=2*pi*i/n
        r=.030 if n!=16 or i%2==0 else .016
        xx=x+r*sin(a);zz=z+r*cos(a)
        V.append((xx,onto(coat_surface,xx,zz,.016),zz))
    return piece('Badge '+team,V,[(0,1+(i+1)%n,1+i) for i in range(n)],'FFF3CB','Chest',0,False,True)

# Face overlays are UV-mapped zero-thickness surfaces following the shared head.
def set_uv(o,coords):
    layer=o.data.uv_layers.new(name='Texture UV')
    for loop in o.data.loops:
        layer.data[loop.index].uv=coords[loop.vertex_index]
def face_decal(name,x,z,w,h,role):
    V=[];F=[];UV=[]
    n=13
    for j in range(n):
        for i in range(n):
            u=i/(n-1);v=j/(n-1)
            xx=x+w*(u-.5);zz=z+h*(v-.5)
            V.append((xx,face_y(xx,zz)-.0027,zz));UV.append((u,v))
            if i and j:
                k=(j-1)*n+i-1
                F.append((k,k+1,k+n+1,k+n))
    o=piece(name,V,F,role,'Head',0,True,True)
    set_uv(o,UV)
    o.data['Construction']='Single-surface texture decal'
    return o
face_decal('Eye.L',.060,1.578,.111,.116,'eye_l')
face_decal('Eye.R',-.060,1.578,.111,.116,'eye_r')
face_decal('Mouth',0,1.426,.126,.100,'mouth')
face_decal('Nose detail',0,1.498,.066,.101,'nose')

def texture_material(label,filename,rig=None,control=None,tint_color=None,tile_count=1):
    mat=b.data.materials.new(label)
    mat.diffuse_color=(.7,.7,.7,1)
    mat.surface_render_method='DITHERED'
    tree=mat.node_tree
    nodes=tree.nodes
    links=tree.links
    shader=nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.90
    image_node=nodes.new('ShaderNodeTexImage')
    image_node.name='Editable RGBA texture'
    image_node.image=b.data.images.load(str(here/'textures'/filename),check_existing=True)
    image_node.image.pack()
    image_node.extension='CLIP'
    uv=nodes.new('ShaderNodeTexCoord')
    if control:
        scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(1/tile_count,1,1)
        links.new(uv.outputs['UV'],scale.inputs[0])
        add=nodes.new('ShaderNodeVectorMath');add.operation='ADD'
        offset=nodes.new('ShaderNodeCombineXYZ')
        driver=offset.inputs['X'].driver_add('default_value').driver
        driver.type='SCRIPTED'
        variable=driver.variables.new();variable.name='state'
        variable.targets[0].id=rig;variable.targets[0].data_path='["'+control+'"]'
        driver.expression='min(max(floor(state),0),3)/4'
        links.new(offset.outputs[0],add.inputs[1]);links.new(scale.outputs[0],add.inputs[0])
        links.new(add.outputs[0],image_node.inputs['Vector'])
    else:
        links.new(uv.outputs['UV'],image_node.inputs['Vector'])
    if tint_color:
        rgb=nodes.new('ShaderNodeMixRGB');rgb.blend_type='MULTIPLY'
        rgb.inputs[0].default_value=1
        rgb.inputs[2].default_value=material(tint_color).diffuse_color
        links.new(image_node.outputs['Color'],rgb.inputs[1]);links.new(rgb.outputs[0],shader.inputs['Base Color'])
    else:
        links.new(image_node.outputs['Color'],shader.inputs['Base Color'])
    links.new(image_node.outputs['Alpha'],shader.inputs['Alpha'])
    return mat
def apply_material(o,mat):
    if not o.data.materials:o.data.materials.append(material('838383'))
    o.material_slots[0].link='OBJECT'
    o.material_slots[0].material=mat

def hair(row):
    style=row['style'];rng=random.Random(style)
    scalp=texture_material(row['name']+' scalp','hair_scalp.png',tint_color=row['hair'])
    strands=texture_material(row['name']+' hair cards','hair_cards.png',tint_color=row['hair'])
    V=[];F=[];UV=[]
    rings=10; segments=48
    for j in range(rings):
        t=j/(rings-1)
        for i in range(segments+1):
            a=2*pi*i/segments
            front={'crop':1.46,'tousled':1.48,'curls':1.32,'sweep':1.42,'short':1.30}[style]
            edge=1.90+(front-1.90)*cos(a)
            edge=min(edge,2.28)
            if style=='curls':edge+=.26*(1-cos(a))/2
            angle=.02+t*edge
            V.append((.204*sin(angle)*sin(a),.005-.224*sin(angle)*cos(a),1.595+.239*cos(angle)))
            UV.append((i/segments,1-t))
            if j and i:
                k=(j-1)*(segments+1)+i-1
                F.append((k,k+1,k+segments+2,k+segments+1))
    cap=piece('Hair scalp sheet',V,F,'FFFFFF','Head',1,False,True)
    set_uv(cap,UV);apply_material(cap,scalp)
    def ribbon(name,points,widths):
        V=[];UV=[];F=[]
        for i,(x,y,z) in enumerate(points):
            t=i/(len(points)-1)
            for j in range(5):
                u=j/4
                V.append((x+(u-.5)*widths[i],y+.014*(2*u-1)**2,z))
                UV.append((u,1-t))
                if i and j:
                    k=(i-1)*5+j-1
                    F.append((k,k+1,k+6,k+5))
        o=piece(name,V,F,'FFFFFF','Head',1,False,True)
        set_uv(o,UV);apply_material(o,strands)
        o.data['Construction']='Single-sided alpha hair card'
    # Crown and fringe cards keep the original five silhouettes.
    if style in ('crop','tousled','sweep','short','curls'):
        count=10 if style in ('tousled','curls') else 8
        for i in range(count):
            x=(i-(count-1)/2)*.035
            shift={'crop':.035,'tousled':rng.uniform(-.054,.054),'sweep':.085,
                   'short':.007,'curls':.026 if x>0 else -.026}[style]
            edge=1.66+(.045 if style=='short' else 0)+.14*abs(x)
            if style=='sweep':edge+=.12*(x+.1)
            if style=='crop':edge+=.06*x
            if style=='tousled':edge+=rng.uniform(-.018,.035)
            ribbon('Fringe card %02d'%i,[(x*.58,-.095,1.817),(x*.88,-.179,1.793),
                (x+shift*.35,-.231+.35*x*x,1.730),(x+shift,-.220+.40*x*x,edge)],
                [.057,.082,.072,.018])
    if style=='tousled':
        # Swept spikes are rooted on the cap and continue into the fringe.
        for i in range(5):
            x=(i-2)*.055
            ribbon('Swept tuft %02d'%i,[(x*.7,-.06,1.826),(x,-.13,1.826),
                    (x+rng.uniform(-.025,.025),-.19,1.79),
                    (x+rng.uniform(-.032,.032),-.22,1.69+rng.uniform(-.025,.02))],
                    [.080,.083,.061,.016])
    if style=='curls':
        for s in (-1,1):
            for i in range(9):
                a=(i/8)*pi*.85
                y=.005+.138*cos(a)
                x=s*(.153+.038*sin(a))
                ribbon('Long card %s %02d'%(s,i),[(s*.095,y*.62,1.785),(x,y,1.661),
                    (x+s*.068,y-.012,1.550),(x+s*.025,y-.025,1.465),
                    (x+s*.075,y-.030,1.375),(x+s*.032,y-.040,1.285),
                    (x+s*.075,y-.040,1.235+rng.uniform(-.024,.035))],
                    [.075,.097,.111,.103,.112,.088,.023])
        for s in (-1,1):
            for i in range(3):
                x=s*(.125+.037*i)
                ribbon('Face-framing card %s %02d'%(s,i),[(s*.06,-.13,1.80),
                    (x,-.17,1.70),(x+s*.048,-.145,1.58),(x+s*.015,-.122,1.49),
                    (x+s*.060,-.107,1.40),(x+s*.021,-.098,1.31),
                    (x+s*.049,-.09,1.235)], [.075,.100,.103,.092,.097,.08,.018])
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
    for control,description in [
        ('Eye L','0 Open, 1 Blink, 2 Squint, 3 Glance'),
        ('Eye R','0 Open, 1 Blink, 2 Squint, 3 Glance'),
        ('Mouth','0 Smile, 1 Open, 2 Frown, 3 Surprise')]:
        rig[control]=0
        rig.id_properties_ui(control).update(min=0,max=3,description=description)
    scale=row['height']/1.8
    rig.scale=(scale*row['width'],scale,scale)
    rig.location.x=(index-(len(cast)-1)/2)*.99
    b.context.view_layer.update()
    rig.pose.bones['Head'].scale=(row['face']/row['width']**.62,1.04,1.05)
    rig.pose.bones['Jaw'].scale.x=row.get('jaw',1)
    row['brows']=row.get('brows',row['hair'])
    row['lips']=''.join(f'{round(int(row["skin"][i:i+2],16)*f):02X}' for i,f in zip((0,2,4),(.61,.46,.46)))
    row['lip_highlight']=''.join(f'{round(int(row["skin"][i:i+2],16)*f):02X}' for i,f in zip((0,2,4),(.97,.76,.75)))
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
        if c in ('eye_l','eye_r'):
            control='Eye L' if c=='eye_l' else 'Eye R'
            apply_material(o,texture_material(name+' '+control,name.lower()+'_eyes.png',rig,control,tile_count=4))
        elif c=='mouth':
            apply_material(o,texture_material(name+' Mouth','mouth.png',rig,'Mouth',tile_count=4))
        elif c=='nose':
            apply_material(o,texture_material(name+' Nose detail','nose.png'))
        else:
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
cam.data.ortho_scale=max(5.22,len(cast)*1.04)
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
