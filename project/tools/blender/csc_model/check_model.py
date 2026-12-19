"""Blender-only tests. No source blends or texture files are needed."""

import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.architecture import Part, octagon, tier
from csc_model.atlas import Tile
from csc_model.ground import Patch
from csc_model.occlusion import unwrap
from csc_model.pottery import lid, turn
from csc_model.recipes import herbalist, stonecutter
from csc_model.validate import check_uv
from scene_export.decode_blend import mesh_signature


def reject(f, kind=ValueError):
    try:
        f()
    except kind:
        return
    raise AssertionError("Invalid input accepted")


def panel_check(tmp):
    p = Part()
    reject(lambda: p.beam((0, 0, 0), (0, 1, 0), 2, 3, Tile.OAK))
    reject(lambda: octagon(0, 0, 5, 4, 4, 0))
    reject(lambda: p.post(0, 0, 0, 2, 2, -1, 0))
    tier(
        p,
        [octagon(0, 0, 12, 10, 3, 0), octagon(0, 0, 8, 7, 2, 6)],
        Tile.ROOF,
        courses=[(1, 0), (0.7, 1)],
    )
    m = p.mesh("Octagonal roof")
    assert len(m.vertices) == 32 and all(f.normal.z > 0 for f in m.polygons)
    wall = Part()
    tier(wall, [octagon(0, 0, 33, 30, 8, 48), octagon(0, 0, 30, 27, 7, 76)], Tile.LOFT, planar=True)
    for i in range(0, 32, 8):
        x = [v[0 if i in (0, 16) else 1] for v in wall.vertices[i : i + 4]]
        u = [v[0] for v in wall.uvs[i : i + 4]]
        # A constant U must cross both triangles at the same wall coordinate.
        assert np.allclose(np.polyval(np.polyfit(x, u, 1), x), u)
    p = Part()
    turn(p, 0, 0, [(5, 0), (6, 2)], Tile.COURSES)
    lid(p, 0, 0, 2, 6, Tile.COURSES)
    m = p.mesh("Vessel")
    assert all(f.normal.z > 0.999 for f in m.polygons[8:])
    assert all(f.normal.dot(Vector((f.center.x, f.center.y, 0))) > 0 for f in m.polygons[:8])
    # Two identical panels must share colour, never occlusion.
    p = Part()
    for z in [0, 1]:
        p.quad((0, 0, z), (1, 0, z), (1, 1, z), (0, 1, z), Tile.OAK)
    o = bpy.data.objects.new("AO test", p.mesh("AO test"))
    unwrap([o], tmp)
    check_uv(tmp, [o])
    uv = o.data.uv_layers["UV2"]
    for i in range(4):
        uv.data[i + 4].uv = uv.data[i].uv
    reject(lambda: check_uv(tmp, [o]), AssertionError)


def ground_check():
    p = Patch("Door", "CSC_ALL_Curved_Path", "Join road", (17, -200), 90, 0.75)
    tr = p.placement()["identity_root"]
    assert np.allclose(tr["position"], (1.7, -20, 0))
    assert np.allclose(tr["rotation"], (0, 0, -np.pi / 2)) and tr["scale"] == 0.75
    reject(lambda: Patch("No reason", p.asset, " ").placement())
    reject(lambda: Patch("Bad scale", p.asset, "Connect", scale=0).placement())
    reject(lambda: Patch("Moved", "CSC_Level_1_Decals", "Yard", (1, 0)).placement())
    for recipe in (stonecutter, herbalist):
        plan = [patch.placement() for patch in recipe.GROUND]
        assert plan and len({row["instance"] for row in plan}) == len(plan)


class Capture:
    def __init__(self):
        self.parts = []

    def place(self, p, name, xy, angle=0, expanded=False):
        o = bpy.data.objects.new(name, p.mesh(name))
        o.location = (*xy, 0)
        o.rotation_euler.z = np.radians(angle)
        self.parts.append((o, expanded))
        return o


def capture(recipe, tmp):
    c = Capture()
    recipe.build(c)
    obs = [o for o, _ in c.parts]
    unwrap(obs, tmp)
    check_uv(tmp, obs)
    assert abs(max(v.co.z for v in obs[0].data.vertices) - 110) < 0.01
    return [
        (
            mesh_signature(o.data),
            list(o.location),
            list(o.rotation_euler),
            extra,
            len(o.data.vertices),
        )
        for o, extra in c.parts
    ]


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run tests in background Blender")
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        panel_check(out)
        ground_check()
        for recipe in [stonecutter, herbalist]:
            a = capture(recipe, out)
            assert capture(recipe, out) == a, recipe.__name__
            counts = (sum(n for *_, extra, n in a if not extra), sum(n for *_, n in a))
            if recipe == stonecutter:
                assert counts == (1802, 2042)
            print(recipe.__name__, counts)
    print("CSC recipe tests passed")
