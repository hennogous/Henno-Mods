"""Background Blender entry point for one immutable build directory."""

import importlib
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.atlas import NAMES
from csc_model.ground import preview
from csc_model.occlusion import bake
from csc_model.scene import Assembly
from csc_model.stage import append_neighbours, append_site


def generate(recipe, out, stage, neighbours, fast, ground, loft_study=False, service_art=False):
    name = NAMES[recipe]
    if not bpy.app.background:
        raise RuntimeError("Run in a separate background Blender")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = recipe + " • original architecture"
    sc.cycles.seed = 0
    sc.cycles.device = "CPU"
    assembly = Assembly(out, name)
    design = importlib.import_module("csc_model.recipes." + recipe)
    if ground is None:
        design.build(assembly, legacy=True)
    elif service_art:
        design.build(assembly, loft_study=True, service_art=True)
    else:
        design.build(assembly, loft_study=loft_study)
    bake(sc, assembly.objects(), assembly.mat, out, name)
    if recipe == "herbalist" and (loft_study or service_art):
        from csc_model.window_light import map_loft

        map_loft(assembly.main.objects[0].data)
    main, delivery = assembly.main, assembly.extra
    if service_art:
        base = next(
            n
            for n in assembly.mat.node_tree.nodes
            if n.type == "TEX_IMAGE" and n.image.name == name + "_B.png"
        )
        normal_paint = base.image
        service_paint = bpy.data.images.load(str(out / (name + "_B_2.png")))
        service_paint.pack()
        base.image = service_paint
    append_site(stage)
    yard = preview(ground, design.GROUND, out) if ground else None
    sc.render.engine = "CYCLES"
    sc.cycles.max_bounces = 4
    sc.cycles.transparent_max_bounces = 48
    sc.cycles.use_denoising = True
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.1
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.resolution_x = sc.render.resolution_y = 1180
    sc.cycles.samples = 10
    bpy.context.preferences.filepaths.save_version = 0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                sp = area.spaces.active
                sp.region_3d.view_perspective = "CAMERA"
                sp.region_3d.view_camera_zoom = 2
                sp.overlay.show_overlays = False
                sp.shading.color_type = "TEXTURE"
    delivery.hide_viewport = delivery.hide_render = False
    sc.render.filepath = "//expanded.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (name + "-Expanded.blend")))
    if service_art:
        base.image = normal_paint
    delivery.hide_viewport = delivery.hide_render = True
    sc.render.filepath = "//standard.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")))
    near = append_neighbours(neighbours)

    def render(label, cam, sz, samples=6):
        near.hide_viewport = near.hide_render = cam not in ("Scale proof", "Neighbours")
        sc.camera = bpy.data.objects[cam]
        sc.render.resolution_x = sc.render.resolution_y = sz
        sc.cycles.samples = samples
        sc.render.filepath = str(out / (label + ".png"))
        bpy.ops.render.render(write_still=True)

    render("scale", "Scale proof", 510, 5)
    if yard:
        yard.hide_render = True
        render("scale-bare", "Scale proof", 510, 5)
        render("yard-bare", "Plan", 800, 4)
        yard.hide_render = False
        render("yard", "Plan", 800, 4)
    render("standard", "Review", 780 if fast else 1260, 6 if fast else 10)
    if fast and service_art:
        delivery.hide_viewport = delivery.hide_render = False
        base.image = service_paint
        render("expanded", "Review", 780)
        render("plan", "Plan", 800)
        delivery.hide_viewport = delivery.hide_render = True
        base.image = normal_paint
    if fast:
        render("quarter", "Neighbours", 830, 5)
        render("back", "Return", 700, 4)
        return
    render("back", "Return", 930)
    if service_art:
        base.image = service_paint
    delivery.hide_viewport = delivery.hide_render = False
    render("plan", "Plan", 920)
    render("expanded", "Review", 1260, 10)
    if not fast:
        render("expanded-scale", "Scale proof", 510)
        if service_art:
            base.image = normal_paint
        delivery.hide_viewport = delivery.hide_render = True
        render("quarter", "Neighbours", 1100, 8)
        clay = bpy.data.materials.new("Clay")
        clay.diffuse_color = (0.55, 0.47, 0.36, 1)
        for o in main.objects:
            o.data.materials[0] = clay
        render("clay", "Review", 920)


if __name__ == "__main__":
    recipe, out, stage, neighbours, mode, ground, *flags = sys.argv[sys.argv.index("--") + 1 :]
    if flags not in ([], ["--loft-study"], ["--loft-study", "--herbalist-service"]):
        raise ValueError(flags)
    generate(
        recipe,
        Path(out),
        Path(stage),
        Path(neighbours),
        mode == "draft",
        Path(ground) if ground != "-" else None,
        bool(flags),
        "--herbalist-service" in flags,
    )
