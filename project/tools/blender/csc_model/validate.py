"""Reopen review files and check geometry, budget, UVs and placement without exporting."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from csc_model.atlas import NAMES
from csc_model.stage import append_neighbours
from scene_export.decode_blend import decode_mesh, mesh_signature


def road_check(s, objs):
    # Test projected triangle interiors and edges at <= one unit spacing.
    def verts(o):
        return np.asarray([o.matrix_world @ v.co for v in o.data.vertices])

    pts = []
    ids = []
    for ob in objs:
        m = ob.data
        co = verts(ob)
        m.calc_loop_triangles()
        for tri in m.loop_triangles:
            p, q, r = co[list(tri.vertices), :2]
            n = max(
                1,
                int(
                    np.ceil(
                        max(np.linalg.norm(p - q), np.linalg.norm(q - r), np.linalg.norm(p - r))
                    )
                ),
            )
            i, j = np.triu_indices(n + 1)
            w = p + (q - p) * ((j - i) / n)[:, None] + (r - p) * (i / n)[:, None]
            pts.append(w)
            ids.extend([ob.name] * len(w))
    pts = np.vstack(pts)
    alphas = np.zeros(len(pts))
    maps = {}
    for ob in s.objects:
        if ob.type != "MESH" or not ob.name.startswith("CSC_Road"):
            continue
        co = verts(ob)
        low = co.min(axis=0)[:2]
        high = co.max(axis=0)[:2]
        inside = np.flatnonzero(((pts >= low) & (pts <= high)).all(axis=1))
        if not len(inside):
            continue
        im = next(n.image for n in ob.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        if im.name not in maps:
            w, h = im.size
            buf = np.empty(w * h * 4, dtype=np.float32)
            im.pixels.foreach_get(buf)
            maps[im.name] = buf.reshape(h, w, 4)[:, :, 3].copy()
        tex = maps[im.name]
        h, w = tex.shape
        ob.data.calc_loop_triangles()
        for t in ob.data.loop_triangles:
            p, q, r = co[list(t.vertices), :2]
            mat = np.column_stack([q - p, r - p])
            if abs(np.linalg.det(mat)) < 1e-8:
                continue
            uv = (pts[inside] - p) @ np.linalg.inv(mat).T
            good = (uv.min(axis=1) >= 0) & (uv.sum(axis=1) <= 1)
            pic = np.array([ob.data.uv_layers.active.data[i].uv for i in t.loops])
            u, v = (pic[0] + uv[good] @ (pic[1:] - pic[0])).T
            hit = inside[good]
            sample = tex[(v * h).astype(int) % h, (u * w).astype(int) % w]
            alphas[hit] = np.maximum(alphas[hit], sample)
    if not maps:
        raise ValueError("This review needs the Classical 02 road decals")
    return {key: float(alphas[np.array(ids) == key].max()) for key in set(ids)}


def check_uv(D, objs):
    layouts = json.loads((D / "islands.json").read_text())
    size = layouts["dimension"]
    margin = layouts["pad"]
    canvas = np.zeros((size, size), dtype=int)
    for idx, (x, y, w, h) in enumerate(layouts["rects"], 1):
        field = canvas[y - margin : y + h + margin, x - margin : x + w + margin]
        assert field.shape == (h + margin * 2, w + margin * 2) and not field.any()
        field[:] = idx
    occupied = set()
    for o in objs:
        m = o.data
        m.calc_loop_triangles()
        assert [layer.name for layer in m.uv_layers] == ["UV1", "UV2", "UV3"]
        # A patch is one connected panel grid. Fail even if a duplicate island
        # lands inside a different valid box or only clips the padding.
        parent = list(range(len(m.vertices)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for e in m.edges:
            a, b = e.vertices
            parent[root(a)] = root(b)
        owners = {}
        for uv in m.uv_layers:
            for t in m.loop_triangles:
                points = np.array([uv.data[k].uv for k in t.loops])
                assert (points >= 0).all() and (points <= 1).all(), (o.name, uv.name)
                a, b, c = points
                assert abs(np.linalg.det([a - b, a - c])) > 1e-14
                if uv.name != "UV2":
                    continue
                xx, yy = (points * size).astype(int).T
                box = int(canvas[yy[0], xx[0]])
                assert box > 0 and (canvas[yy, xx] == box).all()
                x, y, w, h = layouts["rects"][box - 1]
                assert (points * size >= [x, y]).all() and (points * size <= [x + w, y + h]).all()
                component = root(t.vertices[0])
                if component not in owners:
                    assert box not in occupied, "UV2 island already assigned"
                    owners[component] = box
                    occupied.add(box)
                assert owners[component] == box
    assert len(occupied) == len(layouts["rects"])
    print("UV triangles and", len(layouts["rects"]), "padded boxes OK")


def surfaces(o):
    return BVHTree.FromPolygons(
        [o.matrix_world @ v.co for v in o.data.vertices],
        [tuple(p.vertices) for p in o.data.polygons],
    )


def load(path, expanded):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    extra = next(c for c in sc.collection.children if c.name.startswith("20 "))
    assert extra.hide_viewport == extra.hide_render == (not expanded)
    extra.hide_viewport = extra.hide_render = False
    bpy.context.view_layer.update()
    assert not any(
        im.users and im.source == "FILE" and not im.packed_file for im in bpy.data.images
    )
    parts = [o for o in sc.objects if o.type == "MESH" and o.get("purpose")]
    assert parts and len(extra.objects) > 0
    signatures = {
        o.name: dict(
            mesh=mesh_signature(o.data),
            transform=[list(r) for r in o.matrix_world],
            addition=o.name in extra.objects,
        )
        for o in parts
    }
    return sc, parts, signatures


def check_herbalist_storeys(mesh):
    """Measure the actual sill perimeter and wall head, excluding the loading bay."""
    heights = np.array([v.co.z for v in mesh.vertices])
    # Identify both eight-sided rings independently of the pitched roof.
    from csc_model.herbalist_site import SCALE
    from csc_model.architecture import octagon
    xyz = np.array([v.co[:] for v in mesh.vertices])
    bands = []
    for w, d, cut, z in [(33, 30, 8, 48), (30, 27, 7, 76)]:
        ring = np.array(octagon(0, 0, w, d, cut, z))*SCALE
        indices = np.linalg.norm(xyz[None,:,:]-ring[:,None,:],axis=2).argmin(axis=1)
        assert np.allclose(xyz[indices], ring, atol=.01), "Missing storey ring"
        bands.append(heights[indices].mean())
    assert 35 <= bands[0] <= 39 and 20 <= bands[1]-bands[0] <= 30, bands


def verify(D, recipe, neighbours, reference):
    name = NAMES[recipe]
    _, _, other = load(D / (name + "-Expanded.blend"), True)
    baseline = load(Path(reference) / (name + ".blend"), False)[2] if reference != "-" else None
    sc, objs, sig = load(D / (name + ".blend"), False)
    assert sig == other, "Expanded geometry must match the shared scene"
    if baseline is not None:
        assert baseline == sig, "Reference mesh, UV, placement or state mismatch"
    check_uv(D, objs)
    results = {}
    for o in objs:
        rec = decode_mesh(o, o.matrix_world, require_weights=False)
        results[o.name] = dict(
            vertices=len(rec["vertices"]),
            triangles=len(rec["triangles"]),
            top=max((o.matrix_world @ v.co).z for v in o.data.vertices),
        )
    hall = next(o for o in objs if o.name.startswith("01"))
    if recipe == "stonecutter":
        # Vertical sections at the upper timber band. Measure intersections with panel rows.
        for side in [-1, 1]:
            for x in [-40.95, -2, 36.95]:
                hit = []
                src = Vector((x, 1 + side * 19.98, 130)) * 0.91
                for _ in range(10):
                    v, n, i, t = hall.ray_cast(src, Vector((0, 0, -1)))
                    if not v:
                        break
                    hit.append(round(n.z / 0.91, 3))
                    src = n - Vector((0, 0, 0.001))
                print("SECTION", side, x, hit)
                assert len(hit) >= 3 and abs(hit[1] - (110 / 0.91 - 1.9 - 26 + 4.1)) < 0.01
        assert abs(results[hall.name]["top"] - 110) < 0.01
    if recipe == "herbalist":
        check_herbalist_storeys(hall.data)
    roads = road_check(sc, objs)
    deliveries = [o.name for o in objs if o.get("road_delivery")]
    assert all(sig[key]["addition"] for key in deliveries)
    # An outbound delivery should touch the road. Other work stays in the yard.
    road_warnings = [key for key, alpha in roads.items() if (alpha >= 0.5) != (key in deliveries)]
    near = append_neighbours(neighbours)
    bpy.context.view_layer.update()
    trees = {o: surfaces(o) for o in objs}
    hits = []
    for b in list(objs) + [o for o in near.all_objects if o.type == "MESH"]:
        tree = trees[b] if b in trees else surfaces(b)
        for a in objs:
            if a == b:
                break
            if trees[a].overlap(tree):
                hits.append((a.name, b.name))
    totals = {}
    for mode in ("standard", "expanded"):
        active = [
            rec for key, rec in results.items() if mode == "expanded" or not sig[key]["addition"]
        ]
        totals[mode] = {k: sum(r[k] for r in active) for k in ("vertices", "triangles")}
    report = dict(
        blender=bpy.app.version_string,
        recipe=recipe,
        parts=results,
        signature=sig,
        totals=totals,
        baseline_exact=baseline is not None,
        peak_road_alpha=roads,
        road_deliveries=deliveries,
        road_warnings=road_warnings,
        intersections=hits,
    )
    if (D / "ground.json").is_file():
        plan = json.loads((D / "ground.json").read_text())
        cards = [o for o in sc.objects if o.get("ground_instance")]
        assert {o["ground_instance"] for o in cards} == {p["instance"] for p in plan}
        for row in plan:
            subset = [o for o in cards if o["ground_instance"] == row["instance"]]
            assert sum(len(o.data.vertices) for o in subset) == row["vertices"]
            assert sum(len(o.data.polygons) for o in subset) == row["triangles"]
            for o in subset:
                assert o["ground_asset"] == row["asset"] and o.visible_get() and not o.hide_render
                assert np.allclose(o.location[:2], row["xy"]) and np.allclose(o.scale, row["scale"])
                assert np.isclose(o.rotation_euler.z, np.radians(row["angle"]))
        report["shared_ground"] = {
            k: sum(row[k] for row in plan) for k in ("vertices", "triangles")
        }
    (D / "validation.json").write_text(json.dumps(report, indent=2))
    print(totals, roads, hits, flush=True)
    if totals["expanded"]["vertices"] > 2200:
        print("Warning: over the advisory CSC vertex range")
    if hits or road_warnings:
        print("Review placement before acceptance")


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Use background Blender")
    out, recipe, near, ref = sys.argv[sys.argv.index("--") + 1 :]
    verify(Path(out), recipe, Path(near), ref)
