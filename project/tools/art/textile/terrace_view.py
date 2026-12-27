"""Blender-only comparison. Keep the saved Worked assembly's shared props."""
import bpy
import sys
import json
from pathlib import Path
from math import radians
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from runpy import run_path

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from render_stage import assembly

source,target=map(Path,sys.argv[sys.argv.index("--")+1:][:2])
draft=sys.argv[-1]=="draft"
bpy.ops.wm.open_mainfile(filepath=str(source/"Textile-Workshop-12.blend"))
sc=bpy.context.scene
cam=sc.camera
sun=next(o for o in sc.objects if o.type=="LIGHT")
bg=sc.world.node_tree.nodes["Background"]
sc.cycles.samples=4 if draft else 5
sc.render.use_persistent_data=True
bpy.context.preferences.filepaths.save_version=0
for name in ("01   Worked","02   Construction and Pillaged shell"):
    col=bpy.data.collections[name]
    for obj in list(col.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(col)


def collection(name):
    col=bpy.data.collections.new(name)
    sc.collection.children.link(col)
    return col


def move(o,col):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)


def shot(label,center=(26,-179,36),delta=(0,-980,834),span=187,dims=(820,820)):
    cam.location=Vector(center)+Vector(delta)
    cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler()
    if label=='plan':
        cam.rotation_euler=(0,0,radians(48))
    cam.data.ortho_scale=span
    sc.render.resolution_x,sc.render.resolution_y=dims
    sc.render.resolution_percentage=100
    sc.render.filepath=str(target/(label+".png"))
    bpy.ops.render.render(write_still=True)


base=collection("04  Quarter 02   •   toggle for context")
building=collection("01  Terrace house")
cloth=collection("02  Textile work")
props=collection("03  Saved yard props and wear")
inspector=run_path(str(Path("project/tools/blender/csc_model/references/render.py").resolve()))["Inspector"]
job=json.loads((source/"context/bases.json").read_text())
job["output"]=str(target)
b=inspector(job,"sv")
b.assemble(job["roots"]["CSC_TAILORS_Classical_Base_02"],Matrix.Identity(4),root=True)
for i,o in enumerate(b.objects):
    move(o,base)
    if o.active_material.get("card"):
        inv=o.matrix_world.inverted()
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            p.z=.055+i*.0006
            v.co=inv@p
        o.visible_shadow=False
(target/"job-Worked.json").write_bytes((source/"job-Worked.json").read_bytes())
objects=assembly(target,inspector,"Worked")
# Match the Quarter mask in the native reference camera.
import xml.etree.ElementTree as ET
land=ET.parse("Civ Supply Chains/ArtDefs/CSC_Landmarks.artdef")
district=next(row for row in land.findall("./m_RootCollections/Element/Element")
              if row.find("m_Name[@text='DISTRICT_CSC_TAILORS_QUARTER']") is not None)
tint=district.find("./m_Fields/m_Values/Element/m_ParamName[@text='TintColor']/..")
for m in list(bpy.data.materials):
    if not m.use_nodes or not m.node_tree.nodes.get("TintMask"):
        continue
    nt=m.node_tree
    channel=nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(nt.nodes["TintMask"].outputs["Color"],channel.inputs[0])
    socket=nt.nodes["Principled BSDF"].inputs["Base Color"]
    mix=nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type="MULTIPLY"
    mix.inputs[2].default_value=tuple(float(tint.findtext("m_"+v))/255 for v in "rgb")+(1,)
    nt.links.new(channel.outputs["Red"],mix.inputs[0])
    nt.links.new(socket.links[0].from_socket,mix.inputs[1])
    nt.links.new(mix.outputs[0],socket)
A="CSC_TAILORS_Textile_Workshop"
for o in objects:
    move(o,props)
root=Vector((9,-160,0))
yaw=Matrix.Rotation(radians(48),3,'Z')
if not draft and not (target/"before-site.png").exists() and "--original" in sys.argv:
    shot("before-site",(0,0,16),span=710,dims=(1120,900))
    base.hide_render=True
    shot("before")
    base.hide_render=False
