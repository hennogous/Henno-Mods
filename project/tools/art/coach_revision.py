"""Fashion Coach 03. Run in background Blender with -- <revision-02> <atlas> <output>.

Use the saved static rig, hand-painted upholstery, door and garment. Rebuild the
coachwork around the existing wardrobe socket and all three AE placements.
"""
import bpy
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import build_fashion_coach as kit
from build_fashion_coach import ID, mesh, box, quad, rod

panel = 'coach_claret_panel'
leather = 'coach_black_leather'
brass = 'antique_brass'
window = 'coach_curtained_window'
SIZE = 1.681271  # prior common AE socket scale, now native to both models
WARDROBE = 'CSC_TAILORS_Fashion_House_Wardrobe'


def band(name, rings, paint, smooth=False):
    """Continuous UV strip with a single break at the rear corner."""
    n = len(rings[0])
    verts = [p for ring in rings for p in ring+[ring[0]]]
    uv = [(i/n, j/(len(rings)-1)) for j in range(len(rings)) for i in range(n+1)]
    faces = [(a,a+1,a+n+2,a+n+1) for row in range(len(rings)-1)
             for a in range(row*(n+1), row*(n+1)+n)]
    ob = mesh(name, verts, faces, paint, uv, smooth)
    ob['keep_strip_ao'] = True
    return ob


def wheel(name, x, y, r, n):
    # Both sizes have a vertex at the road. The old ten-sided front
    # wheel sat above it. Keep the tread wound outwards on both sides.
    thick = .91 if x < 0 else .78
    profile = [(r,-.49),(r,.49),(r-thick,.49),(r-thick,-.49),(r,-.49)]
    rings = [[(x+rr*math.cos(t), y+dy, r+rr*math.sin(t))
              for t in (math.tau*i/n-math.pi/2 for i in range(n))] for rr,dy in profile]
    band(name+'_Rim', rings, 'dark_timber').data.flip_normals()
    for j in range(6):
        t = math.pi*j/3 + math.pi/12
        d = Vector((math.cos(t),0,math.sin(t)))
        e = Vector((-math.sin(t),0,math.cos(t)))
        # A substantial central root, narrowing to the mortise at the rim.
        vs = [tuple(Vector((x,y,r))+d*length+e*width*side+Vector((0,depth,0)))
              for length,width in ((.42,.41),(r-thick+.17,.26))
              for side,depth in ((-1,-.28),(1,-.28),(0,.32))]
        if y > 0:
            vs = [(u,2*y-v,w) for u,v,w in vs]
        spoke=band(name+'_Spoke'+str(j), [vs[:3],vs[3:]], 'timber')
        if y < 0:
            spoke.data.flip_normals()
        # Rotate the grain in patch-local space, keeping the painted timber
        # rectangle in the upper left of the sheet.
        for i,corner in enumerate(spoke.data.uv_layers[1].data):
            u,v=corner.uv
            corner.uv=(v,u)
            spoke.data.uv_layers[0].data[i].uv=((4+120*v)/1024,1-(124-120*u)/1024)
    s = 1 if y > 0 else -1
    rings = [[(x+rr*math.cos(t),y+s*dy,r+rr*math.sin(t))
              for t in (i*math.pi/3 for i in range(6))]
             for dy,rr in ((-.62,.85),(.44,.9),(.82,.61))]
    if s < 0:
        rings = [ring[::-1] for ring in rings]
    band(name+'_Hub', rings, brass).data.flip_normals()
    mesh(name+'_Boss', rings[-1], [tuple(reversed(range(6)))], brass,
         [(.5+(a-x)*.62,.5+(z-r)*.62) for a,b,z in rings[-1]])


