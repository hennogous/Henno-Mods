"""Camera tests on the reopened native mesh review file. No in-game inputs."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
from runpy import run_path
w=Path(sys.argv[sys.argv.index("--")+1])
before=sys.argv[-1]=="before"
source=w.with_name("Gallery-11") if before else w
filename="Textile-Workshop-11.blend" if before else "Textile-Workshop-12.blend"
bpy.ops.wm.open_mainfile(filepath=str(source/filename))
sc=bpy.context.scene
sun=next(o for o in sc.objects if o.type=="LIGHT")
bg=sc.world.node_tree.nodes["Background"]
cam=sc.camera
worked=bpy.data.collections["01   Worked"]
shell=bpy.data.collections["02   Construction and Pillaged shell"]
sc.cycles.samples=3
m=bpy.data.materials["Workshop • Occupied"]
def render(title,center=(26,-179,36),delta=(0,-1000,620),span=180,dims=(920,920)):
    cam.location=Vector(center)+Vector(delta)
    cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=dims
    cam.data.ortho_scale=span
    sc.render.filepath=str(w/(title+'.png'))
    bpy.ops.render.render(write_still=True)



def show(mode):
    worked.hide_render=mode!="Worked"
    shell.hide_render=not worked.hide_render


Inspector=run_path(str(Path("project/tools/blender/csc_model/references/render.py").resolve()))["Inspector"]
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_stage import assembly
if sys.argv[-1] in ("before","angles"):
    # Use the packed, reimported FGX for both passes. Avoid touching the
    # previous staged assembly when comparing its loft with this one.
    yaw=Matrix.Rotation(radians(48),3,'Z')
    prefix="before-" if before else "angles-"
    for label,point,offset,span in (
        ("rear",(0,24,46),(0,980,274),111),
        ("corner",(0,17,45),(-610,830,490),117),
        ("east",(8,21,45),(560,830,405),110),
        ("yard",(-17,-24,46),(-240,-980,250),97),
        ("high",(2,20,46),(-140,980,834),115)):
        render(prefix+label,Vector((9,-160,0))+yaw@Vector(point),
               yaw@Vector(offset),span,(678,390))
elif sys.argv[-1] in ("loft","cutaway"):
    # Look along the side bays, then use the normal Quarter sightline.
    # Keep the roof, posts and both faces of each length in these views.
    worked.hide_render=shell.hide_render=True
    objects=assembly(w, Inspector, "Worked")
    yaw=Matrix.Rotation(radians(48),3,'Z')
    target=Vector((9,-160,0))+yaw@Vector((-36,0,45))
    if sys.argv[-1]=="loft":
        render("loft",target,yaw@Vector((-950,-270,340)),93,(920,530))
        render("loft-play",target,(0,-980,834),85,(820,615))
    # Open only this in-memory review copy at the wall plates. An angled
    # view shows the vertical cloth that would be hidden under each rail
    # in a straight overhead view. Keep the standing fabric and chimney.
    import bmesh
    hall=next(o for o in objects if o.get("ae_asset")=="CSC_TAILORS_Textile_Workshop")
    bm=bmesh.new()
    bm.from_mesh(hall.data)
    # Remove whole upper-roof charts, leaving the full wall plates on
    # top of the posts. The chimney is independent of the roof structure.
    above=[]
    for face in bm.faces:
        points=[yaw.transposed()@(hall.matrix_world@v.co-Vector((9,-160,0))) for v in face.verts]
        if max(p.z for p in points)>64.01 and not all(
                abs(p.x+29)<5.41 and abs(p.y-9)<5.51 for p in points):
            above.append(face)
    bmesh.ops.delete(bm,geom=above,context='FACES')
    bm.to_mesh(hall.data)
    bm.free()
    render("loft-plan",(5,-164,48),yaw@Vector((520,410,1060)),133,(850,760))
elif sys.argv[-1]=="flue":
    # Inspect the buried stone plinth and the brick joints at both floors.
    # Work on the reopened preview in memory. Never save the cutaway.
    import bmesh
    # Inspect the stack without assembled AO or any faces of the nearby post.
    nt=m.node_tree
    paint=next(n for n in nt.nodes if n.type=="TEX_IMAGE" and n.label=="B")
    nt.links.new(paint.outputs["Color"],nt.nodes["Principled BSDF"].inputs["Base Color"])
    axis=Matrix.Rotation(radians(-48),3,'Z')
    origin=Vector((9,-160,0))
    for obj in sc.objects:
        if obj.type!="MESH":
            continue
        if obj.get("source")!="CSC_TAILORS_Textile_Workshop.fgx":
            obj.hide_render=True
            continue
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        uv=bm.loops.layers.uv["UV1"]
        timber=[face for face in bm.faces if all(loop[uv].uv.x*1024<128 and
                144<(1-loop[uv].uv.y)*1024<272 for loop in face.loops)]
        bmesh.ops.delete(bm,geom=timber,context='FACES')
        outside=[]
        for vert in bm.verts:
            x,y,z=axis @ (vert.co-origin)
            if abs(x+29)>5.41 or abs(y-9)>5.51:
                outside.append(vert)
        bmesh.ops.delete(bm,geom=outside,context='VERTS')
        assert min(v.co.z for v in bm.verts)<-33.9 and max(v.co.z for v in bm.verts)>97
        bm.to_mesh(obj.data)
        bm.free()
    render("chimney",origin+axis.transposed()@Vector((-29,9,32)),(0,-900,180),144,(280,780))
elif sys.argv[-1]=="entry":
    # Review-only section through the receiving room. Leave the walls,
    # yard and barrel in their actual saved positions.
    import bmesh
    worked.hide_render=shell.hide_render=True
    objects=assembly(w, Inspector, "Worked")
    yaw=Matrix.Rotation(radians(48),3,'Z')
    origin=Vector(json.loads((Path(__file__).parent/"profile.json").read_text())["origin"])
    hall=next(o for o in objects if o.get("ae_asset")=="CSC_TAILORS_Textile_Workshop")
    barrel=next(o for o in objects if o.get("ae_asset")=="CSC_ALL_Barrel_Classical_Worked")
    bpy.context.view_layer.update()
    coords=[yaw.transposed()@(barrel.matrix_world@v.co-origin) for v in barrel.data.vertices]
    assert abs(max(v.y for v in coords)-12)<.001
    assert min(v.y for v in coords)>2
    print("Barrel lateral bounds",min(v.y for v in coords),max(v.y for v in coords))
    bm=bmesh.new()
    bm.from_mesh(hall.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
         plane_co=hall.matrix_world.inverted()@(origin+Vector((0,0,14))),
         plane_no=Vector((0,0,1)),clear_outer=True)
    bm.to_mesh(hall.data)
    bm.free()
    render("entry",origin+yaw@Vector((-28,-4,5)),yaw@Vector((-680,50,960)),73,(800,590))
elif sys.argv[-1]=="packed":
    A="CSC_TAILORS_Textile_Workshop"
    # Reconstruct the native assembly, including shared and nested props.
    # The hidden review geometry is excluded from all three saved views.
    worked.hide_render=worked.hide_viewport=True
    shell.hide_render=shell.hide_viewport=True
    states=("Worked","Construction","Pillaged")
    for mode in states:
        objs=assembly(w, Inspector, mode)
        col=bpy.data.collections.new("Assembly / "+mode)
        sc.collection.children.link(col)
        for obj in objs:
            col.objects.link(obj)
            for original in list(obj.users_collection):
                if original!=col:original.objects.unlink(obj)
        render(mode,(22,-188,32),(0,-980,834),212,(740,740))
        if mode=="Worked" and (w/"Assets"/(A+"_2.ast")).exists():
            render("cart",(32,-249,10),(390,-940,390),84,(760,498))
        col.hide_render=col.hide_viewport=True
    bpy.data.collections["Assembly / Worked"].hide_render=False
    bpy.data.collections["Assembly / Worked"].hide_viewport=False
    sc.render.filepath="//Workshop.png"
    sc["scope"]="Reconstructed from AE. Switch Assembly collections for state review. Use Masters for export."
    for img in bpy.data.images:
        if img.source=="FILE" and img.users and not img.packed_file:
            img.pack()
    bpy.context.preferences.filepaths.save_version=0
    filename=str(w/"Workshop-05.blend")
    bpy.ops.wm.save_as_mainfile(filepath=filename,compress=True)
    bpy.ops.wm.open_mainfile(filepath=filename)
    assert all(im.packed_file for im in bpy.data.images if im.source=="FILE" and im.users)
elif sys.argv[-1]=="cart":
    worked.hide_render=shell.hide_render=True
    assembly(w, Inspector, "Worked")
    render("cart",(32,-249,10),(390,-940,390),84,(680,455))
    render("cart-plan",(30,-241,0),(0,0,1000),118,(610,610))
elif sys.argv[-1]=="rack":
    worked.hide_render=shell.hide_render=True
    assembly(w, Inspector, "Worked")
    render("rack-reverse",(32,-179,36),(780,-640,560),211,(780,680))
    render("rack-plan",(32,-179,0),(0,0,900),215,(700,700))
elif sys.argv[-1] in ("states","project"):
    worked.hide_render=shell.hide_render=True
    for mode in ("Worked","Construction","Pillaged"):
        objects=assembly(w, Inspector, mode)
        render(mode,(22,-183,34),(0,-980,834),202,(670,670))
        if sys.argv[-1]=="states":
            # Use the actual state AST, including scaffolds and debris.
            sc.cycles.samples=2
            for level in (12,40,72):
                for i in range(8):
                    a=radians(i*45)
                    delta=(math.sin(a)*950,-math.cos(a)*950,950*math.tan(radians(level)))
                    render("orbit-%s-%02d-%02d"%(mode,level,i),(25,-181,35),delta,244,(310,276))
            render("orbit-"+mode+"-top",(25,-181,0),(0,0,900),240,(370,370))
            sc.cycles.samples=3
        for obj in objects:obj.hide_render=True
    for state in ("Worked","Shell"):
        show(state)
        render("top-"+state,(25,-181,0),(0,0,900),215,(440,440))
else:
    for side in (-1,1):
        sun.rotation_euler=Vector((side*670,300,-410)).to_track_quat("-Z","Y").to_euler()
        for strength in [0,.56]:
            for mat in [m,bpy.data.materials["Workshop • Unlit"]]:
                next(n for n in mat.node_tree.nodes if n.type=="NORMAL_MAP").inputs[0].default_value=strength
            render("light%d-%s"%(side,"on" if strength else "off"),dims=(580,580))
    rear=Vector((-math.sin(radians(48)),math.cos(radians(48)),0))*900
    rear.z=345
    for state in ("Worked","Shell"):
        show(state)
        for lit in (False,True):
            sun.data.energy=.065 if lit else 2
            bg.inputs[1].default_value=.07 if lit else .85
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=3 if lit else 0
            render("rear-"+state+("-night" if lit else "-day"),(9,-160,34),rear,158,(550,485))
