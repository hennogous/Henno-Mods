"""Append state-specific building materials to the shop and distillery CN6.

Run in background Blender after exporting the base shells. Never modify Worked
or existing painted UVs. Rebuild only the spare AO islands on each platform.
"""
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector, Matrix

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.herbalist_yard import reserve, export
from csc_model.occlusion import bake
from csc_model.validate import check_uv


def pieces(name):
    """Endpoints along the plank, then width, thickness and bottom elevation.

    Coordinates use each source's local model frame. The shop landing is at
    9.75. The distillery has two levels at 25 and 37, and the scaffold occupies
    the upper one during construction. Keep the centres of both walks clear.
    """
    if name == "TerraceStock":
        # Cut rafters run along the parapet. Blue slates wait beside the post.
        yield "oak", (-68, -36), (-68, -7), 4.8, 4.6, 9.75
        yield "oak", (-62.6, -36), (-62.6, -7), 4.8, 4.6, 9.75
        yield "oak", (-66, -34), (-64.6, -6), 5, 3.4, 14.35
        yield "slate", (-60, 2), (-49, 2), 10, 5, 9.75
        yield "slate", (-60, 2.7), (-49.7, 1.6), 9, 2, 14.75
    elif name == "HearthStock":
        # Firebrick courses with two pale coping stones. Along the step,
        # stack short planks for working on the rim of the still.
        yield "brick", (-33, -72), (-17, -72), 10, 9, 25
        yield "stone", (-32, -74.8), (-18, -74.8), 4.5, 3, 34
        yield "stone", (-33, -69.3), (-19, -69.3), 4.5, 3, 34
        yield "oak", (-34, -60), (-10, -60), 7, 5, 25
        yield "oak", (-34, -51.5), (-9, -51.5), 7, 5, 25
        yield "oak", (-32, -56.6), (-9, -55.6), 7, 4, 30
    elif name == "StillBreakage":
        # Fallen joists and slipped slates above, broken condenser below.
        yield "oak", (-62, -49), (-42, -70), 4.8, 4, 37
        yield "oak", (-61, -70), (-48, -50), 4.5, 3.4, 41
        yield "slate", (-55, -76), (-47, -75), 6, 2.2, 37
        yield "slate", (-49, -48), (-43, -52), 7, 2, 37
        yield "brick", (-14, -48), (-8, -53), 5, 4, 25
        yield "brick", (-32, -71), (-23, -75), 5, 4.2, 25
        yield "slate", (-12, -62), (-6, -64), 5, 2.6, 25


def panels(name):
    shop = name == "TerraceStock"
    # Pixel crops of the approved painted sheets. Length follows the grain.
    crops = ({"oak": (521, 474, 79, 35), "slate": (814, 264, 31, 16)}
             if shop else {"oak": (7, 652, 113, 101), "brick": (270, 654, 60, 39),
                           "stone": (407, 536, 44, 18), "slate": (42, 549, 22, 10)})
    for j, (key, a, b, width, thickness, z) in enumerate(pieces(name)):
        along = Vector((*b, 0)) - Vector((*a, 0))
        side = Vector((-along.y, along.x, 0)).normalized() * width
        up = Vector((0, 0, thickness))
        start = Vector((*a, z)) - side / 2
        pts = [start + x*along + y*side + k*up
               for k in range(2) for y in range(2) for x in range(2)]
        faces = [(4, 5, 7, 6), (0, 1, 5, 4), (3, 2, 6, 7),
                 (2, 0, 4, 6), (1, 3, 7, 5)]
        if z > (9.75 if shop else 37 if key == "oak" else 25):
            faces.append((2, 3, 1, 0))
        for i, face in enumerate(faces):
            quad = [pts[k] for k in face]
            u, v, w, h = crops[key]
            if key == "oak":
                w = min(w, (quad[1]-quad[0]).length*2)
                v += (j*7+i*5) % (20 if shop else 80)
                h = 10
            if key == "slate" and i:
                h = 4
            yield quad, [(u, v+h), (u+w, v+h), (u+w, v), (u, v)]

    if name == "StillBreakage":
        # A kinked length of the lost copper line. Dark plugs read as hollow ends.
        centres = [(-30, -48), (-23, -63), (-7, -77)]
        rings = []
        for (x, y), angle in zip(centres, (25, 38, 49), strict=True):
            side = Vector((math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0))
            rings.append([Vector((x, y, 28.031+3.5*math.sin(i*math.pi/3))) +
                          side * (4*math.cos(i*math.pi/3)) for i in range(6)])
        for a, b in zip(rings, rings[1:]):
            for i in range(6):
                j = (i+1) % 6
                v = 786 + i*14
                yield [a[i], a[j], b[j], b[i]], [(290,v),(358,v),(358,v+14),(290,v+14)]
        for ring in [rings[0][::-1], rings[-1]]:
            for indices in [(0,1,2,3), (0,3,4,5)]:
                yield [ring[i] for i in indices], [(146,852),(171,852),(171,870),(146,870)]