def coachwork():
    for x,r,n in [(-7,5,12),(7,3.8,10)]:
        for y in (-5.85,5.85):
            wheel(('Rear' if x<0 else 'Front')+('_Near' if y<0 else '_Far'),x,y,r,n)
        rod('Axle'+str(x),(x,-5.85,r),(x,5.85,r),.52,'dark_timber',4)
    for y in (-3.35,3.35):
        rail=rod('Chassis'+str(y),(-8.1,y,5.16),(9,y,4.81),.69,'dark_timber',4)
        quad('Rail_End'+str(y),[tuple(v.co) for v in rail.data.vertices[:4]][::-1],'endgrain')
        shaft = rod('Shaft'+str(y),(7,y,3.82),(15.55,y*1.12,4.52),.38,'dark_timber',4)
        quad('Shaft_End'+str(y),[tuple(v.co) for v in shaft.data.vertices[5:9]],'endgrain')
    box('Cabin_Floor',(-1.16,0,5.97),(13.28,8.35,.8),'dark_timber')
    # The waist kicks out above the wheels. Each glass panel and end
    # meets the same two lines, avoiding daylight through the corners.
    for sign in (-1,1):
        def wall(label, points, patch, uv=None):
            ob = mesh(label+str(sign),points,[tuple(range(4))],patch,uv)
            if sign > 0:
                ob.data.flip_normals()
            return ob
        for i,(lo,hi) in enumerate([(-7.73,-4.04),(-4.04,1.08),(1.08,5.44)]):
            if i==1 and sign < 0:
                continue
            waist = [-8.67,-4.04,1.08,6.12]
            cornice = [-8.37,-4.04,1.08,5.85]
            u,v = waist[i:i+2]
            a,b = cornice[i:i+2]
            wall('Lower'+str(i),[(lo,sign*4.12,6.33),(hi,sign*4.12,6.33),
                                 (v,sign*4.83,10.3),(u,sign*4.83,10.3)],panel)
            wall('Window'+str(i),[(u,sign*4.83,10.3),(v,sign*4.83,10.3),
                                  (b,sign*4.46,15.23),(a,sign*4.46,15.23)],window)
        # Recessed front and rear glazing above the driver's padded box.
        def end(x,w,z):
            return [(x,-sign*w,z),(x,sign*w,z)]
        foot,shoulder,head = ((5.44,6.12,5.85) if sign>0 else (-7.73,-8.67,-8.37))
        quad('End'+str(sign),end(foot,4.12,6.33)+end(shoulder,4.83,10.3)[::-1],panel)
        quad('Glass'+str(sign),end(shoulder,4.83,10.3)+end(head,4.46,15.23)[::-1],window)
        # The open entrance exposes the reverse of the end panels.
        quad('Lining'+str(sign),end(foot-sign*.05,4.09,6.34)[::-1]+
             end(head-sign*.05,4.4,15.2),'claret_cloth')
    quad('Upholstery',[(-8.31,4.05,6.35),(5.8,4.05,6.35),
                       (5.8,4.05,15.2),(-8.31,4.05,15.2)],'claret_cloth')
    # Rolled brim and a hip that flattens at the load-bearing saddle.
    # The wardrobe skid occupies z=16.76..17.8 on the separate loaded AST.
    def ring(x,y,z,c):
        return [(u-1.22,v,z) for u,v in
                [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]]
    eave = ring(8.13,5.34,15.1,1.18)
    lip = ring(8.25,5.44,15.65,1.26)
    crown = ring(5.18,3.53,17.04,.98)
    band('Rolled_Fascia',[eave,lip],brass)
    band('Hipped_Leather',[lip,ring(7.46,4.92,16.42,1.48),crown],leather,True)
    for name,rim in [('Headliner',eave[::-1]),('Crown',crown)]:
        mesh(name,rim,[tuple(range(8))],leather,
             [(.5+(x+1.22)/17,.5+y/11) for x,y,z in rim])
    box('Drivers_Box',(7.88,0,6.65),(4.13,8.02,3.5),panel)
    box('Cushion',(7.86,0,8.75),(4.4,8.55,1.05),'claret_cloth')
    back = box('Bolster',(6.63,0,9.78),(1.1,8.55,2.52),'claret_cloth')
    for v in back.data.vertices:
        if v.co.z>10:
            v.co.x -= .27
            v.co.y *= 1.06
    for y in (-4.94,4.94):
        # The brass cap covers the top face.
        lamp=box('Lamp'+str(y),(6.04,y,12.41),(1.32,1.3,2.15),'ivory',False)
        for v in lamp.data.vertices:
            v.co.z=24.82-v.co.z
        lamp.data.flip_normals()
        cap = mesh('Cap'+str(y),[(5.13,y-.9,13.43),(6.95,y-.9,13.43),
                   (6.95,y+.9,13.43),(5.13,y+.9,13.43),(6.04,y,14.55)],
                   [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],brass,
                   [(0,0),(1,0),(1,1),(0,1),(.5,.5)])
        cap['keep_strip_ao'] = True