for o in objects:
    if o.get("ae_asset") in (A,A+"_Loom"):
        bpy.data.objects.remove(o,do_unlink=True)
mat=bpy.data.materials["Workshop • Occupied"].copy()
mat.name="Terrace • painted workshop  /  only upper window emits"
bs=mat.node_tree.nodes["Principled BSDF"]
# The old roof's baked shadows don't belong on the new terrace.
texture=next(n for n in mat.node_tree.nodes if n.label=="B")
mat.node_tree.links.new(texture.outputs[0],bs.inputs["Base Color"])


def dye_lengths(mesh,row):
    # Colour grading only. Keep the original painted yarn, UVs and relief.
    # From the Tailors' needle and button icon, with lighter and darker dyes
    # alternated so the hanging lengths stay distinct in the game camera.
    swatches=[
        [("Orchid", "ef8ce6"),("Plum", "84389f")],
        [("Violet", "983fc3"),("Lilac", "e5a8fa")],
        [("Fuchsia", "d94cbc")],
    ][row]
    mesh.materials.clear()
    for label,colour in swatches:
        dye=mat.copy()
        dye.name="Dye • "+label
        nt=dye.node_tree
        paint=next(n for n in nt.nodes if n.label=="B")
        # Normalize the pigment to the luminance of the sampled painted band.
        luma=nt.nodes.new("ShaderNodeRGBToBW")
        luma.location=(paint.location.x+300,paint.location.y)
        nt.links.new(paint.outputs["Color"],luma.inputs[0])
        tint=nt.nodes.new("ShaderNodeMixRGB")
        tint.label=label
        tint.location=(luma.location.x+190,luma.location.y)
        tint.blend_type="MULTIPLY"
        tint.inputs[0].default_value=1
        rgb=tuple((int(colour[i:i+2],16)/255)**2.2 for i in (0,2,4))
        tint.inputs[2].default_value=tuple(channel/.43 for channel in rgb)+(1,)
        nt.links.new(luma.outputs[0],tint.inputs[1])
        nt.links.new(tint.outputs[0],nt.nodes["Principled BSDF"].inputs["Base Color"])
        mesh.materials.append(dye)
    for face in mesh.polygons:
        face.material_index=face.vertices[0]//30  # two painted sides, 15 vertices each


new=[]
parts=json.loads((target/"terrace.json").read_text())
timber=any(part.get("timber_rail") for part in parts)
rear_slope=any("roof_slope" in part for part in parts)
for part in parts:
    mesh=bpy.data.meshes.new(part["label"])
    mesh.from_pydata(part["points"],[],part["faces"])
    mesh.update()
    assert not mesh.validate(verbose=True),part["label"]
    for name,key in (("UV1","uv"),("UV3","light")):
        layer=mesh.uv_layers.new(name=name)
        for loop in mesh.loops:
            u,v=part[key][loop.vertex_index]
            layer.data[loop.index].uv=(u,1-v)
    mesh.uv_layers.active_index=0
    mesh.materials.append(mat)
    if timber and part["label"].startswith("09"):
        dye_lengths(mesh,int(part["label"][-1])-1)
    o=bpy.data.objects.new(part["label"],mesh)
    if "fibre" in part:
        o.vertex_groups.new(name="Sheaves").add(part["fibre"],1.0,"REPLACE")
    (building if int(o.name[:2])<=7 else cloth).objects.link(o)
    o.location=root
    o.rotation_euler.z=radians(48)
    new.append(o)
bpy.context.view_layer.update()


def bounds(o):
    mesh=o.data
    mesh.calc_loop_triangles()
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],
              [list(t.vertices) for t in mesh.loop_triangles],all_triangles=True)


