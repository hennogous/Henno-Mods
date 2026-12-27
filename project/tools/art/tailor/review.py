"""Blender 5.1 study of the Standard Tailor. All coordinates in district model units.
Run after prepare.py. Author in house space and place once, including all yard props.
"""
import json
import sys
import math
from math import cos, sin, pi, radians
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix
from runpy import run_path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
W = Path(sys.argv[sys.argv.index("--")+1])
mode = sys.argv[-1]
assembled=(W.name=='assembled')
revised=(W/'site.json').exists()
spec = json.loads(((W/'site.json') if revised else (HERE / "study.json")).read_text())
origin = Vector(spec["origin"])
yaw = radians(spec["yaw"])
place = Matrix.Translation(origin) @ Matrix.Rotation(yaw, 4, 'Z')
A = 'CSC_TAILORS_Tailor'
job = json.loads((W / 'bases.json').read_text())
job["output"] = str(W)
Inspector = run_path(str(HERE.parents[1] / 'blender/csc_model/references/render.py'))['Inspector']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc['stage'] = 'Standard • review assembly. Studio and site excluded.'
def collection(name):
    col = bpy.data.collections.new(name)
    sc.collection.children.link(col)
    return col

walls = collection('01   Worked')
shell = collection('02   Shell')
construction = collection('03   Construction')
damage = collection('04   Pillaged')
stock = collection('06   Tailoring and orders')
yard = collection('07   Saved cobbles and yard')
studio = collection('08   Studio • no export')
site = collection('09   Quarter • review only')
section = walls
root = bpy.data.objects.new('Tailor   /   Standard study',None)
sc.collection.objects.link(root)
root.matrix_world = place
root.empty_display_size = 3

w=W
M={}
def paint(label,sheet,rect,tint):
    mat=bpy.data.materials.new(label)
    mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(*tint,1)
    return mat,rect