def build(src, atlas, out):
    src = src/(ID+'.blend')
    assert hashlib.sha256(src.read_bytes()).hexdigest() == '7b13000374eabdf2aa64c271465856ffe3f313a25a087d0baa9ef7f61ab1438d'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    kit.export = bpy.data.scenes['Export']
    kit.review = bpy.data.scenes['Review']
    bpy.context.window.scene = kit.export
    kit.mat = bpy.data.materials['CSC_ALL_Props_01']
    kit.mat.use_backface_culling = True
    kit.REGIONS.update({r['name']:r['bounds'] for r in
                        json.loads((atlas/'atlas/manifest.json').read_text())['regions']})
    rig = next(o for o in kit.export.objects if o.type=='ARMATURE')
    for o in list(kit.export.objects):
        if o.type!='MESH':
            continue
        if not o.name.startswith(('Door_', 'Sapphire', 'Passenger', 'Entry_')):
            bpy.data.objects.remove(o,do_unlink=True)
            continue
        if o.name.startswith('Door_'):
            for v in o.data.vertices:
                v.co.y = -4.13+(v.co.y+4.35)*1.21
                v.co.x -= .07
                v.co.z = 6.32+(v.co.z-6.2)*.955
        if o.name.startswith('Sapphire'):
            o['keep_strip_ao']=True
            for loop in o.data.loops:
                i=loop.vertex_index
                o.data.uv_layers[1].data[loop.index].uv=(i%9/8,i//9/2)
            for v in o.data.vertices:
                v.co.z = 6.35+(v.co.z-6.2)*1.42
        kit.PARTS.append(o)
    for x in (-1.65,.45):
        vs=[(x+dx,y,z) for dx in (-.18,.18)
            for y,z in [(-3.92,5.94),(-3.92,3.8),(-6.48,3.8)]]
        mesh('Step_Bracket'+str(x),vs,[(0,1,2),(5,4,3),(0,2,5,3)],leather)
    coachwork()
    for ob in kit.PARTS:
        for v in ob.data.vertices:
            v.co *= SIZE
        if not ob.vertex_groups:
            ob.vertex_groups.new(name='Bone').add(list(range(len(ob.data.vertices))),1,'REPLACE')
            ob.modifiers.new('Static rig','ARMATURE').object=rig
        ob['reuse_scope']='quarter'
        ob.data.uv_layers.active_index=1
    bpy.ops.object.select_all(action='DESELECT')
    for ob in kit.PARTS:
        ob.select_set(not ob.get('keep_strip_ao'))
    bpy.context.view_layer.objects.active = next(o for o in kit.PARTS if o.select_get())
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(78),island_margin=.012,area_weight=.5,correct_aspect=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in kit.PARTS:
        ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True,margin=.007,shape_method="CONVEX")
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in kit.PARTS:
        for uv in ob.data.uv_layers[1].data:
            uv.uv = (.02+uv.uv.x*.96,.04+uv.uv.y*.92)
    out.mkdir(exist_ok=True)
    (out/'textures').mkdir(exist_ok=True)
    for node in kit.mat.node_tree.nodes:
        if node.type=='TEX_IMAGE':
            path = out/'textures'/f'CSC_Props_Shared_01_{node.label}.png'
            shutil.copyfile(atlas/'textures'/path.name,path)
            node.image.filepath=str(path)
            node.image.reload()
    kit.review.camera.location *= SIZE
    kit.review.camera.data.ortho_scale *= SIZE
    kit.review.render.filepath='//preview.png'
    kit.review.cycles.samples=16
    raw=bpy.data.images.new('Self AO',width=1024,height=512,alpha=False)
    raw.colorspace_settings.name='Non-Color'
    raw.generated_color=(1,1,1,1)
    nodes=kit.mat.node_tree.nodes
    target=nodes.new('ShaderNodeTexImage')
    target.image=raw
    nodes.active=target
    kit.export.cycles.samples=128
    bpy.ops.object.bake(type='AO',use_clear=False,margin=8)
    raw.filepath_raw=str(out/'coach-raw-AO1024x512.png')
    raw.file_format='PNG'
    raw.save()
    nodes.remove(target)
    bpy.data.images.remove(raw)
    for ob in kit.PARTS:
        for uv in ob.data.uv_layers[1].data:
            uv.uv = ((1280+uv.uv.x*256)/2048,.5+uv.uv.y*128/2048)
        ob.data.uv_layers.active_index=0
        ob.data.uv_layers[0].active_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'draft.blend'))


