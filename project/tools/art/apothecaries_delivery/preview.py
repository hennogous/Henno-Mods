"""Animate the saved review_quarter_base scene from the round-tripped FGX files."""
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, bpy.utils.user_resource("SCRIPTS", path="addons"))
from civ6_animation import core

out, nexus = sys.argv[sys.argv.index("--")+1:]
out = Path(out)
source = Path(__file__).resolve().parents[4]/"Civ Supply Chains"
name = "CSC_APOTHECARIES_Delivery"
donkey = "CSC_ALL_Delivery_Donkey"
scene = bpy.context.scene
assert scene.get("review_only")
parts = [o for o in scene.objects if f"/{name}/" in o.get("ae_semantic_path","")]
basket, = [o for o in parts if "/Delivery_Cargo_1/" in o["ae_semantic_path"]]
origin = next(o.matrix_world.copy() for o in parts if o.get("ae_asset")==name)
materials = {o["ae_semantic_path"].split("/")[-2]:o.active_material for o in parts}
for o in parts:
    if o!=basket:
        bpy.data.objects.remove(o,do_unlink=True)


def holder(label, matrix):
    pivot=bpy.data.objects.new(label,None)
    scene.collection.objects.link(pivot)
    pivot.matrix_world=matrix
    return pivot


def native(folder, ident, anchor):
    before=set(scene.objects)
    rig,_=core.import_native(folder/"Animations"/(ident+".fgx"),folder/"Geometries"/(ident+".fgx"),nexus)
    rig.parent=anchor
    rig.hide_set(True)
    for o in set(scene.objects)-before:
        if o.type=="MESH":
            o.data.materials.clear()
            o.data.materials.append(materials[o.name.removesuffix("#M")])
            for i,layer in enumerate(o.data.uv_layers):
                layer.name="UV"+str(i+1)


root=holder("Delivery anchor",origin)
native(out/"stage",name,root)
# NA2 world tracks include all animated ancestors in delivery space.
# The shared donkey's own action remains independent of its travelling pivot.
clip=core.parse_na2(out/"verify/clip.na2")[0]
for bone in ("DonkeyPath","Cargo"):
    p=holder(bone,Matrix.Identity(4))
    p.parent=root
    p.rotation_mode="QUATERNION"
    previous=None
    for i,values in enumerate(clip["tracks"][bone]):
        loc,q,scale=core.world_matrix(values).decompose()
        if previous is not None:
            q.make_compatible(previous)
        previous=q.copy()
        p.location,p.rotation_quaternion,p.scale=loc,q,scale
        for channel in ("location","rotation_quaternion","scale"):
            p.keyframe_insert(channel,frame=i+1)
    if bone=="Cargo":
        basket.parent=p
        basket.matrix_basis=Matrix.Scale(.66,4)
    else:
        native(source,donkey,p)

scene.frame_start,scene.frame_end=1,2041
scene.render.fps=30
scene.frame_set(421)
for label,t in [("Departure",2),("Turn",8),("Well",14),("Dock",25),("Lift",32),
                ("Empty return",42),("Home",55),("Doors closed",59)]:
    scene.timeline_markers.new(label,frame=30*t+1)
cam=scene.camera
bpy.ops.wm.save_as_mainfile(filepath=str(out/"Classical_03.blend"))
scene.render.resolution_x,scene.render.resolution_y=820,640
scene.cycles.samples=4
for tag,t,target,offset,width in [
    ("leaving",4,(-24,-163,29),(-820,-620,478),220),
    ("well",14,(0,0,14),(0,-980,850),740),
    ("crane",31,(-83,144,36),(-600,-850,720),290),
    ("return",56,(-24,-163,29),(-820,-620,478),220),
    ("closed",60,(-24,-163,29),(-820,-620,478),220)]:
    scene.frame_set(t*30+1)
    cam.location=Vector(target)+Vector(offset)
    cam.rotation_euler=(-Vector(offset)).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=width
    scene.render.filepath=str(out/(tag+".png"))
    bpy.ops.render.render(write_still=True)
