"""Use the final joint UV2 layout on all meshes in the packed review files."""
import bpy, json
from pathlib import Path
from mathutils import Vector
out=Path(bpy.data.filepath).parent
pair=out.parent
sc=bpy.context.scene
cam=sc.camera
fh=next(c for c in bpy.data.collections if c.name.startswith('07 |'))
models=json.loads((out/'models.json').read_text())
mat=sc.objects[models[0]['asset_id']].active_material
for asset in models:
    me=sc.objects[asset['asset_id']].data
    v=asset['meshes'][0]['vertices']
    assert len(v)==len(me.vertices)
    for j,loop in enumerate(me.loops):
        p=v[loop.vertex_index]
        assert (Vector(p[:3])-me.vertices[loop.vertex_index].co).length<.0001
        me.uv_layers['UV2'].data[j].uv=(2*p[14],2-2*p[15])
prior={o:o.hide_render for o in fh.all_objects}
for o in prior:
    o.hide_render=not o.get('ae_semantic_path','').startswith('Garden path/')
states=[]
shell=json.loads((pair/'shell.json').read_text())
for m in shell['meshes']:
    k=m['name']
    collection=bpy.data.collections.new('State | '+k)
    fh.children.link(collection)
    v=m['vertices']
    me=bpy.data.meshes.new(k)
    me.from_pydata([p[:3] for p in v],[],[f[:3] for f in m['triangles']])
    me.update()
    assert not me.validate()
    me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    me.normals_split_custom_set_from_vertices([a[3:6] for a in v])
    for uv,i in [('UV1',12),('UV2',14),('UV3',16)]:
        lay=me.uv_layers.new(name=uv)
        for j,loop in enumerate(me.loops):
            p=v[loop.vertex_index]
            lay.data[j].uv=(2*p[i],2-2*p[i+1]) if i!=16 else (p[i],1-p[i+1])
    me.uv_layers.active_index=0
    me.uv_layers[0].active_render=True
    o=bpy.data.objects.new(k,me)
    collection.objects.link(o)
    states.append(o)
    group=o.vertex_groups.new(name='Bone')
    group.add(list(range(len(v))),1,'REPLACE')
    o['source']=shell['asset_id']+'.fgx'
    o['Pillaged material']='DefaultBurnMaterial' if k in ('Shell','FashionBreakage') else 'Hidden'
    o['Construction material']='Hidden' if k=='FashionBreakage' else 'Paint'
def camera(center,d,span,w,h,samples):
    cam.location=Vector(center)+Vector(d)
    cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler() if d[1] else (0,0,0)
    cam.data.ortho_scale=span
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.cycles.samples=samples
def render(name,*args):
    camera(*args)
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
sc.render.image_settings.file_format='PNG'
standard=((152,58,45),(60,-980,682),252,1120,920,8)

for state in ['Construction','Pillaged']:
    for o in states:
        o.hide_render=o[state+' material']=='Hidden'
    render(state,*standard[:-1],5)
    render(state+'-Back',(156,60,41),(-470,940,470),225,720,590,4)
    render(state+'-Plan',(156,60,0),(0,0,500),220,660,660,3)
for o in states:
    o.hide_render=False
    c=o.users_collection[0]
    c.hide_viewport=c.hide_render=True
for o,val in prior.items():
    o.hide_render=val
camera(*standard)
sc.render.filepath='//Standard.png'
sc['Review']='Worked + hidden shell groups. Staged UVs, native effects in effects.xml. Plume volumes are preview-only.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('Fashion-House-07-'+out.name+'-States.blend')))