def finish(out, wardrobe_master):
    """Reopen after packing the registered 256x128 AO cell. Keep components editable."""
    bpy.ops.wm.open_mainfile(filepath=str(out/'draft.blend'),load_ui=False,use_scripts=False)
    review, export = bpy.data.scenes['Review'],bpy.data.scenes['Export']
    for s in (review, export):
        s['atlas_release']='2026-12-27_Shared_01_r048'
    for im in bpy.data.images:
        if im.source=='FILE':
            im.reload()
            assert im.size[0] and Path(bpy.path.abspath(im.filepath)).is_file()
    bpy.context.window.scene=review
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(ID+'.blend')),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(out/(ID+'.blend')),load_ui=False,use_scripts=False)
    export=bpy.data.scenes['Export']
    bpy.context.window.scene=export
    parts=[o for o in export.objects if o.type=='MESH']
    rig=next(o for o in export.objects if o.type=='ARMATURE')
    for ob in parts:
        assert all(ob.vertex_groups['Bone'].weight(v.index)==1 for v in ob.data.vertices)
        if ob.name.endswith('_Rim'):
            assert abs(min(v.co.z for v in ob.data.vertices))<1e-5
    bpy.ops.object.select_all(action='DESELECT')
    copies=[]
    for ob in parts:
        c=bpy.data.objects.new(ob.name+'_Prepared',ob.data.copy())
        export.collection.objects.link(c)
        c.select_set(True)
        copies.append(c)
    joined=copies[0]
    bpy.context.view_layer.objects.active=joined
    bpy.ops.object.join()
    joined.name=ID
    joined.vertex_groups.new(name='Bone').add(list(range(len(joined.data.vertices))),1,'REPLACE')
    joined.modifiers.new('Static rig','ARMATURE').object=rig
    exporter=kit.module('coach_cn6',kit.ROOT/'project/tools/scripts/io_export_cn6_b4.py')
    cn6,geo=out/(ID+'.cn6'),out/(ID+'.geo')
    exporter.csc_do_export_selected(str(cn6),[rig,joined])
    _,nv,nt=exporter.csc_write_geo(str(geo),ID,str(cn6),'LandmarkModel')
    geo.write_text(geo.read_text().replace('AssetObjects:','AssetObjects..'))
    print('Native budget',nv,nt)
    bpy.ops.wm.open_mainfile(filepath=str(wardrobe_master),load_ui=False,use_scripts=False)
    trunk=bpy.data.objects[WARDROBE]
    assert abs(trunk.dimensions.x-10.6)<.0001
    for v in trunk.data.vertices:
        v.co*=SIZE
    for im in bpy.data.images:
        if im.packed_file:
            path=out/'textures'/('Wardrobe_'+im.name.split('.')[0]+'.png')
            path.write_bytes(im.packed_file.data)
            im.unpack(method='REMOVE')
            im.filepath=str(path)
            im.reload()
    for scene in bpy.data.scenes:
        scene.render.engine='CYCLES'
        scene.view_settings.view_transform='AgX' if scene.name=='Export' else 'Standard'
        scene.view_settings.exposure=.35 if scene.name=='Export' else -.1
        scene.world=bpy.data.worlds.new(scene.name+'_World')
        scene.world.use_nodes=True
        bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
        bg.inputs[0].default_value=(.7,.8,1,1)
        bg.inputs[1].default_value=.65
    sun=bpy.data.lights.new('Review_Key','SUN')
    sun.energy=3.2
    sun.angle=math.radians(6)
    sun.color=(1,.92,.8)
    key=bpy.data.objects.new('Review_Key',sun)
    bpy.data.scenes['Review'].collection.objects.link(key)
    key.rotation_euler=Vector((300,280,-500)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(WARDROBE+'.blend')),compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(WARDROBE+'.blend')),compress=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args[0]=='finish':
        finish(*map(Path,args[1:]))
    else:
        build(*map(Path,args))
