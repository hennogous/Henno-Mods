"""Blender background worker. One disposable, local inspection scene per selection."""

import json
from pathlib import Path
import sys
import traceback

import bpy
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ae_asset_render_blender import Builder


class Inspector(Builder):
    def image(self, texture, channel):
        # Direct, packed local inspection. Avoid a PNG round trip and preserve DDS levels.
        src = texture["source"]
        colour = "sRGB" if channel in ("BaseColor", "Emissive") else "Non-Color"
        if (src, colour) not in self.images:
            image = bpy.data.images.load(src, check_existing=False)
            image.colorspace_settings.name = colour
            image.alpha_mode = "CHANNEL_PACKED"
            if not all(image.size):
                raise ValueError(f"Undecodable texture {src}")
            image.pack()
            self.images[src, colour] = image
        return self.images[src, colour]

    def material(self, key, uvcount):
        material = super().material(key, uvcount)
        material["source"] = self.job["materials"][key]["id"]
        if "decal" in self.job["materials"][key]["shader"].lower():
            material["card"] = True
            tree = material.node_tree
            if "BaseColor" in tree.nodes:
                tree.links.new(
                    tree.nodes["BaseColor"].outputs["Alpha"],
                    tree.nodes["Principled BSDF"].inputs["Alpha"],
                )
        return material


def native(job, scene):
    builder = Inspector(job, "sv")
    builder.assemble(job["root"], root=True)
    meshes, cards = [], []
    for obj in builder.objects:
        if obj.active_material.get("card"):
            # Project to the inspection floor. Leave the source assembly unchanged.
            for v in obj.data.vertices:
                p = obj.matrix_world @ v.co
                p.z = 0.01 + len(cards) * 0.001
                v.co = obj.matrix_world.inverted() @ p
            obj.visible_shadow = False
            cards.append(obj)
        else:
            meshes.append(obj)
    return meshes, cards, sorted(set(builder.warnings))


def study(job, scene):
    with bpy.data.libraries.load(job["blend"], link=False) as (source, load):
        prefixes = ("10 ", "20 ", "30 ") if job["expanded"] else ("10 ", "30 ")
        load.collections = [n for n in source.collections if n.startswith(prefixes)]
    meshes, cards = [], []
    for group in load.collections:
        group.hide_render = group.hide_viewport = False
        scene.collection.children.link(group)
        for obj in group.objects:
            if obj.get("ground_instance"):
                cards.append(obj)
            elif obj.get("purpose") == "Procedural study":
                meshes.append(obj)
    bpy.context.view_layer.update()
    return meshes, cards, []


def stats(meshes, cards, procedural):
    if not meshes:
        raise ValueError("No visible non-decal geometry")
    parts = []
    textures = {}
    points = []
    for o in meshes:
        m = o.data
        points.extend(o.matrix_world @ v.co for v in m.vertices)
        mat = o.active_material
        for n in mat.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                textures[n.image.name] = list(n.image.size)
        if procedural:
            # The scene decoder rejects packed, labelled external maps. Count
            # UV splits directly, without interpreting preview material nodes.
            ids = {
                (
                    loop.vertex_index,
                    *(round(a, 8) for uv in m.uv_layers for a in uv.data[loop.index].uv),
                )
                for loop in m.loops
            }
            vertices = len(ids)
        else:
            vertices = len(m.vertices)
        parts.append(
            dict(
                name=o.get("ae_asset", o.name),
                group=o.get("ae_group", ""),
                material=mat.get("source", mat.name),
                uv=len(m.uv_layers),
                vertices=vertices,
                triangles=len(m.loop_triangles),
            )
        )
    p = np.asarray(points, dtype=float)
    lo, hi = p.min(axis=0), p.max(axis=0)
    return dict(
        vertices=sum(r["vertices"] for r in parts),
        triangles=sum(r["triangles"] for r in parts),
        size=(hi - lo).round(2).tolist(),
        top=round(float(hi[2]), 2),
        bottom=round(float(lo[2]), 2),
        parts=parts,
        textures=textures,
        decals=sum(len(o.data.loop_triangles) for o in cards),
    ), p


