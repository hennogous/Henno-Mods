"""Blender background preview on the preserved Blockout 04 site. No assembly writes."""
from pathlib import Path
import bpy, sys, json, math
from mathutils import Vector

out=Path(sys.argv[-2])
mode=sys.argv[-1]
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
pair=out.parent
service=out.name=='Service'
sc=bpy.context.scene
cam=sc.camera
ct=next(c for c in bpy.data.collections if c.name.startswith('80 |'))
guide=next(c for c in bpy.data.collections if c.name.startswith('90 |'))
fh=next(c for c in bpy.data.collections if c.name.startswith('04 |'))
for c in list(fh.children):
    if not c.name.startswith('70 |'):
        fh.children.unlink(c)
bpy.context.view_layer.update()
fh.name='07 | Fashion House • '+out.name
if service:
    from service import install_context
    ct=install_context(pair,ct,fh)
# Move the two review shrubs at the front piers clear of the stone steps.
for o in fh.all_objects:
    if 'Shrub_Round' in o.name and (round(o.location.x),round(o.location.y)) in [(-17,-9),(16,-6)]:
        o.location.x += 1.65 if o.location.x>0 else -.65
        o.location.y -= 2.45
        o.scale*=.79

mat=bpy.data.materials.new('CSC_TAILORS_Fashion_House_Paint')
mat.use_nodes=True
mat.use_backface_culling=True
t=mat.node_tree
nodes=t.nodes
bs=nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.79
bs.inputs['Specular IOR Level'].default_value=.19
def image(name,slot,color=False):
    im=bpy.data.images.load(str(pair/'maps'/(name+'.png')))
    if not color:im.colorspace_settings.name='Non-Color'
    im.pack()
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.location=(-820,300-slot*290)
    return tex
base=image('B_2' if service else 'B',0,True)
n=image('N',1)
nm=nodes.new('ShaderNodeNormalMap')
nm.location=(-350,-120)
nm.inputs[0].default_value=.86
t.links.new(n.outputs[0],nm.inputs['Color'])
t.links.new(nm.outputs[0],bs.inputs['Normal'])
t.links.new(base.outputs[0],bs.inputs['Base Color'])
metal=image('M',2)
t.links.new(metal.outputs[0],bs.inputs['Metallic'])
gloss=image('G',3)
inv=nodes.new('ShaderNodeMath')
inv.operation='SUBTRACT'
inv.location=(-350,-530)
inv.inputs[0].default_value=1
t.links.new(gloss.outputs[0],inv.inputs[1])
t.links.new(inv.outputs[0],bs.inputs['Roughness'])
# Cycles does not use viewport culling. Cull the back side explicitly.
output=nodes.get('Material Output')
mix=nodes.new('ShaderNodeMixShader')
mix.location=(440,230)
geo=nodes.new('ShaderNodeNewGeometry')
geo.location=(180,510)
clear=nodes.new('ShaderNodeBsdfTransparent')
clear.location=(200,-20)
t.links.new(geo.outputs['Backfacing'],mix.inputs[0])
t.links.new(bs.outputs[0],mix.inputs[1])
t.links.new(clear.outputs[0],mix.inputs[2])
output.location=(700,240)
t.links.new(mix.outputs[0],output.inputs['Surface'])
pivots=json.loads((out/'placements.json').read_text())
hero=[]
for asset in json.loads((out/'models.json').read_text()):
    k=asset['asset_id']
    m=asset['meshes'][0]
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
    fh.objects.link(o)
    hero.append(o)
    if k in pivots:
        o.location=pivots[k][:3]
        o.rotation_euler.z=math.radians(pivots[k][3])
        if len(pivots[k])==5:o.scale=(pivots[k][4],)*3
    group=o.vertex_groups.new(name='Bone')
    group.add(list(range(len(v))),1,'REPLACE')
    o['source']=k+'.fgx'
    o['mesh_role']=out.name+' review, local 512 cell'
