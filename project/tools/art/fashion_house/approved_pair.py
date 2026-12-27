"""Replace only the validated chart data in the approved Standard staging file."""
import bpy, sys, json, math, hashlib
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
out=Path(sys.argv[-2])
mode=sys.argv[-1]
w=out.parent
service=out.name=='Service'
A='CSC_TAILORS_Fashion_House'
sc=bpy.context.scene
fh=next(c for c in sc.collection.children if c.name.startswith('07 |') or c.name.startswith('10 |'))
ct=next(c for c in sc.collection.children if c.name.startswith('80 |'))
g=next(c for c in fh.children if c.name.startswith('75 |'))
root=next(o for o in g.objects if o.type=='EMPTY')
assets=json.loads((out/'models.json').read_text())
shell=json.loads((w/'shell.json').read_text())['meshes']
charts=[a['meshes'][0] for a in assets]+shell
poses=json.loads((out/'placements.json').read_text())
source=json.loads((w/'approved.json').read_text())
mat=sc.objects[A].active_material
def obj(name):
    if name==A+'_Arbor':
        return next(o for o in g.objects if 'Frame and curtain' in o.name)
    return sc.objects[name]
if mode!='check':
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==source['sha']
    fh.name='10 | Fashion House • '+out.name
    if service:
        from service import install_context
        ct=install_context(w,ct,fh)
        ct.hide_render=True
        mat.name=A+'_Paint_2'
    # Repack the audited maps even when the approved source already embeds
    # a previous iteration with the same base filename.
    for node in mat.node_tree.nodes:
        if node.type!='TEX_IMAGE':continue
        slot=node.image.name.split('.')[0]
        if slot=='B' and service:slot='B_2'
        color_space=node.image.colorspace_settings.name
        node.image=bpy.data.images.load(str(w/'maps'/(slot+'.png')))
        node.image.colorspace_settings.name=color_space
        node.image.pack()
    for m in charts:
        name=m['name']
        v=m['vertices']
        mesh=bpy.data.meshes.new(name+' • 10')
        mesh.from_pydata([p[:3] for p in v],[],[f[:3] for f in m['triangles']])
        mesh.update()
        assert not mesh.validate(),name
        mesh.materials.append(mat)
        for f in mesh.polygons:f.use_smooth=True
        mesh.normals_split_custom_set_from_vertices([a[3:6] for a in v])
        for uv,i in [('UV1',12),('UV2',14),('UV3',16)]:
            lay=mesh.uv_layers.new(name=uv)
            for loop in mesh.loops:
                p=v[loop.vertex_index]
                lay.data[loop.index].uv=(2*p[i],2-2*p[i+1]) if i!=16 else (p[i],1-p[i+1])
        mesh.uv_layers.active_index=0
        mesh.uv_layers[0].active_render=True
        if name.endswith('_Wardrobe'):
            o=bpy.data.objects.new(name,mesh)
            fh.objects.link(o)
            x,y,z,yaw,scale=poses[name]
            o.location=x,y,z
            o.rotation_euler.z=math.radians(yaw)
            o.scale=(scale,)*3
        else:
            o=obj(name)
            o.data=mesh
        if name.endswith('_Arbor'):
            # Mesh coordinates already include the mirrored 09 parent scale.
            o.matrix_parent_inverse=Matrix.Identity(4)
            o.matrix_basis=Matrix.Diagonal([*(1/s for s in root.scale),1])
            o['timber']='Registered balcony timber. Drapery front and back use the gallery wine painting.'
            root['trial']='10 | Henno edited 09 placement'
        o.vertex_groups.clear()
        group=o.vertex_groups.new(name='Bone')
        group.add(list(range(len(v))),1,'REPLACE')
        o['source']=name+'.fgx' if m not in shell else A+'_CON+PIL.fgx'
        o['mesh_role']=out.name+' 10 | painted 512 cell'
    bpy.context.view_layer.update()
for name,record in source['objects'].items():
    if 'Frame and curtain' in name:continue
    assert np.allclose(sc.objects[name].matrix_world,record['matrix'],atol=.00005),name
