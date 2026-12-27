"""Blender review of re-extracted FGX and packed, editable Standard meshes."""
import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector, Matrix
from math import radians
import numpy as np

w=Path(sys.argv[sys.argv.index('--')+1])
mode=sys.argv[-1]
idx=mode[0]
A="CSC_TAILORS_Textile_Workshop"
native=json.loads((w/"native.json").read_text())
placement=json.loads((w/"placements.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine="CYCLES"
sc.cycles.samples=5
sc.cycles.max_bounces=3
sc.cycles.use_denoising=True
sc.view_settings.view_transform="Standard"
sc.view_settings.exposure=-.08
sc.world=bpy.data.worlds.new("Sky")
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes["Background"]
bg.inputs[0].default_value=(.78,.85,1,1)
bg.inputs[1].default_value=.85
bpy.ops.object.light_add(type="SUN",location=(-400,-380,600))
sun=bpy.context.object
sun.rotation_euler=(-sun.location).to_track_quat("-Z","Y").to_euler()
sun.data.energy=3
sun.data.angle=radians(9)
sun.data.color=(1,.905,.77)
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type="ORTHO"
cam.data.clip_end=4000
sc.camera=cam

def group(n):
    g=bpy.data.collections.new(n)
    sc.collection.children.link(g)
    return g


def setup(parent, name, p, yaw):
    o=bpy.data.objects.new(name,None)
    parent.objects.link(o)
    o.location=p
    o.rotation_euler.z=radians(yaw)
    return o


def shader(lit):
    m=bpy.data.materials.new("Workshop • "+("Occupied" if lit else "Unlit"))
    m.use_nodes=True
    m.use_backface_culling=True
    nt=m.node_tree
    def node(t,x,y):
        a=nt.nodes.new("ShaderNode"+t)
        a.location=(x,y)
        return a
    def link(a,b):
        nt.links.new(a,b)
    def map_image(name,uv,y):
        img=node("TexImage",-880,y)
        img.image=bpy.data.images.load(str(w/"maps"/(name+".png")),check_existing=True)
        if name not in ("B","E"):
            img.image.colorspace_settings.name="Non-Color"
        img.image.pack()
        img.label=name
        img.extension='EXTEND'
        coords=node("UVMap",-1350,y)
        coords.uv_map=uv
        if uv=="UV3":
            link(coords.outputs[0],img.inputs[0])
        else:
            local=node("VectorMath",-1110,y)
            local.operation="MULTIPLY_ADD"
            local.inputs[1].default_value=(2,2,1)
            local.inputs[2].default_value=(0,-1,0)
            link(coords.outputs[0],local.inputs[0])
            link(local.outputs[0],img.inputs[0])
        return img.outputs[0]
    bs=nt.nodes.get("Principled BSDF")
    bs.inputs["Specular IOR Level"].default_value=.155
    rgb=map_image("B","UV1",650)
    if mode=="paint":
        link(rgb,bs.inputs["Base Color"])
        bs.inputs["Specular IOR Level"].default_value=0
        bs.inputs["Roughness"].default_value=1
    else:
        ao=map_image("AO","UV2",340)
        mix=node("MixRGB",-405,510)
        mix.blend_type="MULTIPLY"
        mix.inputs[0].default_value=.84
        link(rgb,mix.inputs[1])
        link(ao,mix.inputs[2])
        link(mix.outputs[0],bs.inputs["Base Color"])
        nm=node("NormalMap",-340,80)
        nm.uv_map="UV1"
        nm.inputs[0].default_value=.56
        link(map_image("N","UV1",40),nm.inputs["Color"])
        link(nm.outputs[0],bs.inputs["Normal"])
        inv=node("Invert",-320,-240)
        link(map_image("G","UV1",-260),inv.inputs[1])
        link(inv.outputs[0],bs.inputs["Roughness"])
        link(map_image("M","UV1",-560),bs.inputs["Metallic"])
        if lit:
            link(map_image("E","UV3",-860),bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value=0
    # Cull back faces in Cycles too, including the inward view through the door.
    geo=node("NewGeometry",110,550)
    clear=node("BsdfTransparent",130,-270)
    cut=node("MixShader",390,200)
    link(geo.outputs["Backfacing"],cut.inputs[0])
    link(bs.outputs[0],cut.inputs[1])
    link(clear.outputs[0],cut.inputs[2])
    out=nt.nodes.get("Material Output")
    out.location=(660,200)
    link(cut.outputs[0],out.inputs[0])
    return m


def add(g, raw, mat):
    m=bpy.data.meshes.new(raw["name"])
    vs=raw["vertices"]
    m.from_pydata([v["position"] for v in vs],[],[f[:3] for f in raw["triangles"]])
    m.update()
    assert not m.validate(verbose=True)
    for k in ["uv","uv2","uv3"]:
        layer=m.uv_layers.new(name=k.upper() if k!="uv" else "UV1")
        for l in m.loops:
            u,v=vs[l.vertex_index][k]
            layer.data[l.index].uv=(u,1-v)
    m.uv_layers.active_index=0
    for polygon in m.polygons:
        polygon.use_smooth=True
    m.normals_split_custom_set_from_vertices([v["normal"] for v in vs])
    m.materials.append(mat)
    o=bpy.data.objects.new(raw["name"],m)
    g.objects.link(o)
    return o


def render(title,center=(26,-179,36),delta=(0,-1000,620),span=180,dims=(920,920)):
    cam.location=Vector(center)+Vector(delta)
    cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=dims
    cam.data.ortho_scale=span
    sc.render.filepath=str(w/(title+'.png'))
    bpy.ops.render.render(write_still=True)


worked=group("01   Worked")
shell=group("02   Construction and Pillaged shell")
shell.hide_render=shell.hide_viewport=True
unlit=shader(False)
lit=shader(True)
for n,raw in native.items():
    o=add(shell if n.endswith("_CON+PIL") else worked,raw,lit if n==A else unlit)
    if n.endswith("_Cart") or n in ("WorkshopStock","WorkshopBreakage"):
        o.hide_render=True
        o.hide_set(True)
    if n in placement:
        x,y,z,ang=placement[n]
        o.location=(x,y,z)
        o.rotation_euler.z=radians(ang)
    o["source"]=n+".fgx"

bpy.ops.mesh.primitive_plane_add(size=1700)
floor=bpy.context.object
floor.name="Preview only • grass"
floor.hide_select=True
m=bpy.data.materials.new("Preview only • moss")
m.diffuse_color=(.22,.28,.119,1)
m.use_nodes=True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=m.diffuse_color
floor.data.materials.append(m)
cam.location=(26,-1179,656)
cam.rotation_euler=Vector((0,1000,-620)).to_track_quat("-Z","Y").to_euler()
cam.data.ortho_scale=180
sc.render.resolution_x=sc.render.resolution_y=1100
sc.render.filepath="//Textile-Standard.png"
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action="DESELECT")
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        sp=area.spaces.active
        sp.shading.color_type="TEXTURE"
        sp.shading.show_backface_culling=True
        sp.overlay.show_overlays=False
        sp.region_3d.view_perspective="CAMERA"
        sp.region_3d.view_camera_zoom=8
        sp.clip_end=6000
if mode in ("save","paint"):
    file=str(w/("Textile-Workshop-12.blend" if mode=="save" else "Paint-only.blend"))
    bpy.ops.wm.save_as_mainfile(filepath=file,compress=True)
    bpy.ops.wm.open_mainfile(filepath=file)
    sc=bpy.context.scene
    cam=sc.camera
    assert all(im.packed_file for im in bpy.data.images if im.source=="FILE" and im.filepath)
    assert sum(o.type=="MESH" and len(o.data.uv_layers)==3 for o in sc.objects)==len(native)
    print("Reopened native meshes with three UV channels and packed textures.")
    sc.cycles.samples=6
    render("standard" if mode=="save" else "paint-only",dims=(1040,1040))
    bpy.data.collections["01   Worked"].hide_render=True
    bpy.data.collections["02   Construction and Pillaged shell"].hide_render=False
    if mode=="save":
        render("shell")
