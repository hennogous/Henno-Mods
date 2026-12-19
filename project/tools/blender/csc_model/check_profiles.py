"""Run with background Blender, factory startup and --python-exit-code 1."""
from math import isclose, isfinite
from pathlib import Path
import sys
import bmesh
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import profiles as p
from panels import Panels, arch_path, roof_courses


def check_solid(mesh):
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert bm.calc_volume(signed=True) > 0
    finally:
        bm.free()
    uv = mesh.uv_layers["UV1"].data
    assert len(uv) == len(mesh.loops)
    assert all(isfinite(x) and 0 <= x <= 1 for loop in uv for x in loop.uv)


def rejects(build):
    before = len(bpy.data.meshes)
    try:
        build()
    except ValueError:
        assert len(bpy.data.meshes) == before
        return
    raise AssertionError("Invalid input accepted")


start, end = (0, 0, 0), (0, 0, 4)
rect = p.rectangle(2, 1)
beam = p.beam("Trestle", start, (2, 1, 10), 3, 4, cut=.2, taper=.7)
check_solid(beam)
assert len(beam.vertices) == 16

strap = p.sweep("Strap", [start, (0, 0, 1), end], iter(rect), axis=(1, 0, 0))
check_solid(strap)
for loop in strap.loops:
    expected = strap.vertices[loop.vertex_index].co.z / 4
    if expected == .25:
        assert isclose(strap.uv_layers.active.data[loop.index].uv.x, expected)
check_solid(p.sweep("Hemp", [start, end, (2, 0, 5), (4, 2, 4)], p.circle(.2, 7)))
cap = [(-1, -1), (0, -1), (1, -1), (1, 1), (-1, 1)]
block = p.loft("Coping", [[(x, y, z) for x, y in cap] for z in [0, 1]])
check_solid(block)
assert len({tuple(v.uv) for v in block.uv_layers.active.data[-5:]}) == 5
assert len(strap.polygons) == 10
open_mesh = p.loft("Sleeve", [[(x, y, z) for x, y in rect] for z in [0, 1]], caps=False)
assert len(open_mesh.polygons) == 4

rejects(lambda: p.sweep("Short", [start, (0, 0, 1e-8)], rect))
rejects(lambda: p.sweep("Reverse", [start, end, start], rect))
rejects(lambda: p.sweep("Axis", [start, end], rect, axis=end))
rejects(lambda: p.sweep("Scale", [start, end], rect, widths=[1, float("nan")]))
rejects(lambda: p.loft("Mismatch", [[start]*3, [end]*4]))
rejects(lambda: p.loft("Degenerate", [[start]*3, [end]*3]))
rejects(lambda: p.rectangle(4, 2, cut=1))
rejects(lambda: p.circle(float("inf")))
spring = arch_path(5, 6, 8)
assert spring[0] == (-5, 6) and isclose(spring[-1][1], 6)
assert isclose(spring[4][1], 11)
roof = roof_courses(100, 34, 45, 17, kick=2, sag=1.5, inset=5)
assert roof[0][1] == (0, -34, 45.5) and roof[-1][-1] == (45, 0, 62)
panels = Panels(4, 4, .04)
panels.patch(roof, 1)
panels.patch([[(x, -y, z) for x, y, z in row] for row in roof], 1, flip=True)
surface = panels.mesh("Roof")
assert len(surface.vertices) == 18 and len(surface.polygons) == 8
assert all(face.normal.z > 0 for face in surface.polygons)
assert all(.25 < uv.uv.x < .5 and .75 < uv.uv.y < 1 for uv in surface.uv_layers[0].data)
rejects(lambda: panels.patch(roof, 16))
rejects(lambda: panels.patch(roof, 0, rect=(0, 0, 0, 1)))
rejects(lambda: panels.patch(roof[:1], 0))
rejects(lambda: arch_path(5, 6, 1))
rejects(lambda: roof_courses(10, 4, 5, 3, inset=5))
print("CSC profile and panel checks passed")