flight=next((o for o in new if o.name.startswith("07")),None)
inset=flight is not None and flight.name=="07  Inset stair"
far=inset or (flight is not None and flight.name=="07  Far stair")
if inset:
    # Apply the same rigid motion to the seat as to the loom. AE stays unchanged.
    bench=next(o for o in props.objects if o.get("ae_asset")=="CSC_ALL_Workbench_Narrow")
    old=root+yaw@Vector((-7,-56,0))
    moved=root+yaw@Vector((-12,-60,0))
    bench.matrix_world=Matrix.Translation(moved)@Matrix.Rotation(radians(20),4,"Z")@Matrix.Translation(-old)@bench.matrix_world
    # The former cotton delivery position is now directly in front of step one.
    baskets=[o for o in props.objects if o.get("ae_asset")=="CSC_TAILORS_Basket"]
    basket=min(baskets,key=lambda o:(o.matrix_world.translation-(root+yaw@Vector((-47,24,0)))).length)
    basket.matrix_world.translation=root+yaw@Vector((-32,-51.8,0))
    if timber:
        # Only the incoming bale and the other cotton basket change stations.
        incoming=next(o for o in props.objects if o.get("ae_asset")=="CSC_ALL_Textile_Bale"
                      and (o.matrix_world.translation-(root+yaw@Vector((-46,10,0)))).length<.5)
        cotton=next(o for o in baskets if o!=basket)
        rugs=next(o for o in props.objects if o.get("ae_asset")=="CSC_TAILORS_Rugs")
        incoming.matrix_world.translation=root+yaw@Vector((8,-40,0))
        cotton.matrix_world.translation=root+yaw@Vector((11,-66.8,0))
        if "--shared-post" in sys.argv:
            # Sink the mildly leaning rear upright within the shelter's 4.4-wide
            # corner at (36, -76). The crossbar emerges below the eaves. Keep
            # the saved height, scale and yaw of the entire shared CSC prop.
            z=rugs.matrix_world.translation.z
            rugs.matrix_world.translation=root+yaw@Vector((33.67,-100.18,z))
        else:
            rugs.matrix_world.translation+=Vector((6,-11,0))
    bpy.context.view_layer.update()
    if timber:
        for item in (incoming,cotton,rugs):
            solid=bounds(item)
            for other in list(props.objects)+new:
                if other==item or other.active_material.get("card"):
                    continue
                if solid.overlap(bounds(other)):
                    print("Yard contacts",item.name,other.name,flush=True)
    equipment=next(o for o in new if o.name.startswith("11"))
    loom=bounds(equipment)
    fibre={v.index for v in equipment.data.vertices if v.groups}
    for ob in list(props.objects)+[new[0],new[1]]:
        if ob.active_material.get("card"):
            continue
        # The leaning sheaves rest on the hall. Check the loom itself separately.
        hits=loom.overlap(bounds(ob))
        if ob==new[0]:
            hits=[(i,j) for i,j in hits if not fibre.issuperset(equipment.data.loop_triangles[i].vertices)]
        if hits:
            print("Equipment contacts",ob.name,flush=True)
        if ob!=basket and bounds(basket).overlap(bounds(ob)):
            print("Cotton contacts",ob.name,flush=True)
stair=bounds(flight) if flight else None
for o in list(props.objects)+[obj for obj in new if obj.name[:2]>"07"]:
    if stair is not None and not o.active_material.get("card"):
        contacts=stair.overlap(bounds(o))
        if contacts:
            print("Stair contacts",o.name,len(contacts),flush=True)
for o in new:
    print("Trial",o.name,len(o.data.vertices),flush=True)
shot("site",(0,0,16),span=710,dims=(1120,900))
base.hide_viewport=base.hide_render=True
shot("terrace",(31,-179,36) if timber else (26,-179,36))
if timber:
    shot("shelter",root+yaw@Vector((3,-45,27)),yaw@Vector((-330,-980,465)),171,(950,710))
    shot("workbay",root+yaw@Vector((12,-47,27)),yaw@Vector((615,-970,443)),157,(920,760))
    shot("banister",root+yaw@Vector((-7,12,36)),yaw@Vector((-300,1090,440)),130,(820,740))