from flue import preview
clouds=preview(out,fh)
bpy.context.view_layer.update()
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
if mode=='test':
    ct.hide_render=False
    render('Test-Quarter',(0,0,16),(0,-980,834),710,950,780,3)
    ct.hide_render=True
    render('Test',*standard[:3],900,750,4)
    render('Test-Plan',(150,53,0),(0,0,1000),235,760,760,3)
    camera(*standard)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Test.blend'))
    raise SystemExit(0)
ct.hide_render=False
render('Quarter',(0,0,16),(0,-980,834),710,1120,900,5)
nm.inputs[0].default_value=0
render('Quarter-B',(0,0,16),(0,-980,834),710,1120,900,4)
nm.inputs[0].default_value=.86
ct.hide_render=True
render('Standard',*standard)
current=n.image
old=bpy.data.images.load(str(pair/'maps/N_before.png'))
old.colorspace_settings.name='Non-Color'
n.image=old
render('Before',*standard)
n.image=current
bpy.data.images.remove(old)
render('Low',(150,58,40),(-170,-980,350),236,1020,790,6)
render('Rear',(156,60,41),(-470,940,470),214,800,685,5)
# Emission uses the full shared E sheet. Keep the donor cell positions
# identical to the game, including the dark UV reserve for non-window faces.
e=image('E',4,True)
coord=nodes.new('ShaderNodeUVMap')
coord.uv_map='UV3'
coord.location=(-1100,-860)
t.links.new(coord.outputs['UV'],e.inputs['Vector'])
t.links.new(e.outputs[0],bs.inputs['Emission Color'])
power=bs.inputs['Emission Strength']
power.default_value=0
lights=[(o.data,o.data.energy,tuple(o.data.color)) for o in sc.objects if o.type=='LIGHT']
bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
sky=tuple(bg.inputs[0].default_value)
energy=bg.inputs[1].default_value
for lamp,gain,colour in lights:
    lamp.energy=gain*.21
    lamp.color=(.48,.63,1)
bg.inputs[0].default_value=(.24,.39,.75,1)
bg.inputs[1].default_value=energy*.23
power.default_value=2.15
render('Night',*standard)
render('Night-Low',(150,58,40),(-170,-980,350),236,1020,790,7)
render('Night-Rear',(156,60,41),(-470,940,470),214,800,685,5)
power.default_value=0
bg.inputs[0].default_value=sky
bg.inputs[1].default_value=energy
for lamp,gain,colour in lights:
    lamp.energy=gain
    lamp.color=colour
if mode=='full':
    for cloud in clouds:cloud.hide_render=True
    render('Side',(156,60,41),(660,-750,390),215,920,780,6)
    render('Plan',(152,62,0),(0,0,1000),250,840,840,5)
    for i in range(8):
        a=math.radians(i*45+12)
        render('Orbit'+str(i),(156,62,44),(960*math.sin(a),-960*math.cos(a),144),224,520,416,4)
    for i in [0,1]:
        sun=next(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN')
        old=sun.rotation_euler.copy()
        sun.rotation_euler=(-Vector(((1 if i else -1)*620,-420,415))).to_track_quat('-Z','Y').to_euler()
        for j in [0,1]:
            nm.inputs[0].default_value=.86*j
            render('Relief'+str(i)+str(j),*standard[:-3],760,620,5)
        sun.rotation_euler=old
    path=[o for o in fh.all_objects if o.get('ae_semantic_path','').startswith('Garden path/')]
    assert len(path)==1
    path[0].hide_render=True
    render('Bare',*standard[:-3],760,620,5)
    render('Bare-Plan',(152,62,0),(0,0,1000),250,840,840,5)
    path[0].hide_render=False
    for cloud in clouds:cloud.hide_render=False
camera(*standard)
sc.render.filepath='//Standard.png'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=hero[0]
sc['Review']='Worked study. Local UVs. Enable 80 for neighbours. Garden and path are context only.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('Fashion-House-07-'+out.name+'.blend')))
