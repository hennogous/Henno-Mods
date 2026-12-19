"""Low-poly Blender surfaces with repeatable atlas patches.

Each patch is a separate grid. Shared positions inside it keep matching UVs and
continuous shading. Boundaries stay independent so a roof edge can be hard and
a wall can reuse a different trim. The caller owns scene placement and materials.
"""
from math import cos, sin, pi, isfinite
import bpy


def arch_path(radius, spring, segments=9):
    """Points along a round arch from left spring to right in local X/Z."""
    if not isinstance(segments, int) or segments < 3 or radius <= 0 or not all(map(isfinite, (radius, spring))):
        raise ValueError("Invalid arch")
    return [(-radius*cos(pi*i/segments), spring + radius*sin(pi*i/segments))
            for i in range(segments+1)]


def roof_courses(span, run, eave, rise, *, kick=0, sag=0, inset=0):
    """Half a roof from the gutter at -Y to the ridge at zero.

    Kick lifts the eave relative to the main pitch. Sag lowers the middle
    of the run along X. Inset shortens the ridge for hipped ends.
    """
    if not all(map(isfinite, (span, run, eave, rise, kick, sag, inset))):
        raise ValueError("Non-finite roof dimensions")
    if min(span, run, rise) <= 0 or not 0 <= inset < span/2 or not 0 <= kick < .38*rise:
        raise ValueError("Invalid roof dimensions")
    rows = []
    for t in ((0, .38, 1) if kick else (0, 1)):
        z = eave + rise*t + kick*max(0, 1-t/.38)
        half = span/2 - inset*t
        rows.append([(u*half, run*(t-1), z - sag*(1-u*u))
                     for u in ((-1, 0, 1) if sag else (-1, 1))])
    return rows


class Panels:
    """Make only the visible surfaces, with one UV1 island per patch."""

    def __init__(self, columns=1, rows=1, gutter=0):
        if not all(isinstance(n, int) and n > 0 for n in (columns, rows)) or not 0 <= gutter < .5:
            raise ValueError("Invalid atlas layout")
        self.columns, self.rows, self.gutter = columns, rows, gutter
        self.vertices, self.faces, self.uvs = [], [], []

    def patch(self, rows, tile, *, rect=(0, 0, 1, 1), flip=False):
        """Rows run bottom to top. Points run left to right as seen from outside.

        Tiles are numbered in reading order. Rect is local (u0,v0,u1,v1),
        with V increasing upwards. Flip reverses winding and keeps UVs attached.
        """
        if not isinstance(tile, int) or not 0 <= tile < self.columns*self.rows:
            raise ValueError("Missing tile")
        if len(rows) < 2 or len(rows[0]) < 2 or any(len(r) != len(rows[0]) for r in rows):
            raise ValueError("Expected rectangular patch")
        if not all(0 <= t <= 1 for t in rect):
            raise ValueError("UV outside tile")
        u0, v0, u1, v1 = rect
        if u0 == u1 or v0 == v1:
            raise ValueError("Empty UV region")
        if any(len(p) != 3 or not all(map(isfinite, p)) for row in rows for p in row):
            raise ValueError("Invalid patch coordinate")
        width = len(rows[0])
        base = len(self.vertices)
        g = self.gutter
        for j, row in enumerate(rows):
            for i, p in enumerate(row):
                self.vertices.append(tuple(p))
                u = u0+(u1-u0)*i/(width-1)
                v = v0+(v1-v0)*j/(len(rows)-1)
                self.uvs.append(((tile % self.columns + g + (1-2*g)*u)/self.columns,
                                 (self.rows-1-tile//self.columns + g + (1-2*g)*v)/self.rows))
                if i and j:
                    n = base + j*width + i
                    face = (n-width-1, n-width, n, n-1)
                    self.faces.append(face[::-1] if flip else face)

    def mesh(self, name):
        if not self.faces:
            raise ValueError("Empty surface")
        m = bpy.data.meshes.new(name)
        m.from_pydata(self.vertices, [], self.faces)
        m.update()
        if m.validate() or any(p.area < 1e-7 for p in m.polygons):
            bpy.data.meshes.remove(m)
            raise ValueError("Invalid faces in " + name)
        layer = m.uv_layers.new(name="UV1")
        for l in m.loops:
            layer.data[l.index].uv = self.uvs[l.vertex_index]
        return m
