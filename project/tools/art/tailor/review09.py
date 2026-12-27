"""Blender study. Run with -- WORK/assembled standard|service 03 after study09.py."""
from pathlib import Path
import sys
S=Path(sys.argv[sys.argv.index('--')+1]).parent
here=Path(__file__).with_name('review.py')
alt=sys.argv[-2]=='service'
# Reuse the same assembled neighbours, native material setup, camera and sunlight.
__file__=str(here)
src=here.read_text(encoding="utf-8").split("    v=[];f=[];ids=[]")[0]
src=src.replace("service=mode in ('service','03','05','06','paint2','save-service')","service=alt").replace("if assembled and asset!=layout","if alt and asset!=layout")
exec(compile(src,str(here),"exec"))
raw=json.loads((W/'hex.json').read_text())
pts=[Vector(p['position']) for p in raw['meshes'][0]['vertices'][:6]]
floor=mesh('Pantry Hex - review only',pts,[(5,4,3,2,1,0)],'ground',group=site)
floor.parent=None
ground.hide_render=True
ground.hide_set(True)
root.hide_set(True)
bpy.context.view_layer.update()
prefix=('Service' if alt else 'Standard')+'-'+mode
def matrix(point,angle):
    return Matrix.Translation(Vector(point))@Matrix.Rotation(radians(angle),4,'Z')
position=matrix(origin,15)
study=json.loads((S/'study.json').read_text())
group=bpy.data.objects.new(study['name'].split(' - ')[0]+' | Study',None)
sc.collection.objects.link(group)
group.matrix_world=position
group.empty_display_size=3
def parent(o,mat):
    o.parent=group
    o.matrix_basis=mat
for o in list(walls.objects):
    asset=o.get('ae_asset','')
    if asset.endswith('_Cart'):
        o.location+=Vector((20,20,0))
        continue
    if asset in [A,A+'_2'] and o.name.startswith('Standing'):
        inspect.objects.remove(o)
        bpy.data.objects.remove(o,do_unlink=True)
        continue
    parent(o,place.inverted()@o.matrix_world)
    path=o.get('ae_semantic_path','')
    for key,p in [('Under_Stair',(-52,-20,.24)),('Orders',(-42,-20,.05)),('Cotton',(-34,-20,.28)),
                  ('Fitting',(-25,-43,0)),('Wear_Stair',(-7,-23,.05)),('Wear_Fitting',(-23,-43,.045))]:
        if '/'+key+'/' in path:
            if key in ('Under_Stair','Orders'):
                p=(p[0],p[1]+study.get('storage_shift',0),p[2])
            if key=='Cotton' and study.get('storage_shift'):
                # The wider main house projects past the recessed store here.
                p=(-35,-21.4,p[2])
            if key.startswith('Wear'):p=(*p[:2],o.matrix_basis.translation.z)
            mat=o.matrix_basis.copy()
            mat.translation=Vector(p)
            o.matrix_basis=mat
    print('YARD',o.name,tuple(round(x,1) for x in o.matrix_basis.translation),flush=True)
keys=[o.get('ae_asset','') for o in inspect.objects]
start=next(i for i,k in enumerate(keys) if k.startswith('CSC_TAILORS_Textile_Workshop'))
end=next((i for i,k in enumerate(keys) if k.startswith('CSC_TAILORS_Fashion_House')),len(keys))
for o in inspect.objects[start:end]:
    if '_Cart' not in o['ae_asset']:
        o.matrix_world=matrix((17,-169,0),20)@Matrix.Translation((-17,169,0))@o.matrix_world
for o in inspect.objects:
    if 'newAttachmentPoint_21/' in o.get('ae_semantic_path','') and 'Tree_B_Sm' in o.get('ae_asset',''):
        o.location+=Vector((12,4,0))
w=S
day=shader(True,alt)
bs=day.node_tree.nodes.get('Principled BSDF')
# The old structure's AO cannot be reused on this study. Use the actual light
# and contact shadows here until the approved mesh receives a new bake.
day.node_tree.links.new(next(n for n in day.node_tree.nodes if n.label in ('B','B_2')).outputs[0],bs.inputs['Base Color'])
def roofmaterial(name,source,target):
    # Match the mean sRGB value of the painted Workshop, preserving the brush strokes.
    mat=day.copy()
    mat.name=name
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    node=nt.nodes.new("ShaderNodeMixRGB")
    node.blend_type='MULTIPLY'
    node.inputs[0].default_value=1
    node.inputs[2].default_value=(*[((b+14.025)/(a+14.025))**2.4 for a,b in zip(source,target)],1)
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,node.inputs[1])
    nt.links.new(node.outputs[0],bs.inputs['Base Color'])
    return mat
tiles=roofmaterial('Violet tiles',(161,112,162),(190,107,188)) if alt else day
cap=roofmaterial('Violet ridge',(80,49,98) if alt else (134,88,133),(98,70,112) if alt else (175,118,173))
raw=study
verts=raw['vertices']
raw['vertices']=[dict(position=v[:3],normal=v[3:6],uv=v[12:14],uv2=v[14:16],uv3=v[16:18]) for v in verts]
house=add(walls,raw,day)
parent(house,Matrix.Identity(4))
house.data.materials.append(tiles)
house.data.materials.append(cap)
for p in house.data.polygons:
    u,v=verts[p.vertices[0]][12:14]
    if u<.6875 and v<216/1024:p.material_index=1 if v<176/1024 else 2
bpy.context.view_layer.update()
def is_solid(o):return not o.active_material.get("card") and 'Donkey' not in o.name
def gettree(o):
    a,f=geometry(o)
    return tree(a,f)
body=gettree(house)
print('HOUSE CONTACTS', [o.name for o in inspect.objects if is_solid(o) and body.overlap(gettree(o))],flush=True)
for o in walls.objects:
    if o==house or not is_solid(o):continue
    part=gettree(o)
    print('PROP',o.name,[p.name for p in inspect.objects if p!=o and is_solid(p) and part.overlap(gettree(p))],flush=True)
sc.cycles.samples=4
sc.render.filepath='//Review.png'
bpy.context.preferences.filepaths.save_version=0
centre=position@Vector((-3,-12,37))
hero=(centre,(0,-980,834),211,1050,878)
corner=(centre+Vector((0,5,4)),(-590,-940,448),211,960,792)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=13
            sp.shading.color_type='TEXTURE'
frame(*hero)
bpy.ops.wm.save_as_mainfile(filepath=str(S/(prefix+'.blend')),compress=True)
if mode!='03':sys.exit(0)
render(prefix+'-Pair',(-85,-100,32),(0,-980,834),438,1280,828)
render(prefix+'-Day',*hero)
if not alt:
    render(prefix+'-Left',*corner)
    render(prefix+'-Plan',position@Vector((0,-8,0)),(0,0,980),240,800,800)
bg.inputs[0].default_value=(.19,.28,.59,1)
bg.inputs[1].default_value=.31
sun.data.energy=.38
sun.data.color=(.55,.65,1)
bs.inputs['Emission Strength'].default_value=2.3
render(prefix+'-Night',*hero)
if not alt:render(prefix+'-Left-Night',*corner)