def object_for(name, mat, origin, rotation):
    points, uv = [], []
    for quad, coords in panels(name):
        points.extend(origin + rotation @ p for p in quad)
        uv.extend((u/1024, 1-v/1024) for u, v in coords)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [list(range(i, i+4)) for i in range(0, len(points), 4)])
    mesh.update()
    layer = mesh.uv_layers.new(name="UV1")
    for item, pair in zip(layer.data, uv, strict=True):
        item.uv = pair
    mesh.materials.append(mat)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def scaffold(lines):
    """Weld only seams in unused UV2/3. Pillage_Construction_01 has no AO or E."""
    split = lines.index("triangles")
    remap, lookup, verts = [], {}, []
    for row in lines[4:split]:
        fields = row.split()
        key = tuple(fields[:14] + fields[18:])
        if key not in lookup:
            lookup[key] = len(verts)
            verts.append(row)
        remap.append(lookup[key])
    result = lines[:4] + verts + ["triangles"]
    for row in lines[split+1:]:
        a, b, c, mat = map(int, row.split())
        result.append(f"{remap[a]} {remap[b]} {remap[c]} {mat}")
    return result


def build(root, dest, n):
    shop = n == "Apothecary"
    cell = (1, 0) if shop else (0, 1)
    origin = Vector((-148.93011, -18.28431, 0) if shop else (147.84410269, 82.14285969, 0))
    rot = Matrix.Rotation(math.radians(36 if shop else -29), 3, "Z") * (1 if shop else .70)
    hero = "CSC_APOTHECARIES_" + n
    names = ["TerraceStock"] if shop else ["HearthStock", "StillBreakage"]
    src = root / n / "_FINAL/CN6" / (hero + "_CON+PIL.cn6")
    out = dest / n
    out.mkdir(exist_ok=True, parents=True)
    lines = src.read_text().splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith("mesh:")] + [lines.index("end")]
    data = lines[:4] + ["meshes:4"]
    grid = np.zeros((1024, 1024), np.uint8)
    # Both appearances, their independent props and the two shells share AO2.
    # Protect every existing island in Blender's bottom-up UV frame.
    def protect(group):
        split = group.index("triangles")
        uv = np.array([s.split()[14:16] for s in group[4:split]], float)*2048 - np.array(cell)*1024
        if uv.min() < 0 or uv.max() > 1024:
            raise ValueError(f"Unexpected AO allocation in {group[0]}")
        uv[:, 1] = 1024 - uv[:, 1]
        for row in group[split+1:]:
            tri = uv[list(map(int, row.split()[:3]))]
            x, y = np.floor(tri.min(0)).astype(int)
            u, v = np.ceil(tri.max(0)).astype(int)
            grid[max(0,y-5):v+5, max(0,x-5):u+5] = 1

    for suffix in ("", "_Bench", "_Surgeon" if shop else "_Pharmacologist"):
        other = (src.parent / (hero + suffix + ".cn6")).read_text().splitlines()
        offsets = [i for i, line in enumerate(other) if line.startswith("mesh:")] + [other.index("end")]
        for i, j in zip(offsets, offsets[1:]):
            protect(other[i:j])
    for start, end in zip(starts, starts[1:]):
        group = lines[start:end]
        key = group[0].split('"')[1]
        if key in names:
            continue
        if key == "Scaffolding":
            data.extend(scaffold(group))
            continue
        if key not in (hero + "_Shell", "TerraceBreakage"):
            raise ValueError(f"Unexpected shell group {key}")
        data.extend(group)
        protect(group)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new("Stock")
    mat.use_nodes = True
    tree = mat.node_tree
    color = tree.nodes.new("ShaderNodeRGB")
    tree.links.new(color.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
    objects = [object_for(name, mat, origin, rot) for name in names]
    bake(bpy.context.scene, objects, mat, out, n, white_gutters=True,
         layout=lambda objs, dst: reserve(objs, dst, dict(rects=[], pad=5), occupied=grid))
    check_uv(out, objects)
    for ob in objects:
        data.extend(export(ob, material=hero + "_Paint" if shop else "Surface", cell=cell))
    assert sum(line.startswith("mesh:") for line in data) == 4
    (out / src.name).write_text("\n".join(data + ["end", ""]))


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background Blender")
    root, dest = [Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:]]
    if dest.is_relative_to(root) or dest.is_relative_to(Path(__file__).resolve().parents[4]):
        raise ValueError("Use a scratch output directory outside the project and masters")
    for n in ("Apothecary", "Alchemist"):
        build(root, dest, n)
