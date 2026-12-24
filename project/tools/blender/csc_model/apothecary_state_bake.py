"""Rebake the Apothecary's intact and damaged states from the production CN6.

Run with background Blender. All Surface consumers share one AO2 quadrant.
Keep local prop pivots separate and bake only self-occlusion per mesh so
alternate and damaged geometry cannot shadow the standard state.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.occlusion import bake, pack_patches
from csc_model.validate import check_uv

HERO = "CSC_APOTHECARIES_Apothecary"


def charts(ob):
    """Reuse the painted panel seams. Each component needs its own AO rectangle."""
    mesh = ob.data
    groups = {}
    for face in mesh.polygons:
        vertices = set(face.vertices)
        for group in {id(groups[v]): groups[v] for v in vertices if v in groups}.values():
            vertices.update(group)
        for v in vertices:
            groups[v] = vertices
    loops = {}
    for loop in mesh.loops:
        key = min(groups[loop.vertex_index])
        loops.setdefault(key, []).append(loop.index)
    uv = mesh.uv_layers[0].data
    for indices in loops.values():
        coords = np.array([uv[i].uv for i in indices])
        ids = [mesh.loops[i].vertex_index for i in indices]
        if len(set(map(tuple, coords))) != len(set(ids)):
            # Broken timbers reuse one paint strip on opposite faces. Unroll
            # those faces on either side of the end grain for the AO bake.
            ids, order = np.unique(ids, return_inverse=True)
            if order.tolist() != [0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7, 4, 8, 9, 4, 9, 3]:
                raise ValueError(f"{ob.name} has an unfamiliar paint overlap")
            p = np.array([mesh.vertices[i].co for i in ids])
            if not np.allclose(p[[7, 0]], p[[8, 9]], atol=.0001):
                raise ValueError("Beam end is detached")
            length, cap = np.linalg.norm(p[[1, 8]] - p[0], axis=1)
            coords = np.array([[0, 0], [-length, 0], [-length, 1], [0, 1],
                               [cap, 1], [cap + length, 1], [cap + length, 0],
                               [cap, 0], [cap, 0], [0, 0]])[order]
        points = (coords - coords.min(0)) / np.ptp(coords, axis=0)
        xyz = np.array([mesh.vertices[mesh.loops[i].vertex_index].co for i in indices])
        tri = points.reshape(-1, 3, 2)
        edges = tri[:, 1:] - tri[:, :1]
        areas = np.linalg.det(edges) / 2
        if not (np.all(areas > 0) or np.all(areas < 0)):
            raise ValueError(f"{ob.name} needs a new seam at loop {indices[0]}")
        pos = xyz.reshape(-1, 3, 3)
        basis = np.linalg.solve(edges, pos[:, 1:] - pos[:, :1])
        width, height = np.average(np.linalg.norm(basis, axis=2), axis=0, weights=abs(areas))
        # Reserve at least half a pixel per triangle after the 2x reduction.
        # Only the small tapered panels need the extra space.
        minimum = int(np.ceil(np.sqrt(2.05 / min(abs(areas)))))
        if width < height:
            points = np.column_stack((points[:, 1], 1 - points[:, 0]))
            width, height = height, width
        yield (width, height, ob, indices, points, minimum)


def layout(objects, out):
    panels = [panel for ob in objects for panel in charts(ob)]
    pack_patches(panels, objects, out)
    centers = set()
    for ob in objects:
        # A beam can double back inside its own padded box. Check the actual
        # samples, including those on attachments excluded from the shell audit.
        layer = ob.data.uv_layers["UV2"]
        triangles = np.array([item.uv for item in layer.data]).reshape(-1, 3, 2) * 512
        area = abs(np.linalg.det(triangles[:, 1:] - triangles[:, :1])) / 2
        keys = set(map(tuple, triangles.mean(1).round(3)))
        if area.min() < .5 or len(keys) != len(area) or keys.intersection(centers):
            raise ValueError(f"{ob.name} has undersized or repeated AO samples")
        centers.update(keys)


def build(lines, material):
    for index, name in enumerate(lines):
        if not name.startswith('mesh:"') or name == 'mesh:"Scaffolding"':
            continue
        first = lines.index("vertices", index) + 1
        end = lines.index("triangles", first)
        stop = next(i for i in range(end + 1, len(lines)) if lines[i].startswith(("mesh:", "end")))
        vertices = np.array([s.split() for s in lines[first:end]], dtype=float)
        faces = [list(map(int, s.split()[:3])) for s in lines[end + 1:stop]]
        mesh = bpy.data.meshes.new(name[6:-1])
        mesh.from_pydata(vertices[:, :3].tolist(), [], faces)
        mesh.update()
        uv = mesh.uv_layers.new(name="UV1")
        for loop in mesh.loops:
            u, v = vertices[loop.vertex_index, 12:14]
            uv.data[loop.index].uv = (u, 1 - v)
        mesh.materials.append(material)
        ob = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        yield ob, first


def main(source, out):
    if out.is_relative_to(source) or out.is_relative_to(Path(__file__).resolve().parents[4]):
        raise ValueError("Use a separate scratch directory")
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material = bpy.data.materials.new("Local AO")
    material.use_nodes = True
    tree = material.node_tree
    color = tree.nodes.new("ShaderNodeRGB")
    tree.links.new(color.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
    objects, files = [], {}
    for suffix in ("", "_CON+PIL", "_Bench", "_Surgeon"):
        file = source / (HERO + suffix + ".cn6")
        lines = file.read_text().splitlines()
        meshes = list(build(lines, material))
        files[file.name] = (lines, meshes)
        for ob, _ in meshes:
            ob.location.x = len(objects) * 500
            objects.append(ob)
    bpy.context.view_layer.update()
    bake(bpy.context.scene, objects, material, out, "Apothecary_States",
         white_gutters=True, layout=layout)
    check_uv(out, objects)
    for name, (lines, meshes) in files.items():
        for ob, first in meshes:
            mapped = {}
            for loop in ob.data.loops:
                u, v = ob.data.uv_layers["UV2"].data[loop.index].uv
                pair = ((1 + u) / 2, (1 - v) / 2)
                if mapped.setdefault(loop.vertex_index, pair) != pair:
                    raise ValueError("UV2 needs an additional seam")
            if len(mapped) != len(ob.data.vertices):
                raise ValueError("Unused vertex")
            for idx, pair in mapped.items():
                fields = lines[first + idx].split()
                fields[14:16] = [f"{value:.9f}" for value in pair]
                lines[first + idx] = " ".join(fields)
        (out / name).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background Blender")
    main(*(Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:]))
