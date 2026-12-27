"""Save independent, weighted Standard review masters and test the reopened files."""
import bpy
import sys
import json
import math
from pathlib import Path
from mathutils import Vector
import numpy as np

sys.dont_write_bytecode=True
tools=Path(__file__).resolve().parents[2]/"blender"
sys.path[:0]=[str(tools),str(tools/"scene_export")]
from csc_scene_validation import validate_current_scene,suspend_csc_repairs
from decode_blend import decode_mesh

w=Path(sys.argv[sys.argv.index("--")+1])
folder=w/"Masters"
folder.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
A="CSC_TAILORS_Tailor"


def save(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name="Review"
    source="Tailor-13.blend" if (w/'site.json').exists() else "Tailor-08.blend"
    if (w/'Tailor-15.blend').exists():source="Tailor-15.blend"
    if (w/'Tailor-16.blend').exists():source="Tailor-16.blend"
    with bpy.data.libraries.load(str(w/source)) as (src,load):
        load.objects=list(src.objects)
    obj=next(o for o in load.objects if o.get("source")==name+".fgx")
    obj.hide_render=obj.hide_viewport=False
    obj.location=(0,0,0)
    obj.rotation_euler=(0,0,0)
    owner=A+"_CON+PIL" if name in ("TailorStock","TailorBreakage") else name
    obj["source_asset_id"]=owner
    obj["export_role"]="building_geometry"
    obj.active_material.name="Surface"
    service_only=name.endswith("_Cart") or (name.endswith("_Kiosk") and source!="Tailor-16.blend")
    obj.active_material["civ_material"]=A+("_Paint_2" if service_only else "_Paint")
    if name=="TailorStock":
        obj.active_material["civ_visible_states"]=["Construction"]
    elif name=="TailorBreakage":
        obj.active_material["civ_visible_states"]=["Pillaged"]
        obj.active_material["civ_state_parameters"]=json.dumps({"Pillaged":{"BurnMaterial":"DefaultBurnMaterial"}})
    elif name.endswith("_CON+PIL"):
        obj.active_material["civ_visible_states"]=["Construction","Pillaged"]
        obj.active_material["civ_state_parameters"]=json.dumps({"Pillaged":{"BurnMaterial":"DefaultBurnMaterial"}})
    elif service_only:
        obj.active_material["civ_visible_states"]=["Worked"]
    else:
        obj.active_material["civ_visible_states"]=["Worked","Unworked"]
    s.collection.objects.link(obj)
    bpy.ops.object.armature_add()
    rig=bpy.context.object
    rig.name=rig.data.name=owner
    rig.data.bones[0].name="Bone"
    obj.parent=rig
    obj.modifiers.new(name="Static",type="ARMATURE").object=rig
    obj.vertex_groups.new(name="Bone").add(list(range(len(obj.data.vertices))),1.,"REPLACE")
    s.camera=next(o for o in load.objects if o.type=="CAMERA")
    sun=next(o for o in load.objects if o.type=="LIGHT")
    sun.name="Review_Key"
    s.collection.objects.link(s.camera)
    s.collection.objects.link(sun)
    sun.data.energy=3.2
    sun.data.color=(1,.92,.8)
    sun.data.angle=math.radians(6)
    sun.data.use_shadow=True
    bpy.context.view_layer.update()
    low,high=np.asarray(obj.bound_box).min(0),np.asarray(obj.bound_box).max(0)
    low[2]=max(0,low[2])
    s.camera.location=Vector((low+high)*.5)+Vector((0,-1000,620))
    s.camera.data.ortho_scale=np.linalg.norm(high-low)*1.13
    s.render.resolution_x=s.render.resolution_y=900
    export=bpy.data.scenes.new("Export")
    export.collection.objects.link(obj)
    export.collection.objects.link(rig)
    world=bpy.data.worlds.new("Review world")
    world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs[0].default_value=(.7,.8,1,1)
    bg.inputs[1].default_value=.65
    for scene,view,ev in [(s,"Standard",-.1),(export,"AgX",.35)]:
        scene["asset_id"]=owner
        scene.world=world
        scene.render.engine="CYCLES"
        scene.view_settings.view_transform=view
        scene.view_settings.exposure=ev
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.shading.color_type="TEXTURE"
            space.shading.show_backface_culling=True
            space.overlay.show_overlays=False
            space.clip_end=6000
            space.region_3d.view_perspective="CAMERA"
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=obj
    for node in obj.active_material.node_tree.nodes:
        if node.type=="TEX_IMAGE":
            image=node.image
            if image.packed_file:
                image.unpack(method="REMOVE")
            image.filepath="//../maps/"+node.label+".png"
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(name+".blend")),compress=True,relative_remap=False)


def check(name,mesh):
    bpy.ops.wm.open_mainfile(filepath=str(folder/(name+".blend")),load_ui=False,use_scripts=False)
    report=validate_current_scene()
    (folder/(name+".json")).write_text(json.dumps(report,indent=2))
    assert report["automated_pass"],report["findings"]
    assert report["counts"]["main_vertices"]==len(mesh["vertices"]), report["counts"]
    bpy.context.window.scene=bpy.data.scenes["Export"]
    bpy.context.view_layer.update()
    obj=next(o for o in bpy.context.scene.objects if o.type=="MESH")
    recovered=decode_mesh(obj,obj.matrix_world)
    assert len(mesh["vertices"])==len(recovered["vertices"])
    # The Blender decoder may reorder vertices and recalculate tangent frames.
    # Compare ordered triangle corners and all three UV sets at native precision.
    def corners(data):
        v=np.asarray(data["vertices"])
        return v[np.asarray(data["triangles"])[:,:3]][:,:,np.r_[0:3,12:18]]
    delta=abs(corners(mesh)-corners(recovered)).max()
    print(name,len(recovered["vertices"]),len(recovered["triangles"]),delta,flush=True)
    assert delta<.0001
    # The V component points down in the native map. Preserve mirrored
    # islands instead of assuming all faces have the same tangent parity.
    vs=np.array(recovered["vertices"])
    triangles=vs[np.array(recovered["triangles"])[:,:3]]
    d=triangles[:,1:]-triangles[:,:1]
    down=np.linalg.solve(d[:,:,12:14],d[:,:,:3])[:,1]
    assert np.all(np.sum(-down*triangles[:,:,9:12].mean(axis=1),axis=1)>0),name
    # Export positions, normals, tangents and three UV sets read from the
    # saved blend itself. Retain the source material and mesh identities.
    return dict(mesh,vertices=recovered["vertices"],triangles=recovered["triangles"])


rebuilt=[]
with suspend_csc_repairs():
    for model in json.loads((w/"models.json").read_text()):
        if sys.argv[-1] not in ("verify","rebuild"):
            save(model["asset_id"])
        exported=check(model["asset_id"],model["meshes"][0])
        rebuilt.append(dict(model,meshes=[exported]))
if sys.argv[-1]=="rebuild":
    target=Path(sys.argv[-2])
    target.mkdir(exist_ok=True)
    (target/"models.json").write_text(json.dumps(rebuilt,allow_nan=False))