def mesh(name,verts,faces,mat,uv=None,bev=0,group=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    ob=bpy.data.objects.new(name,data)
    (group or section).objects.link(ob)
    ob.parent=root
    material,(u,v,x,y)=M[mat]
    data.materials.append(material)
    return ob

def box(name,center,dims,mat='timber',bev=.14,rot=0):
    x,y,z=[s*.5 for s in dims]
    ob=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
        (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
        [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,bev=bev)
    ob.location=center
    ob.rotation_euler.z=radians(rot)
    return ob

def shader(lit,service=False):
    m=bpy.data.materials.new("Tailor • "+("Occupied" if lit else "Unlit"))
    m.use_nodes=True
    m.use_backface_culling=True
    nt=m.node_tree
    def node(t,x,y):
        a=nt.nodes.new("ShaderNode"+t)
        a.location=(x,y)
        return a
    def link(a,b):
        nt.links.new(a,b)
    def map_image(name,uv,y):
        if service and name=="B":name="B_2"
        img=node("TexImage",-880,y)
        img.image=bpy.data.images.load(str(w/"maps"/(name+".png")),check_existing=True)
        if name not in ("B","B_2","E"):
            img.image.colorspace_settings.name="Non-Color"
        img.image.pack()
        img.label=name
        img.extension='EXTEND'
        coords=node("UVMap",-1350,y)
        coords.uv_map=uv
        if uv=="UV3":
            link(coords.outputs[0],img.inputs[0])
        else:
            local=node("VectorMath",-1110,y)
            local.operation="MULTIPLY_ADD"
            local.inputs[1].default_value=(2,2,1)
            local.inputs[2].default_value=(-1,-1,0)
            link(coords.outputs[0],local.inputs[0])
            link(local.outputs[0],img.inputs[0])
        return img.outputs[0]
    bs=nt.nodes.get("Principled BSDF")
    bs.inputs["Specular IOR Level"].default_value=.155
    rgb=map_image("B","UV1",650)
    if mode in ('paint','paint2'):
        link(rgb,bs.inputs["Base Color"])
        bs.inputs["Specular IOR Level"].default_value=0
        bs.inputs["Roughness"].default_value=1
    else:
        ao=map_image("AO","UV2",340)
        mix=node("MixRGB",-405,510)
        mix.blend_type="MULTIPLY"
        mix.inputs[0].default_value=.84
        link(rgb,mix.inputs[1])
        link(ao,mix.inputs[2])
        link(mix.outputs[0],bs.inputs["Base Color"])
        nm=node("NormalMap",-340,80)
        nm.uv_map="UV1"
        nm.inputs[0].default_value=.56
        link(map_image("N","UV1",40),nm.inputs["Color"])
        link(nm.outputs[0],bs.inputs["Normal"])
        inv=node("Invert",-320,-240)
        link(map_image("G","UV1",-260),inv.inputs[1])
        link(inv.outputs[0],bs.inputs["Roughness"])
        link(map_image("M","UV1",-560),bs.inputs["Metallic"])
        if lit:
            link(map_image("E","UV3",-860),bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value=0
    # Cull back faces in Cycles too, including the inward view through the door.
    geo=node("NewGeometry",110,550)
    clear=node("BsdfTransparent",130,-270)
    cut=node("MixShader",390,200)
    link(geo.outputs["Backfacing"],cut.inputs[0])
    link(bs.outputs[0],cut.inputs[1])
    link(clear.outputs[0],cut.inputs[2])
    out=nt.nodes.get("Material Output")
    out.location=(660,200)
    link(cut.outputs[0],out.inputs[0])
    return m


def add(g, raw, mat):
    m=bpy.data.meshes.new(raw["name"])
    vs=raw["vertices"]
    m.from_pydata([v["position"] for v in vs],[],[f[:3] for f in raw["triangles"]])
    m.update()
    assert not m.validate(verbose=True)
    for k in ["uv","uv2","uv3"]:
        layer=m.uv_layers.new(name=k.upper() if k!="uv" else "UV1")
        for l in m.loops:
            u,v=vs[l.vertex_index][k]
            layer.data[l.index].uv=(u,1-v)
    m.uv_layers.active_index=0
    for polygon in m.polygons:
        polygon.use_smooth=True
    m.normals_split_custom_set_from_vertices([v["normal"] for v in vs])
    m.materials.append(mat)
    o=bpy.data.objects.new(raw["name"],m)
    g.objects.link(o)
    return o



service=mode in ('service','03','05','06','paint2','save-service')
if assembled and 'standard' in sys.argv:service=False
day=None if assembled else shader(True,service)
matt=None if assembled else shader(False,service)
cart_mat=shader(False,True) if (W/'maps/B_2.png').exists() else matt
pivots={} if assembled else json.loads((W/'placements.json').read_text())
decoded=json.loads((W/'native.json').read_text()) if not assembled and mode not in ('paint','paint2','save') else {}
for data in ([] if assembled else json.loads((W/'models.json').read_text())):
    name=data['asset_id']
    col={A:walls,A+'_CON+PIL':shell,'TailorStock':construction,'TailorBreakage':damage}.get(name,stock)
    for raw in data['meshes']:
        raw['vertices']=[dict(position=v[:3],normal=v[3:6],uv=v[12:14],uv2=v[14:16],uv3=v[16:18]) for v in raw['vertices']]
        ob=add(col,decoded.get(name,raw) if mode!='save' else raw,day if col==walls else matt)
        if name.endswith('_Kiosk') and spec.get('canted_bay'):
            ob.active_material=matt
        elif name.endswith(('_Cart','_Kiosk')):
            ob.active_material=cart_mat
            ob.hide_render=ob.hide_viewport=not service
        ob['source']=name+'.fgx'
        if name in pivots:
            x,y,z,d=pivots[name]
            ob.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(radians(d),4,'Z')
if mode in ('save','states','save-service'):
    material=bpy.data.materials.new('Pillage_Construction_01')
    material.use_nodes=True
    nodes=material.node_tree.nodes
    img=nodes.new("ShaderNodeTexImage")
    img.image=bpy.data.images.load(str(W/'scaffolds.png'))
    material.node_tree.links.new(img.outputs[0],nodes['Principled BSDF'].inputs[0])
    add(construction,json.loads((W/'scaffold.json').read_text()),material)
def display(state):
    for group in [walls,shell,construction,damage,stock]:
        group.hide_viewport=group.hide_render=group not in {'Worked':[walls,stock],'Construction':[shell,construction],'Pillaged':[shell,damage]}[state]
display('Worked')
inspect=Inspector(job,'sv')
def move(ob,col):
    for old in list(ob.users_collection):old.objects.unlink(ob)
    col.objects.link(ob)
def native(asset,T,group,only=None):
    key=next(k for k,d in job['assets'].items() if d['id']==asset)
    old=job["assets"][key]
    if only:
        job["assets"][key]=dict(old,attachments=[],models=[dict(m,groups=[g for g in m['groups'] if g['mesh']==only]) for m in old['models']])
    count=len(inspect.objects)
    inspect.assemble(key,T,root=True)
    job["assets"][key]=old
    obs=inspect.objects[count:]
    for ob in obs:
        move(ob,group)
        if group in (stock,yard):
            local=place.inverted()@ob.matrix_world
            ob.parent=root
            ob.matrix_basis=local
        if ob.active_material.get("card"):
            inv=ob.matrix_world.inverted()
            for v in ob.data.vertices:
                p=ob.matrix_world@v.co
                p.z=(p.z-24.09 if ob.name.startswith('TailorCourt') else .055+len(inspect.objects)*.0004)
                v.co=inv@p
            ob.visible_shadow=False
    return obs
def court(folder):
    # Project the overlapping receivers in native draw order.
    data=json.loads((folder/'court.json').read_text())
    raw=data['meshes'][0]
    raw['vertices']=[dict(position=v[:3],normal=v[3:6],uv=v[12:14],uv2=v[14:16],uv3=v[16:18]) for v in raw['vertices']]
    if mode!='save' and (folder/'native.json').exists():
        raw=json.loads((folder/'native.json').read_text()).get(data['asset_id'],raw)
    for vertex in raw['vertices']:vertex['position'][2]-=24.09
    m=bpy.data.materials.new('Tailor | circular stone courses')
    m.use_nodes=True
    m['card']=True
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(folder/'Textures'/(A+'_Cobbles_B.png')))
    tex.image.pack()
    nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
    bs.inputs['Roughness'].default_value=.92
    obj=add(yard,raw,m)
    obj.visible_shadow=False
    return obj


def prop(name,point,scale,yaw):
    native(name,place@Matrix.Translation(point)@Matrix.Rotation(radians(yaw),4,'Z')@Matrix.Scale(scale,4),stock)
if assembled:
    native(A+('_2' if service else ''),Matrix.Identity(4),walls)
else:
    prop('CSC_ALL_Workbench_Wide',(15,-49,.22),1.1,-3)

    if revised:
        prop('CSC_ALL_Barrel_Classical_Worked',(-52,-20+spec['storage_shift'],.24),.47,0)
        prop('DIS_COM_Crate',(-42,-20+spec['storage_shift'],.05),.44,6)
        prop('CSC_TAILORS_Basket',(-35,-21.4,.28),.205,25)
    else:
        prop('CSC_ALL_Barrel_Classical_Worked',(-36.4,-19.4,.24),.47,0)
        prop('DIS_COM_Crate',(-5,-19,.05),.44,6)
        prop('CSC_TAILORS_Basket',(5,-19,.28),.205,25)
    if revised:
        court(W)
    else:
        native(A,Matrix.Identity(4),yard,'CSC_ALL_Stage_3_Cobble')
    # Neutral studio earth and calibrated daylight.
M['ground']=paint('Studio earth',None,(0,0,1,1),tint=(.29,.34,.19))
section=studio
ground=box('Ground   /   review only',(0,0,-1),(2600,2600,2),'ground',0)
sc.world=bpy.data.worlds.new('Studio sky')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.82,.88,1,1)
bg.inputs[1].default_value=.77
bpy.ops.object.light_add(type='SUN',location=(300,-495,720))
sun=bpy.context.object
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3
sun.data.angle=radians(12)
sun.data.color=(1,.91,.8)
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.name='Gameplay angle'
cam.data.type='ORTHO'
cam.data.clip_end=5000
sc.camera=cam
sc.render.engine='CYCLES'
sc.cycles.samples=3
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.cycles.transparent_max_bounces=16
sc.render.image_settings.file_format='PNG'
sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
sc.view_settings.exposure=-.25
sc.render.film_transparent=False
center=place@Vector((0,-11,34))
def frame(target,delta,span,w,h):
    cam.location=Vector(target)+Vector(delta)
    cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler() if delta[1] else (0,0,0)
    cam.data.ortho_scale=span
    sc.render.resolution_x=w
    sc.render.resolution_y=h
def render(title,target=center,delta=(0,-980,834),span=194,w=940,h=800):
    frame(target,delta,span,w,h)
    sc.render.filepath=str(W/(title+'.png'))
    bpy.ops.render.render(write_still=True)

bpy.context.view_layer.update()

if mode=='paint2':
    render('Paint-Service',center+Vector((7,-12,5)),(108,-1000,620),208,900,820)
if mode=='paint':
    render('Paint-scale',span=310,w=380,h=298)
    render('Paint',center+Vector((0,0,9)),(108,-1000,620),194,1100,950)
    render('Paint-corner',center,(850,-430,270),190,848,720)
if mode in ('03','05','06'):
    from mathutils.bvhtree import BVHTree
    from xml.etree import ElementTree as ET
    def geometry(ob):
        ob.data.calc_loop_triangles()
        return [tuple(ob.matrix_world @ v.co) for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles]
    def tree(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True)
    layout='CSC_TAILORS_Classical_Base_'+mode
    for asset in [layout,'CSC_TAILORS_Textile_Workshop']+(['CSC_TAILORS_Fashion_House'] if mode in ('05','06') else []):
        obs=native(asset+('_2' if assembled and service and asset!=layout else ''),Matrix.Identity(4),site)
        if assembled and revised:
            for o in obs:
                # Preview the neighbouring Workshop and base move only here.
                if asset.endswith('Textile_Workshop') and '_Cart' not in o.get('ae_asset',''):
                    o.matrix_world=Matrix.Translation((17,-169,0))@Matrix.Rotation(radians(20),4,'Z')@Matrix.Translation((-17,169,0))@o.matrix_world
                if 'newAttachmentPoint_21/' in o.get('ae_semantic_path','') and 'Tree_B_Sm' in o.get('ae_asset',''):
                    o.location+=Vector((12,4,0))
    rows=ET.parse(HERE.parents[3]/"Civ Supply Chains/ArtDefs/CSC_Landmarks.artdef").findall('./m_RootCollections/Element/Element')
    tint=next(row.find("./m_Fields/m_Values/Element/m_ParamName[@text='TintColor']/..") for row in rows if row.find("m_Name[@text='DISTRICT_CSC_TAILORS_QUARTER']") is not None)
    for mat in bpy.data.materials:
        if not mat.node_tree or not mat.node_tree.nodes.get('TintMask'):continue
        nt=mat.node_tree
        red=nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(nt.nodes['TintMask'].outputs['Color'],red.inputs[0])
        base=nt.nodes['Principled BSDF'].inputs['Base Color']
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY'
        mix.inputs[2].default_value=(*[float(tint.findtext("m_"+c))/255 for c in "rgb"],1)
        nt.links.new(red.outputs['Red'],mix.inputs[0])
        nt.links.new(base.links[0].from_socket,mix.inputs[1])
        nt.links.new(mix.outputs[0],base)
    bpy.context.view_layer.update()
    v=[];f=[];ids=[]
    for group in (walls,stock):
        for ob in group.objects:
            if ob.active_material.get("card"):continue
            a,r=geometry(ob)
            f.extend([tuple(i+len(v) for i in tri) for tri in r])
            v.extend(a);ids.extend([ob.name]*len(r))
    body=tree(v,f)
    hits={}
    for ob in site.objects:
        if ob.active_material.get("card") or 'Donkey' in ob.name:continue
        a,r=geometry(ob)
        overlaps=body.overlap(tree(a,r))
        if overlaps:hits[ob.name]=sorted(set(ids[t[0]] for t in overlaps))
    vs=np.array(v)
    print("Contact",hits,"Bounds",vs.min(0),vs.max(0),flush=True)
    # Native Pantry guide follows the art team's review-only convention.
    raw=json.loads((W/'hex.json').read_text())
    pts=[Vector(p['position']) for p in raw['meshes'][0]['vertices'][:6]]
    floor=mesh('Pantry Hex • review only',pts,[(5,4,3,2,1,0)],'ground',group=site)
    floor.parent=None
    floor['review_only']=True
    ground.hide_render=True
    report={'layout':layout,'bounds':[vs.min(0).tolist(),vs.max(0).tolist()],'static_intersections':hits}
    if (W/('poses'+mode[-1]+'.npz')).exists():
        poses=np.load(W/('poses'+mode[-1]+'.npz'))
        for label,idx in [('body','faces'),('load','bfaces')]:
            points=poses[label]@np.array(Matrix.Rotation(radians(48),3,'Z')).T+[9,-160,0]
            tests=[];overlaps=[]
            for frame_no,pose in enumerate(points):
                if (pose.max(0)<vs.min(0)).any() or (pose.min(0)>vs.max(0)).any():continue
                tests.append(frame_no)
                if body.overlap(tree(pose.tolist(),poses[idx].tolist())):overlaps.append(frame_no)
            report[label]={'poses':len(points),'narrow_checks':len(tests),'intersections':overlaps}
    (W/('site-'+mode+'.json')).write_text(json.dumps(report,indent=2))
    print(report,flush=True)
    if revised and assembled and mode=='03':
        prefix='Service' if service else 'Standard'
        render(prefix+'-Plan',place@Vector((0,-8,0)),(0,0,980),240,800,800)
        render(prefix+'-Day',place@Vector((-3,-12,37)),(0,-980,834),211,1050,878)
        render(prefix+'-Pair',(-85,-100,32),(0,-980,834),438,1280,828)
        frame(place@Vector((-3,-12,37)),(0,-980,834),211,1050,878)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(W/(prefix+'.blend')),compress=True)
        sys.exit(0)
    render('Quarter-'+mode,(0,0,16),(0,-980,834),710,1120,900)
    render('Plot-'+mode,center,(0,-980,834),240,800,700)
    render('Overhead-'+mode,place@Vector((0,-18,0)),(0,0,980),245,800,800)
    if assembled and mode=='06':
        marks=[ob for ob in walls.objects if ob.active_material.get('card') and 'Organic' in ob.name]
        print('Wear cards', [o.name for o in marks],flush=True)
        for ob in marks:ob.hide_render=True
        render('Without-wear',center,(0,-980,834),240,800,700)
        render('Without-wear-plan',place@Vector((0,-18,0)),(0,0,980),245,800,800)
    sys.exit(0)


