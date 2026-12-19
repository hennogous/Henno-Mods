"""Blender mesh construction in CSC authoring units. No scene or export side effects.

Sections run counterclockwise when viewed from the positive end of a path.
The longitudinal UV coordinate follows path distance rather than section index.
Keep local coordinates and pivots independent from the review scene.
"""
from math import cos, sin, tau, isfinite
from mathutils import Vector
import bpy


def rectangle(width, depth, cut=0):
    """Return a rectangular or corner-clipped section centered on its path."""
    x, y = width / 2, depth / 2
    if not all(map(isfinite, (x, y, cut))) or not 0 <= cut < min(x, y):
        raise ValueError("Invalid cross section")
    if not cut:
        return [(-x, -y), (x, -y), (x, y), (-x, y)]
    return [(-x + cut, -y), (x - cut, -y), (x, -y + cut), (x, y - cut),
            (x - cut, y), (-x + cut, y), (-x, y - cut), (-x, -y + cut)]


def circle(radius, sides=8):
    if not isfinite(radius) or radius <= 0 or not isinstance(sides, int) or sides < 3:
        raise ValueError("Invalid circular section")
    return [(radius * cos(tau * i / sides), radius * sin(tau * i / sides))
            for i in range(sides)]


def _point(coords):
    point = Vector(coords)
    if len(point) != 3 or not all(map(isfinite, point)):
        raise ValueError("Expected finite 3D coordinates")
    return point


def _distances(points):
    distances = [0.]
    for p, q in zip(points, points[1:]):
        step = (q - p).length
        if not isfinite(step) or step < 1e-6:
            raise ValueError("Coincident or invalid stations")
        distances.append(distances[-1] + step)
    return [s / distances[-1] for s in distances]


def loft(name, rings, caps=True):
    """Connect equal-size section loops. Return a mesh ready for the caller to link.

    UV1 is local to the part. Atlas placement and final AO are separate operations.
    """
    rings = [[_point(p) for p in ring] for ring in rings]
    if len(rings) < 2:
        raise ValueError("Two or more sections required")
    n = len(rings[0])
    if n < 3 or any(len(ring) != n for ring in rings):
        raise ValueError("Incompatible section loops")
    centers = [sum(ring, Vector()) / n for ring in rings]
    along = _distances(centers)
    around = _distances(rings[0] + rings[0][:1])
    for ring in rings[1:]:
        _distances(ring + ring[:1])
    faces, uvs = [], []
    for j in range(len(rings) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
            u, v = along[j], along[j + 1]
            lo, hi = around[i], around[i + 1]
            uvs.extend([(u, lo), (u, hi), (v, hi), (v, lo)])
    if caps:
        for index, order in [(0, range(n - 1, -1, -1)), (len(rings)-1, range(n))]:
            ring = rings[index]
            axis = (ring[1] - ring[0]).normalized()
            # The first edge may lie on a subdivided, straight part of the cap.
            cross = sum(((a - ring[0]).cross(b - ring[0])
                         for a, b in zip(ring[1:], ring[2:])), Vector())
            if cross.length < 1e-7:
                raise ValueError("Degenerate end cap")
            second = cross.normalized().cross(axis)
            extent = max((v - centers[index]).length for v in ring)
            faces.append(tuple(index*n + i for i in order))
            for i in order:
                p = (ring[i] - centers[index]) / (extent * 2)
                uvs.append((.5 + p.dot(axis), .5 + p.dot(second)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([v for ring in rings for v in ring], [], faces)
    mesh.update()
    if mesh.validate() or any(face.area < 1e-7 for face in mesh.polygons):
        bpy.data.meshes.remove(mesh)
        raise ValueError(f"{name} contains invalid faces")
    uv = mesh.uv_layers.new(name="UV1")
    for loop, pair in zip(uv.data, uvs, strict=True):
        loop.uv = pair
    return mesh


def sweep(name, path, section, *, widths=None, axis=None):
    """Move a section along a polyline with minimal twist. Provide bend clearance."""
    path = [_point(p) for p in path]
    section = list(section)
    if len(path) < 2:
        raise ValueError("Missing sweep path")
    _distances(path)
    widths = list(widths) if widths is not None else [1.] * len(path)
    if len(widths) != len(path) or any(not isfinite(w) or w <= 0 for w in widths):
        raise ValueError("Each station needs a positive scale")
    directions = [(b-a).normalized() for a, b in zip(path, path[1:])]
    tangents = [directions[0]]
    for a, b in zip(directions, directions[1:]):
        if (a+b).length < 1e-5:
            raise ValueError("Reverse bend needs a return arc")
        tangents.append((a+b).normalized())
    tangents.append(directions[-1])
    prev = tangents[0]
    basis = _point(axis) if axis is not None else Vector((1, 0, 0) if abs(prev.x)<.95 else (0, 1, 0))
    u = basis - prev * basis.dot(prev)
    if u.length < 1e-6:
        raise ValueError("Section axis is parallel to path")
    u.normalize()
    rings = []
    for point, t, scale in zip(path, tangents, widths):
        u = prev.rotation_difference(t) @ u
        v = t.cross(u)
        rings.append([point + scale*(u*x + v*y) for x, y in section])
        prev = t
    return loft(name, rings)


def beam(name, start, end, width, depth, *, cut=0, taper=1., axis=None):
    return sweep(name, [start, end], rectangle(width, depth, cut),
                 widths=[1., taper], axis=axis)
