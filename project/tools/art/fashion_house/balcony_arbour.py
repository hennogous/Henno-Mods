"""Fit the chosen -38 degree arbor to the wooden balcony in a saved Standard trial."""
import bpy, math, sys, numpy as np
from mathutils import Vector, Matrix
from pathlib import Path
out=Path(sys.argv[-2])
mode=sys.argv[-1]
sc=bpy.context.scene
fh=next(c for c in sc.collection.children if c.name.startswith('07 |'))
g=next(c for c in fh.children if c.name.startswith("75 |"))
root=next(o for o in g.objects if o.type=='EMPTY')
frame=next(o for o in g.objects if "Frame and curtain" in o.name)
house=sc.objects['CSC_TAILORS_Fashion_House']
from mathutils.bvhtree import BVHTree
def body(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
targets={o:body(o) for c in (fh,next(c for c in sc.collection.children if c.name.startswith('80 |'))) for o in c.all_objects if o.type=='MESH' and not o.hide_render and not o.get('review_only') and not o.users_collection[0].name.startswith(('State','75')) and not o.active_material.get('card') and 'Road' not in o.name and 'Decal' not in o.name}
def hits(objects):
    ans={}
    for o in objects:
        tree=body(o)
        for obj,target in targets.items():
            overlap=tree.overlap(target)
            if overlap:
                ans[(o.name.split('| ')[-1],obj.name.replace('CSC_TAILORS_Fashion_House','FH')[-14:])]=sorted({j for i,j in overlap}) if obj==house else len(overlap)
    return ans
corner=Vector((186.03,26.99,0))
R=Matrix.Rotation(math.radians(-38),3,'Z')
B=Matrix.Rotation(math.radians(-35),3,'Z')
def place(w,d,h,side,along):
    root.rotation_euler.z=math.radians(-38)
    root.scale=(-w,d,h)
    root.location=corner+B@Vector((side,along,0))+R@Vector((17.5*w,0,0))
    bpy.context.view_layer.update()

def timber():
    # Keep the existing curtain and the painted plants intact. Only the
    # 35 timber quads change material. Sample the same U grain as the fascia.
    m=frame.data
    assert len(m.polygons)==94 and len(m.vertices)==160
    m.materials.append(house.active_material)
    uv=m.uv_layers['UV1']
    p=np.array([root.scale[:]*np.array(frame.matrix_local@v.co) for v in m.vertices])
    spacing=3.0/512
    for j in range(24,94,2):
        faces=m.polygons[j:j+2]
        indices=sorted({i for f in faces for i in f.vertices})
        assert len(indices)==4 and min(indices)>=20
        center=p[indices].mean(0)
        edges=sorted([p[i]-p[indices[0]] for i in indices[1:]],key=np.linalg.norm)
        across,along=edges[:2]
        along/=np.linalg.norm(along)
        across/=np.linalg.norm(across)
        assert abs(along@across)<.002
        # Align the positive direction consistently on opposite faces.
        if along[np.argmax(abs(along))]<0:along=-along
        offset=Vector((.1875,.5234375+((j//2)%5-2)*.012))
        for f in faces:
            f.material_index=1
            for k in f.loop_indices:
                delta=p[m.loops[k].vertex_index]-center
                pos=offset+Vector((delta@along,delta@across))*spacing
                assert 4<pos.x*512<188 and 220<512-pos.y*512<268
                uv.data[k].uv=pos
                m.uv_layers['UV3'].data[k].uv=(.011,.011)
    m.update()

def render(label,center,d,span,w,h,n):
    cam=sc.camera
    cam.location=Vector(center)+Vector(d)
    cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler() if d[1] else (0,0,0)
    cam.data.ortho_scale=span
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.cycles.samples=n
    sc.render.resolution_percentage=100
    sc.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)

def adjust(w,d,h,side,along):
    place(w,d,h,side,along)
    # Train the two shoots along the outer face of the balcony rim.
    for o in g.objects:
        if 'Canopy_Leaf_6_0' in o.name:o.location.x=13.0
        if 'Column_Vine_1_0' in o.name:o.location.x=17.0
    bpy.context.view_layer.update()
    print('Contacts',hits([o for o in g.objects if o.type=='MESH']),flush=True)
detail=((184,25,24),(60,-980,682),124)
if mode=='test':
    for i,coords in enumerate([(.90,.90,.904,1.02,1.5),(.90,.88,.904,1.02,7.85)]):
        adjust(*coords)
        if i==0:timber()
        render('Fit'+str(i),*detail,680,510,4)
    raise SystemExit(0)

assert mode=='save'
adjust(.90,.90,.905,.84,1.5)
timber()
contact=body(frame).overlap(targets[house])
assert {j for i,j in contact}=={352,353}
assert {i//8 for i,j in contact}=={3,4}
for key in ('_Screen','_Gown','_Mirror','_Coat'):
    assert not any(body(o).overlap(targets[sc.objects[house.name+key]]) for o in g.objects if o.type=='MESH')
g.name='75 | Balcony arbor'
root.name='Arbor | move entire planting'
root['trial']='09 | Mirrored, -38 degrees. Front and rear beams meet the side balcony fascia.'
frame['timber']='UV1 on the balcony wood. Curtain remains on the original prop atlas.'
sc['Review']='Edited Standard with balcony arbor. Toggle collection 75 to compare. Blender study only.'
sc.render.filepath='//Fashion-House-09.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=root
root.select_set(True)
dest=out/'Fashion-House-09-Balcony-Arbor.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True)
render('Garden',*detail,960,720,7)
render('Fashion-House-09',(152,58,45),(60,-980,682),252,1120,920,6)
render('Side',(191,25,26),(700,-740,377),116,680,510,4)