def setup(job, scene):
    # Use the same light, camera angle and world for both sources. Don't
    # bring in the study's roads, neighbours, painted ground or props.
    with bpy.data.libraries.load(job["stage"], link=False) as (_, load):
        load.objects = ["Review", "Plan", "Review_Key"]
        load.worlds = ["Review World"]
    for obj in load.objects:
        scene.collection.objects.link(obj)
    scene.world = load.worlds[0]
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 48
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.1
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = scene.render.resolution_y = 480
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    return load.objects[:2]


def build(job, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.context.preferences.filepaths.save_version = 0
    procedural = "blend" in job
    meshes, cards, warnings = (study if procedural else native)(job, scene)
    bpy.context.view_layer.update()
    meta, p = stats(meshes, cards, procedural)
    meta.update(state=job["state"], warnings=warnings, resource=job.get("resource"))
    review, plan = setup(job, scene)
    scene["reference_only"] = "Local inspection snapshot. Do not export to CSC."
    scene["source"] = job.get("blend", job.get("root"))
    # Use the ground point at the centre of the XY bounds as the common
    # datum. Never rescale any geometry. Record each projection in game units.
    centre = Vector((*((p.max(0) + p.min(0))[:2] / 2), 0))
    floor = bpy.data.meshes.new("Datum")
    floor.from_pydata(
        [(-3500, -3500, 0), (3500, -3500, 0), (3500, 3500, 0), (-3500, 3500, 0)], [], [(0, 1, 2, 3)]
    )

    def matte(name, colour):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bs = mat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*colour, 1)
        bs.inputs["Roughness"].default_value = 0.95
        return mat

    neutral = matte("Limestone", (0.52, 0.45, 0.36))
    floor_mat = matte("Ground", (0.15, 0.19, 0.155))
    floor.materials.append(floor_mat)
    scene.collection.objects.link(bpy.data.objects.new("Inspection ground", floor))

    def frame(camera):
        rot = camera.rotation_euler.to_matrix()
        pts = p
        if camera == plan and cards:
            pts = np.vstack(
                (p, np.array([o.matrix_world @ v.co for o in cards for v in o.data.vertices]))
            )
        coords = (pts - np.array(centre)) @ np.asarray(rot)
        lo, hi = coords.min(0), coords.max(0)
        # Keep ground margins consistent even when a mesh extends below grade.
        span = max(48.0, float(max(2 * abs(lo[0]), 2 * abs(hi[0]), hi[1] - lo[1])) * 1.17)
        offset = float((hi[1] + lo[1]) / 2)
        camera.data.ortho_scale = span
        camera.data.clip_end = max(5000, 8 * span)
        camera.location = centre + rot @ Vector((0, offset, max(span * 3, 500)))
        scene.camera = camera
        return dict(span=span, offset=offset)

    def render(label):
        scene.render.filepath = str(out / (label + ".png"))
        bpy.ops.render.render(write_still=True)

    for o in cards:
        o.hide_render = True
    meta["angle"] = frame(review)
    render("paint")
    for o in cards:
        o.hide_render = False
    meta["plan"] = frame(plan)
    render("plan")
    frame(review)
    scene.render.filepath = "//inspection.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "inspection.blend"))
    for o in cards:
        o.hide_render = True
    for o in meshes:
        o.data.materials[0] = neutral
    render("clay")
    (out / "report.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    assert bpy.app.background
    queue = Path(sys.argv[-1])
    for filename in json.loads(queue.read_text()):
        path = Path(filename)
        try:
            build(json.loads(path.read_text()), path.parent)
            print("READY", path.parent.name, flush=True)
        except Exception:
            (path.parent / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
            traceback.print_exc()