if rear_slope:
    # Entrance on the left, rear wall on the right, with both eaves visible.
    shot("side",root+yaw@Vector((-5,-25,38)),yaw@Vector((0,-1000,225)),142,(1000,800))
if far:
    shot("far-side",root+yaw@Vector((1,-14,34)),yaw@Vector((-790,710,709)),184,(910,820))
    shot("landing",root+yaw@Vector((-9,0,36)),yaw@Vector((-575,465,1240)),170,(850,850))
shot("front",(26,-179,36),(0,-1000,590),182,(980,880))
shot("plan",root+yaw@Vector((0,-32,24)),yaw@Vector((0,0,1000)),192,(860,980))
rear=yaw@Vector((-290,970,352))
shot("back",root+Vector((0,0,38)),rear,145,(730,555))
if not draft:
    sun.data.energy=.065
    bg.inputs[1].default_value=.07
    bs.inputs["Emission Strength"].default_value=3
    shot("night",root+Vector((0,0,38)),rear,145,(730,555))
    rearCam=cam.copy()
    rearCam.data=cam.data.copy()
    rearCam.name="Rear window"
    sc.collection.objects.link(rearCam)
    cam.name="Entrance and drying terrace"
    shot("front-night",(26,-179,36),(0,-1000,590),182,(980,880))
    for obj,key,day,night in [(sun.data,"energy",3,.065),(bg.inputs[1],"default_value",.85,.07),
                               (bs.inputs["Emission Strength"],"default_value",0,3)]:
        for f,v in [(1,day),(2,night)]:
            setattr(obj,key,v)
            obj.keyframe_insert(data_path=key,frame=f)
    sc.frame_start=1
    sc.frame_end=2
    sc.timeline_markers.new("Day",frame=1)
    sc.timeline_markers.new("Night",frame=2)
    sc.frame_set(1)
    cam.location=Vector((31 if timber else 26,-1179,626))
    cam.rotation_euler=Vector((0,1000,-590)).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=182
    sc.render.resolution_x,sc.render.resolution_y=980,880
    sc.render.filepath="//Terrace-review.png"
    for m in bpy.data.materials:
        if m.use_nodes:
            img=next((n for n in m.node_tree.nodes if n.type=="TEX_IMAGE" and n.label=="B"),None)
            if img:m.node_tree.nodes.active=img
    sc.render.use_persistent_data=False
    sc["scope"]="Blender design study only. Day on frame 1. Night on frame 2. Hidden collection 04 for Quarter context."
    for img in bpy.data.images:
        if img.source=="FILE" and img.users and not img.packed_file:
            img.pack()
    bpy.ops.object.select_all(action="DESELECT")
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            sp=area.spaces.active
            sp.shading.color_type="TEXTURE"
            if timber:
                # Material preview shows the textile dyes over the painted atlas.
                sp.shading.type="MATERIAL"
                sp.shading.use_scene_lights=True
                sp.shading.use_scene_world=True
            sp.shading.show_backface_culling=True
            sp.overlay.show_overlays=False
            sp.region_3d.view_perspective="CAMERA"
            sp.region_3d.view_camera_zoom=8
    variant="Timber-Rail" if timber else "Inset-Stairs" if inset else "Far-Stairs" if far else "Stone-Terrace" if flight else "Open-Terrace"
    if rear_slope:
        variant="Low-Roofs"
    filename=str(target/f"Textile-Workshop-{variant}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=filename,compress=True)
    bpy.ops.wm.open_mainfile(filepath=filename)
    assert all(im.packed_file for im in bpy.data.images if im.source=="FILE" and im.users)
    sc=bpy.context.scene
    bs=next(m for m in bpy.data.materials if m.name.startswith("Terrace •")).node_tree.nodes["Principled BSDF"]
    for f,strength in ((2,3),(1,0)):
        sc.frame_set(f)
        assert bs.inputs["Emission Strength"].default_value==strength
    print("Reopened with packed textures. Day and night verified.",flush=True)