hero=(center+Vector((0,0,9)),(108,-1000,620),194,1100,950)
if spec.get('canted_bay'):
    hero=(place@Vector((8,-14,44)),(108,-1000,620),198,1100,950)
if mode in ('save','save-service'):
    bpy.context.preferences.filepaths.save_version=0
    frame(*hero)
    bpy.ops.file.pack_all()
    tag='Tailor-16' if spec.get('canted_bay') else ('Tailor-15' if A+'_Kiosk' in pivots else ('Tailor-13' if revised else 'Tailor-08'))
    bpy.ops.wm.save_as_mainfile(filepath=str(W/(tag+('-Service' if service else '')+'.blend')),compress=True)
if mode=='service':
    render('Service',center+Vector((7,-12,5)),(108,-1000,620),208,1000,910)
    render('Service-Road',center,(0,-980,834),212,900,800)
    render('Cart',(-100,-72,9) if revised else (-120,-92,9),(0,-990,770),55,568,488)
if mode=='states':
    render('Scale',span=310,w=380,h=298)
    render('Worked',*hero)
    render('Gameplay')
    for state in ['Construction','Pillaged']:
        display(state)
        render(state,*hero)
    display('Worked')
    bg.inputs[0].default_value=(.19,.28,.59,1)
    bg.inputs[1].default_value=.31
    sun.data.energy=.38
    sun.data.color=(.55,.65,1)
    day.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=2.3
    render('Night',*hero)
if mode=='corners':
    for name,delta in [('Shop',(810,-460,196)),('Return',(480,940,416)),('Rear',(-840,520,320)),('Landing',(-830,-620,226)),('Ground',(288,-990,102))]:
        render(name,center,delta,185,782,712)
    display('Pillaged')
    render('Shell-open',center,(688,-950,350),191,875,780)
    render('Shell-back',center,(-840,610,281),195,824,714)

if mode=='relief':
    for name,p in [('East',(630,-240,265)),('West',(-600,-420,340))]:
        sun.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
        for strength,label in [(0,'Off'),(.56,'On')]:
            for mat in (day,matt):
                next(n for n in mat.node_tree.nodes if n.type=='NORMAL_MAP').inputs[0].default_value=strength
            render(name+'-'+label,*hero[:3],720,612)

