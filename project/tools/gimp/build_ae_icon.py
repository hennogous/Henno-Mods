"""Build a CSC building icon in GIMP from an AE render and hand-authored paths.

Run with normal Python. The same file runs inside GIMP's batch interpreter.
See project/docs/art/2d/building-icons.md for the art decisions and inputs.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess


def build(job):
    import gi
    gi.require_version("Gimp", "3.0")
    gi.require_version("Gegl", "0.4")
    from gi.repository import Gimp, Gio, Gegl
    mode = Gimp.RunMode.NONINTERACTIVE
    stem = Path(job["output"])
    xcf = stem.with_suffix(".xcf")
    dx, dy = job["shift"]
    paths = json.loads(Path(job["paths"]).read_text(encoding="utf-8-sig"))
    if not isinstance(paths, dict) or not all(isinstance(d, str) for d in paths.values()):
        raise ValueError("Expected a mapping from path names to SVG path data")

    def file(path):
        return Gio.File.new_for_path(str(path))

    def run_procedure(name, image, target=None):
        proc = Gimp.get_pdb().lookup_procedure(name)
        config = proc.create_config()
        config.set_property("run-mode", mode)
        config.set_property("image", image)
        if target:
            config.set_property("file", file(target))
        if proc.run(config).index(0) != Gimp.PDBStatusType.SUCCESS:
            raise RuntimeError(name)

    image = Gimp.file_load(mode, file(job["render"]))
    base = image.get_layers()[0]
    if (image.get_width(), image.get_height()) != (1024, 1024) or not base.has_alpha():
        raise ValueError("Expected a transparent 1024 px AE icon input")
    image.select_item(Gimp.ChannelOps.REPLACE, base)
    _, visible, x, y, r, b = Gimp.Selection.bounds(image)
    # The outer edge extends 8 + 22/2 pixels beyond the alpha selection.
    if not visible or min(x + dx, y + dy, 1024 - r - dx, 1024 - b - dy) < 20:
        raise ValueError("Check shift and framing, exterior stroke would clip")
    Gimp.Selection.none(image)
    base.set_name(stem.name + " | AE render")
    base.set_offsets(dx, dy)
    base.resize_to_image_size()

    def layer(name, group=None):
        item = Gimp.Layer.new(image, name, 1024, 1024, Gimp.ImageType.RGBA_IMAGE,
                              100.0, Gimp.LayerMode.NORMAL)
        image.insert_layer(item, group, 0)
        item.fill(Gimp.FillType.TRANSPARENT)
        return item

    Gimp.context_push()
    Gimp.context_set_foreground(Gegl.Color.new("black"))
    Gimp.context_set_opacity(100.)
    Gimp.context_set_stroke_method(Gimp.StrokeMethod.LINE)
    Gimp.context_set_line_width_unit(Gimp.Unit.pixel())
    Gimp.context_set_line_cap_style(Gimp.CapStyle.ROUND)
    Gimp.context_set_line_join_style(Gimp.JoinStyle.ROUND)
    Gimp.context_set_line_dash_pattern([])
    outside = layer("Silhouette | grow 8, stroke 22 px")
    image.select_item(Gimp.ChannelOps.REPLACE, base)
    # A heavy silhouette inside a narrow opening can fill it completely
    # (e.g. open spars on the Wind Mill). Flood the selection only. The
    # render keeps its alpha and the artist outlines the holes separately.
    if job.get("exterior_only") and not Gimp.Selection.flood(image):
        raise RuntimeError("Cannot isolate exterior silhouette")
    if not Gimp.Selection.grow(image, 8):
        raise RuntimeError("Cannot grow silhouette")
    run_procedure("plug-in-sel2path", image)
    silhouette = image.get_paths()[0]
    silhouette.set_name("Exterior | 22 px")
    silhouette.set_visible(False)
    Gimp.context_set_line_width(22.)
    if not outside.edit_stroke_selection():
        raise RuntimeError("Cannot stroke silhouette")
    Gimp.Selection.none(image)

    # Reuse the non-destructive grade only. Template paths belong to another building.
    template = Gimp.file_load(mode, file(job["template"]))
    stack = ["gimp:brightness-contrast", "gegl:unsharp-mask", "gegl:mean-curvature-blur"]
    matches = [l.get_filters() for l in template.get_layers()
               if [f.get_operation_name() for f in l.get_filters()] == stack]
    if len(matches) != 1:
        raise ValueError("Expected one graded template layer with the CSC filter stack")
    for old in reversed(matches[0]):
        new = Gimp.DrawableFilter.new(base, old.get_operation_name(), "")
        for param in old.get_config().list_properties():
            new.get_config().set_property(param.name, old.get_config().get_property(param.name))
        new.update()
        base.append_filter(new)
    template.delete()

    group = Gimp.GroupLayer.new(image, "Interior | 7 px")
    image.insert_layer(group, None, 0)
    Gimp.context_set_line_width(7.)
    for name, d in paths.items():
        if any(c in d for c in '"<>&'):
            raise ValueError("Supply only path data for " + name)
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" '
               f'viewBox="0 0 1024 1024"><path transform="translate({dx},{dy})" '
               f'd="{d}" fill="none"/></svg>')
        ok, items = image.import_paths_from_string(svg, len(svg.encode()), True, False)
        if not ok or len(items) != 1:
            raise ValueError("Invalid SVG path " + name)
        path = items[0]
        path.set_name(name)
        path.set_visible(False)
        if not layer(name, group).edit_stroke_item(path):
            raise RuntimeError("Cannot stroke " + name)
    image.set_selected_layers([base])
    if not Gimp.file_save(mode, image, file(xcf)):
        raise RuntimeError("XCF save failed")
    image.delete()

    # Export from the saved master. Fit a separate flat 256 px canvas for the atlas.
    check = Gimp.file_load(mode, file(xcf))
    saved = check.get_layers()
    if ({p.get_name() for p in check.get_paths()} != set(paths) | {"Exterior | 22 px"}
            or {l.get_name() for l in saved[0].get_children()} != set(paths)
            or [f.get_operation_name() for f in saved[-1].get_filters()] != stack):
        raise RuntimeError("Saved XCF lost paths, layers or filters")
    png = stem.with_suffix(".png")
    run_procedure("file-png-export", check, png)
    check.delete()
    icon = Gimp.file_load(mode, file(png))
    art = icon.get_layers()[0]
    icon.select_item(Gimp.ChannelOps.REPLACE, art)
    _, _, x, y, r, b = Gimp.Selection.bounds(icon)
    Gimp.Selection.none(icon)
    icon.crop(r - x, b - y, x, y)
    scale = 220 / max(r - x, b - y)
    w, h = round((r - x) * scale), round((b - y) * scale)
    Gimp.context_set_interpolation(Gimp.InterpolationType.NOHALO)
    icon.scale(w, h)
    icon.resize(256, 256, (256 - w) // 2, (256 - h) // 2)
    art.resize_to_image_size()
    run_procedure("file-png-export", icon, str(stem) + "_Output.png")
    icon.delete()
    Gimp.context_pop()
    print(f"Verified {len(paths)} interior paths, exterior and filters in {xcf}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("render", "paths", "template", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--shift", type=int, nargs=2, default=[0, 0], metavar=("X", "Y"))
    parser.add_argument("--exterior-only", action="store_true",
                        help="Reserve enclosed openings for the hand-drawn interior paths")
    parser.add_argument("--gimp", type=Path, default=Path.home() /
                        "AppData/Local/Programs/GIMP 3/bin/gimp-console-3.exe")
    args = parser.parse_args()
    job = {key: str(getattr(args, key).resolve(strict=True)) for key in ("render", "paths", "template")}
    stem = args.output.resolve()
    if stem.suffix:
        parser.error("Pass an output stem without an extension")
    outputs = [stem.with_suffix(".xcf"), stem.with_suffix(".png"), Path(str(stem) + "_Output.png")]
    if any(p.exists() for p in outputs):
        parser.error("Choose a fresh output stem to preserve existing artwork")
    stem.parent.mkdir(parents=True, exist_ok=True)
    job.update(output=str(stem), shift=args.shift, exterior_only=args.exterior_only)
    gimp = args.gimp.resolve(strict=True)
    batch = f"exec(open({str(Path(__file__).resolve())!r}, encoding='utf-8').read())"
    subprocess.run([gimp, "--new-instance", "--no-interface", "--no-splash",
                    "--batch-interpreter=python-fu-eval", "--batch=" + batch, "--quit"],
                   env=dict(os.environ, CSC_BUILD_ICON_JOB=json.dumps(job)), cwd=gimp.parent, check=True)
    if not all(p.is_file() and p.stat().st_size for p in outputs):
        raise RuntimeError("GIMP did not complete the icon export")


if "CSC_BUILD_ICON_JOB" in os.environ:
    build(json.loads(os.environ["CSC_BUILD_ICON_JOB"]))
elif __name__ == "__main__":
    main()