for m in charts:
    o=obj(m['name'])
    assert len(o.data.vertices)==len(m['vertices']) and len(o.data.uv_layers)==3
    assert all(o.vertex_groups['Bone'].weight(v.index)==1 for v in o.data.vertices)
    assert o.active_material==mat and mat.use_backface_culling
    if m['name'] in poses:
        x,y,z,yaw,scale=poses[m['name']]
        t=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Scale(scale,4)
        assert np.allclose(o.matrix_world,t,atol=.00005),m['name']
    for i,layer in enumerate(o.data.uv_layers):
        coords=np.array([p.uv[:] for p in layer.data])
        ref=np.array(m['vertices'])[[l.vertex_index for l in o.data.loops],12+i*2:14+i*2]
        assert np.allclose(coords,ref*[1,-1]*([2,2] if i<2 else [1,1])+[0,2 if i<2 else 1],atol=.000001)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
for node in mat.node_tree.nodes:
    if node.type!='TEX_IMAGE':continue
    slot=node.image.name.split('.')[0]
    assert node.image.packed_file.data==(w/'maps'/(slot+'.png')).read_bytes(),slot
print('BINDINGS',sorted(n.image.name for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'),flush=True)
def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
def contact():
    solids={o:bvh(o) for c in (fh,ct) for o in c.all_objects if o.type=='MESH' and not o.hide_render and not o.get('review_only')
            and not o.users_collection[0].name.startswith('State') and not o.active_material.get('card')}
    for o,t in solids.items():
        if o.name.startswith(A) or o.get('ae_semantic_path','').startswith('Coach ') or o==obj(A+'_Arbor'):
            print('CONTACT',o.name,[k.name for k,q in solids.items() if k!=o and t.overlap(q)],flush=True)
ct.hide_viewport=False
bpy.context.view_layer.update()
contact()
ct.hide_viewport=True
if mode=='check':
    print('Packed meshes, transforms, UVs and vertex weights verified',flush=True)
    raise SystemExit(0)

cam=sc.camera
def render(label,center,d,span,w,h,n):
    cam.location=Vector(center)+Vector(d)
    cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler() if d[1] else (0,0,0)
    cam.data.ortho_scale=span
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.cycles.samples=n
    sc.render.resolution_percentage=100
    sc.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)
sc.name='Fashion House 10 • '+out.name
sc['Review']='09 edits | 10 optimized. State groups hidden. Review volumes only. Local UVs.'
sc.render.filepath='//Worked.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('Fashion-House-10-'+out.name+'.blend')))
normal=((152,58,45),(60,-980,682),252,1120,920,6)
ct.hide_render=False
render('Quarter',(0,0,16),(0,-980,834),710,1120,900,4)
ct.hide_render=True
render('Worked',*normal)
render('Street',(155,42,29),(-300,-980,322),227,880,640,4)
render('Plan',(152,56,0),(0,0,980),245,750,750,4)
if mode=='fast':raise SystemExit(0)
lights=[o.data for o in sc.objects if o.type=='LIGHT']
bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
sky=tuple(bg.inputs[0].default_value)
energy=bg.inputs[1].default_value
restore=[(l,l.energy,tuple(l.color)) for l in lights]
power=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
for l in lights:
    l.energy*=.21
    l.color=(.48,.63,1)
bg.inputs[0].default_value=(.24,.39,.75,1)
bg.inputs[1].default_value=energy*.23
power.default_value=2.15
render('Night',*normal)
power.default_value=0
bg.inputs[0].default_value=sky
bg.inputs[1].default_value=energy
for l,e,c in restore:l.energy=e;l.color=c
for o in list(fh.all_objects):
    if o.users_collection[0].name.startswith('State'):continue
    o.hide_render=not o.get('ae_semantic_path','').startswith('Garden path/')
for state in ['Construction','Pillaged']:
    for m in shell:
        o=obj(m['name'])
        o.users_collection[0].hide_render=o[state+' material']=='Hidden'
    render(state,*normal[:-1],4)
    render(state+'-Back',(156,60,41),(-470,940,470),225,720,590,4)
