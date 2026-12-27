"""Preview a reflected kit arbour in a copy of the saved Standard scene."""
from pathlib import Path
from runpy import run_path
import json, sys, math, hashlib
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
out=Path(sys.argv[-2])
mode=sys.argv[-1]
source=Path(bpy.data.filepath)
assert source.stem=='Fashion-House-07-Standard-States'
assert source.parent.parent.name=='Pair-07'
sc=bpy.context.scene
fh=next(c for c in sc.collection.children if c.name.startswith('07 |'))
ct=next(c for c in sc.collection.children if c.name.startswith('80 |'))
cam=sc.camera
base='CSC_TAILORS_Fashion_House'
original={o.name:o.matrix_world.copy() for o in sc.objects}
def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
targets={o:tree(o) for c in (fh,ct) for o in c.all_objects
         if o.type=='MESH' and not o.get('review_only') and not o.hide_render
         and (c==ct or not o.users_collection[0].hide_render)}
def snap(label,center,d,span,w,h,n):
    cam.location=Vector(center)+Vector(d)
    cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler() if d[1] else (0,0,0)
    cam.data.ortho_scale=span
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.cycles.samples=n
    sc.render.resolution_percentage=100
    sc.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)

job=json.loads((out.parent/'bases.json').read_text())
job['output']=str(out)
key=job['roots'][base]
a=job['assets'][key]
a['models']=[m for m in a['models'] if m['id']==base]
m=a['models'][0]
m['groups']=[g for g in m['groups'] if g['group']=='CSC_Fashion_House_Arbour']
a['attachments']=[p for p in a['attachments'] if p['id'].startswith(('CSC_Attach_Canopy_','CSC_Attach_Column_'))]
assert len(a['attachments'])==21 and len(m['groups'])==1
name,authority=sc.name,sc.get('placement_authority','')
Inspector=run_path(str(Path(__file__).resolve().parents[2]/'blender/csc_model/references/render.py'))['Inspector']
builder=Inspector(job,'sv')
builder.assemble(key,root=True)
sc.name=name
sc['placement_authority']=authority
group=bpy.data.collections.new('75 | Mirrored arbour')
fh.children.link(group)
root=bpy.data.objects.new('Arbour | move entire planting',None)
group.objects.link(root)
root.empty_display_size=3
def rot(deg):
    return Matrix.Rotation(math.radians(deg),4,'Z')
# Front post midpoint and original azimuth, measured on the kit.
to_local=rot(-2.87)@Matrix.Translation((-86.55,-60.05,0))
for i,o in enumerate(builder.objects):
    mw=to_local@o.matrix_world
    for c in list(o.users_collection):c.objects.unlink(o)
    group.objects.link(o)
    o.parent=root
    o.matrix_local=mw
    o.name='Arbour | '+(o['ae_semantic_path'].split('/')[1].removeprefix('CSC_Attach_') if i else 'Frame and curtain')
assert len(builder.objects)==22
def place(x,y,angle,width=1,depth=1,height=1):
    root.location=(x,y,0)
    root.rotation_euler.z=math.radians(angle)
    root.scale=(-width,depth,height)
    bpy.context.view_layer.update()
def check(objects):
    hits={}
    for o in objects:
        t=tree(o)
        for q,tr in targets.items():
            if tr.overlap(t):hits.setdefault(q.name,[]).append(o.name)
    return hits

normal=((152,58,45),(60,-980,682),252,1120,920,8)
assert mode=='compare'
# Keep the gown visible between the two uprights while following the angle
# of the mannequin. The rear trellis needs to clear the projecting lattice.
targets={o:t for o,t in targets.items() if not o.active_material.get('card') and 'Road' not in o.name and 'Decal' not in o.name}
for fit in [(179,14,-15.6,.89,.58,.98),(178.5,13,-15.6,.89,.61,.98),
            (178.5,12,-15.6,.9,.61,.98),(178,12,-12,.9,.61,.98),
            (177,12,0,.92,.6,.96),(177,12,0,.92,.6,.92)]:
    place(*fit)
    hits=check(builder.objects)
    print('Fit',fit,hits,flush=True)
    if not hits:break
else:
    raise RuntimeError('No clear arbour position')
root['source_group']='CSC_Fashion_House_Arbour'
root['review_only']=True
root['source_blend']=str(source)
root['source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
root['trial']='Mirrored across local X. Toggle collection 75 for edited Standard.'
assert all((sc.objects[k].matrix_world==v) for k,v in original.items())
assert all(n.image.packed_file for o in group.objects if o.type=='MESH'
           for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=root
root.select_set(True)
sc.render.filepath='//Arbor-preview.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Fashion-House-08-Arbor.blend'),copy=True)
views={'Compare':normal,'Garden':((177,23,24),(60,-980,682),143,832,624,6),
       'Quarter':((0,0,16),(0,-980,834),710,1120,900,4),
       'Street':((177,22,23),(-360,-980,312),140,768,576,5),
       'Plan':((173,22,0),(0,0,1000),154,700,700,4)}
for label,view in views.items():
    ct.hide_render=label!='Quarter'
    for i in [0,1]:
        group.hide_render=not i
        snap(label+'-'+str(i),*view)
