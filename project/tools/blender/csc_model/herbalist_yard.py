"""Append construction stock and rack debris to the production Herbalist CN6.

Run after the house and shell bake. Keep their occupied AO rectangles fixed.
Use the normal house material on each new group and let the AST select states.
"""
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.occlusion import bake
from csc_model.validate import check_uv

HERO = "CSC_APOTHECARIES_Herbalist"
STEM = HERO + "_CON+PIL"
GROUPS = ("YardStock", "RackBreakage")
ORIGIN = Vector((18, -179.96036, 0))
TURN = Matrix.Rotation(math.radians(11), 3, "Z")


def panels(damaged):
    """Timber grain along the cut. Use small crops of the actual slate swatch."""
    def board(a, b, width, depth, *, slate=False, buried=False, sample=0):
        along = Vector(b) - Vector(a)
        side = Vector((-along.y, along.x, 0)).normalized() * width
        up = along.cross(side).normalized() * depth
        corner = Vector(a) - side / 2 - up / 2
        points = [ORIGIN + TURN @ (corner + x*along + y*side + z*up)
                  for z in range(2) for y in range(2) for x in range(2)]
        faces = [(4, 5, 7, 6), (0, 1, 5, 4), (3, 2, 6, 7),
                 (2, 0, 4, 6), (1, 3, 7, 5)]
        if not buried:
            faces.append((2, 3, 1, 0))
        for i, face in enumerate(faces):
            quad = [points[k] for k in face]
            length = (quad[1] - quad[0]).length
            height = (quad[3] - quad[0]).length
            if slate:
                x, y = 138 + 25 * (sample % 3), 34 + 24 * (sample % 3)
                w, h = 20, 15 if i == 0 else 6
            else:
                x, y = 264 + sample * 6, 19 + (sample * 31 + i * 19) % 80
                w, h = min(90, length * 3.2), min(21, height * 3.2)
            uv = [(x, y+h), (x+w, y+h), (x+w, y), (x, y)]
            yield quad, uv

    if not damaged:
        # Stack two courses just inside the front post, clear of the scaffold.
        yield from board((35, -31, -.5), (35, -5, -.5), 4.5, 6, buried=True)
        yield from board((40, -30, -.5), (40, -4, -.5), 4.5, 6, buried=True, sample=1)
        yield from board((37, -29, 3.9), (38, -5, 3.9), 5, 2.8, sample=2)
        # One uncut rail propped against the outside of the back upright.
        yield from board((72, -4, -1), (63.5, 7, 26), 3.6, 3, sample=3)
        yield from board((63, -27, -.2), (72, -27, -.2), 7, 6, slate=True, buried=True)
        yield from board((63.4, -27.4, 3.65), (72, -26.6, 3.65), 7, 1.7, slate=True, sample=1)
    else:
        # One end of the fallen awning rail rests on the broken rack.
        yield from board((39, -7, -.5), (62, -21, 14), 3.6, 3.4)
        yield from board((37, -24, -.9), (50, -16, -.9), 4.1, 5.2, buried=True, sample=2)
        yield from board((63, -13, -1), (75, -7, -1), 3.4, 5.8, buried=True, sample=3)
        yield from board((32, -14, -.6), (38.5, -12, -.6), 5.4, 4, slate=True, buried=True)
        yield from board((42, -20.5, 3.6), (46, -27, .3), 5.8, 2.4, slate=True, sample=1)
        yield from board((65, -27, -.6), (72, -24.8, -.6), 5.6, 4, slate=True, buried=True, sample=2)


def make_object(name, material):
    points, uv = [], []
    for quad, coords in panels(name == "RackBreakage"):
        points.extend(quad)
        uv.extend((u/1024, 1-v/1024) for u, v in coords)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [list(range(i, i+4)) for i in range(0, len(points), 4)])
    mesh.update()
    layer = mesh.uv_layers.new(name="UV1")
    for item, pair in zip(layer.data, uv, strict=True):
        item.uv = pair
    mesh.materials.append(material)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def reserve(objects, out, original, *, occupied=None):
    """Fit the extra faces in the empty ends of existing AO rows, with full padding."""
    grid = np.zeros((1024, 1024), np.uint8) if occupied is None else occupied.copy()
    pad = original["pad"]
    for x, y, w, h in original["rects"]:
        grid[y-pad:y+h+pad, x-pad:x+w+pad] = 1
    rects, faces = [], []
    for ob in objects:
        mesh = ob.data
        mesh.uv_layers.new(name="UV2", do_init=False)
        mesh.uv_layers.new(name="UV3", do_init=False)
        for face in mesh.polygons:
            a, b, c, _ = [mesh.vertices[k].co for k in face.vertices]
            faces.append(((a-b).length, (b-c).length, mesh, face))
    for length, height, mesh, face in sorted(faces, key=lambda f: -max(f[:2])):
        w, h = [max(5, math.ceil(n * 1.15)) for n in (length, height)]
        # Integral image of occupied texels. Try a quarter turn on narrow strips.
        summed = np.pad(grid.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        for rotate in (False, True):
            if rotate:
                w, h = h, w
            a, b = w + pad*2, h + pad*2
            used = summed[b:, a:] + summed[:-b, :-a] - summed[:-b, a:] - summed[b:, :-a]
            free = np.flatnonzero(used == 0)
            if len(free):
                y, x = (int(t)+pad for t in divmod(free[0], used.shape[1]))
                break
        else:
            raise ValueError("No padded space for the yard. Repack the state sheet.")
        grid[y-pad:y+h+pad, x-pad:x+w+pad] = 1
        rects.append((x, y, w, h))
        corners = [(0, 0), (1, 0), (1, 1), (0, 1)]
        for idx, (u, v) in zip(face.loop_indices, corners, strict=True):
            if rotate:
                u, v = 1-v, u
            mesh.uv_layers["UV2"].data[idx].uv = ((x+w*u)/1024, (y+h*v)/1024)
            mesh.uv_layers["UV3"].data[idx].uv = (.01+.002*u, .01+.002*v)
    (out / "islands.json").write_text(json.dumps(dict(rects=rects, dimension=1024, pad=pad)))
    if occupied is None:
        combined = dict(original, rects=original["rects"] + rects, yard_faces=len(rects))
        (out / "Herbalist_States_islands.json").write_text(json.dumps(combined))


def export(ob, *, material=HERO + "_Paint", cell=(0, 0)):
    mesh = ob.data
    mesh.calc_tangents(uvmap="UV1")
    yield f'mesh:"{ob.name}"'
    yield "materials"
    yield f'"{material}"'
    yield "vertices"
    for loop in mesh.loops:
        if loop.vertex_index != loop.index:
            raise ValueError("Expected independent face corners")
        values = [*mesh.vertices[loop.vertex_index].co, *loop.normal, *loop.tangent, *loop.bitangent]
        for i, layer in enumerate(mesh.uv_layers):
            u, v = layer.data[loop.index].uv
            scale = .5 if i == 1 else 1
            if i == 1:
                values.extend(((cell[0]+u)*scale, (cell[1]+1-v)*scale))
            else:
                values.extend((u, 1-v))
        yield " ".join(f"{n:.9f}" for n in values) + " 1 1 1 1 1 1 1 1 255 0 0 0 0 0 0 0"
    yield "triangles"
    mesh.calc_loop_triangles()
    for triangle in mesh.loop_triangles:
        yield " ".join(map(str, triangle.vertices)) + " 0"


def main(quarter, out):
    if out.is_relative_to(quarter) or out.is_relative_to(Path(__file__).resolve().parents[4]):
        raise ValueError("Use a separate staging directory")
    out.mkdir(parents=True, exist_ok=True)
    source = quarter / "Herbalist/_FINAL/CN6" / (STEM + ".cn6")
    lines = source.read_text().splitlines()
    atlas = quarter / "Atlas"
    original = json.loads((atlas / "Herbalist_States_islands.json").read_text())
    seed = atlas / "Herbalist_States_A.png"
    if "yard_faces" in original:
        original["rects"] = original["rects"][:-original.pop("yard_faces")]
        seed = atlas / "Herbalist_House_A.png"
    if 'mesh:"YardStock"' in lines:
        lines = lines[:lines.index('mesh:"YardStock"')] + ["end"]
    if [s for s in lines if s.startswith("mesh:")] != [f'mesh:"{HERO}_Shell"', 'mesh:"Scaffolding"']:
        raise ValueError("Review changed production groups")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new("Yard")
    mat.use_nodes = True
    tree = mat.node_tree
    color = tree.nodes.new("ShaderNodeRGB")
    tree.links.new(color.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
    objects = [make_object(name, mat) for name in GROUPS]
    bake(bpy.context.scene, objects, mat, out, "Herbalist_States",
         layout=lambda objs, dst: reserve(objs, dst, original), seed=seed)
    check_uv(out, objects)
    lines[4] = "meshes:4"
    lines.pop()
    for ob in objects:
        lines.extend(export(ob))
    (out / source.name).write_text("\n".join(lines + ["end", ""]))


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background Blender")
    main(*(Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:]))
