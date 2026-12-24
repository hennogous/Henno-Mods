"""Alchemist colour studies. Call build('hall'), build('court') or build('elbow') in Blender.

All measurements are in the original modelling frame. The parent applies the
Quarter conversion once, after architectural details and bevels are built.
"""

from math import cos, sin, tan, pi, radians

import bpy
import bmesh
from mathutils import Matrix, Vector

from ..architecture import Part, octagon
from ..panels import arch_path
from ..pottery import turn
from ..scene import group

COLLECTION = "01   ALCHEMIST   /   volume study"
DESIGNS = ("hall", "court", "elbow")
HALF = 48 * tan(pi / 8)  # translate each intact end by half a wall bay
COLOURS = {
    "sand": "c59866",
    "ivory": "ebd5a5",
    "lime": "ffecbc",
    "base": "ac825f",
    "wood": "80401f",
    "oak": "ad622f",
    "dark": "492726",
    "shadow": "241b21",
    "tile": "31548c",
    "edge": "6ec3e0",
    "deep": "183561",
    "hue": "274878",
    "light": "4575a8",
    "vent": "273442",
    "win": "23516a",
    "sky": "428093",
    "brick": "ab4e2c",
    "band": "cd7344",
    "terrace": "bfa47b",
    "amber": "d46818",
    "iris": "7639a2",
    "aqua": "209ba7",
    "mint": "8bded4",
    "solution": "156787",
    "leaf": "709042",
    "bronze": "b55424",
    "copper": "ed813c",
    "glint": "ffbb60",
    "brass": "e9ae42",
    "flag1": "b1997e",
    "flag2": "aa8d73",
    "flag3": "c3a584",
}
METALS = {
    "bronze": (0.36, 0.42),
    "copper": (0.28, 0.48),
    "glint": (0.32, 0.42),
    "brass": (0.38, 0.45),
}


def swatch(key):
    code = COLOURS[key]
    colour = tuple((int(code[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    mat.diffuse_color = colour
    inputs = mat.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = colour
    rough, metal = METALS.get(key, (0.78, 0))
    if key in ("amber", "iris", "aqua", "mint", "solution"):
        rough = 0.2
        inputs["Coat Weight"].default_value = 0.5
    inputs["Roughness"].default_value = rough
    inputs["Metallic"].default_value = metal
    return mat


def move(x, y, z=0):
    return Matrix.Translation((x, y, z))


def yaw(angle):
    return Matrix.Rotation(radians(angle), 4, "Z")


def sector(deg):
    return move(HALF if cos(radians(deg)) > 0 else -HALF, 0) @ yaw(deg)


class Study:
    """One editable solid per part. Flat swatches only, no production atlas."""

    def __init__(self):
        self.collection = group(COLLECTION)
        self.root = bpy.data.objects.new("Laboratory  |  move as a unit", None)
        self.collection.objects.link(self.root)
        self.root.location = (139, 80, 0)
        self.root.scale = (0.70,) * 3
        self.root.rotation_euler[2] = radians(-9)
        self.root.empty_display_size = 7
        self.frame = Matrix.Identity(4)
        self.materials = {}

    def add(self, name, part, colour, bevel=0):
        part.vertices = [self.frame @ Vector(p) for p in part.vertices]
        mesh = part.mesh(name)
        # Part keeps UV boundaries split. Weld positions before the study's
        # bevel modifier so each corner gets a single highlight.
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            if any(not e.is_manifold for e in bm.edges):
                raise ValueError(f"Open study solid {name}")
            bm.to_mesh(mesh)
        finally:
            bm.free()
        obj = bpy.data.objects.new(name, mesh)
        self.collection.objects.link(obj)
        obj.parent = self.root
        if colour not in self.materials:
            self.materials[colour] = swatch(colour)
        mesh.materials.append(self.materials[colour])
        if bevel:
            mod = obj.modifiers.new("Corner light", "BEVEL")
            mod.width = bevel
            mod.segments = 1
            mod.harden_normals = True
            mod.limit_method = "ANGLE"
            mod.angle_limit = 0.5
            obj.modifiers.new("Planes", "WEIGHTED_NORMAL")
        return obj

    def cap(self, name, part, sides, colour, bevel):
        # turn() and rings() repeat the seam vertex in each row.
        end = len(part.vertices) - sides - 1
        part.faces[:0] = [tuple(reversed(range(sides))), tuple(range(end, end + sides))]
        return self.add(name, part, colour, bevel)

    def rings(self, name, loops, colour, bevel=0):
        part = Part()
        part.patch([row + row[:1] for row in loops], 0)
        return self.cap(name, part, len(loops[0]), colour, bevel)

    def lathe(self, name, x, y, profile, colour, sides=12, bevel=0):
        part = Part()
        turn(part, x, y, [(r, z) for z, r in profile], 0, sides=sides)
        return self.cap(name, part, sides, colour, bevel)

    def box(self, name, x, y, z, w, d, h, colour, bevel=0.3):
        part = Part()
        part.post(0, 0, z, w, d, h, 0, bottom=True)
        # Apply the offset before conversion to Blender floats. Adding two
        # float vectors at the wall can move the thin door seams by one ULP.
        part.vertices = [(x + u, y + v, t) for u, v, t in part.vertices]
        return self.add(name, part, colour, bevel)

    def beam(self, name, a, b, depth, width, colour, bevel=0.3):
        part = Part()
        part.beam(a, b, depth, width, 0)
        return self.add(name, part, colour, bevel)

    def tube(self, name, path, radii, colour, sides=8):
        pts = [Vector(p) for p in path]
        loops = []
        for i, p in enumerate(pts):
            v = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized()
            u = v.cross(Vector((0, 1, 0))).normalized()
            t = v.cross(u).normalized()
            r = radii[i] if isinstance(radii, list) else radii
            angles = (j * 2 * pi / sides for j in range(sides))
            loops.append([p + (u * cos(a) + t * sin(a)) * r for a in angles])
        return self.rings(name, loops, colour)

    def arch(self, name, x, y, z, r, h, depth, colour):
        path = [(-r, z), (r, z)] + arch_path(r, z + h, segments=10)[::-1]
        return self.rings(
            name, [[(x + u, v, w) for u, w in path] for v in (y, y - depth)], colour, 0.32
        )

    def hall(self, name, profile, colour, bevel=0.35):
        loops = [octagon(0, 0, r + HALF, r, r * (1 - tan(pi / 8)), z) for z, r in profile]
        return self.rings(name, [row[3:] + row[:3] for row in loops], colour, bevel)


def flask(s, x, y, z, r, c):
    s.lathe(
        "Sample",
        x,
        y,
        [
            (z + r * h, r * w)
            for h, w in (
                (0, 0.58),
                (0.28, 0.92),
                (0.83, 1),
                (1.2, 0.88),
                (1.6, 0.41),
                (2.18, 0.34),
                (2.21, 0.48),
                (2.45, 0.48),
            )
        ],
        c,
        12,
        0.2,
    )
    s.lathe(
        "Glass lip",
        x,
        y,
        [(z + 2.18 * r, r * 0.5), (z + 2.38 * r, r * 0.5)],
        "mint" if c == "aqua" else "lime",
        12,
    )
    if c != "aqua":
        s.lathe("Stopper", x, y, [(z + 2.42 * r, r * 0.31), (z + 2.72 * r, r * 0.38)], "oak", 8)


def walls(s):
    s.hall("Footings", [(-3, 52), (3, 52), (6, 50)], "base")
    s.hall("Blockwork", [(5, 50), (15, 50)], "sand")
    s.hall("Sill", [(13, 51), (16, 51), (17, 49)], "lime")
    s.hall("High laboratory", [(15, 48), (61, 48)], "ivory")
    for i in range(8):
        # Same arched opening in each of the two new bays on both long walls.
        a = -45 + i * 45
        for side in (-1, 1) if i in (1, 5) else ((1,) if i in (2, 3, 4) else (-1,)):
            s.frame = move(side * HALF, 0, 0) @ yaw(a)
            door = i == 0
            z = 6 if door else 18
            h = 27 if door else 16
            if i != 7:
                s.arch("Dressed surround", 0, -48, z, 16, h, 2, "sand")
                s.arch("Arch", 0, -50, z, 14.4, h, 1.3, "lime")
                s.arch("Reveal", 0, -51.3, z, 12, h, 1, "dark")
            if door:
                s.arch("Door", 0, -52.3, z, 10, h, 1, "oak")
                for x in (-5, 0, 5):
                    s.box("Seam", x, -53.4, z, 0.6, 0.35, 27, "wood", 0)
                for t in (10, 26):
                    s.box("Strap", 0, -53.8, t, 20, 1, 1.6, "dark")
                for j in range(3):
                    s.box("Step", 0, -64 + 5 * j, j * 2, 35 - 2 * j, 6, 2.1, "terrace", 0.4)
                s.box("Lintel", 0, -53.6, 33, 22, 2, 2.7, "wood")
            elif i != 7:
                s.arch("Blue glass", 0, -52.25, z + 2, 10, h - 2, 0.5, "win")
                s.arch("Fanlight", 0, -52.8, z + h, 10, 0.2, 0.3, "sky")
                for x in [-4, 4]:
                    s.box("Mullion", x, -53, 19, 1.6, 1.8, 24, "oak")
                for t in (26, 34):
                    s.box("Rail", 0, -53, t, 22, 1.8, 1.6, "oak")
                s.box("Window ledge", 0, -51, 16, 30, 7, 3, "lime")
        s.frame = move(HALF if sin(radians(-22.5 + i * 45)) > 0 else -HALF, 0, 0) @ yaw(
            -22.5 + i * 45
        )
        s.box("Pier", 0, -51, 4, 6, 6, 55, "sand")
        s.box("Foot", 0, -51, 1, 9, 9, 10, "base")
        s.box("Capital", 0, -51, 51, 9, 9, 7, "lime")
    for side in [-1, 1]:
        s.frame = yaw(0)
        s.box("Centre pier", 0, side * 49, 4, 5, 6, 55, "sand")
        s.box("Centre foot", 0, side * 49, 1, 7, 9, 10, "base")
        s.box("Centre capital", 0, side * 49, 51, 7, 9, 7, "lime")
    s.frame = yaw(0)


def roof(s):
    s.hall("Entablature", [(55, 49), (58, 54), (61, 54)], "wood")
    s.hall("Bracketed eave", [(60, 54), (62, 60), (65, 60)], "deep")
    s.hall("Lip", [(64, 60.5), (66, 60.5)], "edge")
    profiles = [(65.8, 60), (70, 49), (78, 39), (89, 31), (99, 26)]
    for i, ((z, r), (Z, R1)) in enumerate(zip(profiles, profiles[1:])):
        s.hall("Faceted slate", [(z, r), (Z, R1)], ["light", "tile", "hue", "tile"][i], 0.18)
        s.hall("Course", [(z - 0.6, r + 0.25), (z + 0.5, r + 0.25)], "deep", 0.12)
    for i in range(8):
        s.frame = sector(i * 45 + 22.5)
        s.tube("Glazed hip", [(r / cos(pi / 8), 0, z + 0.55) for z, r in profiles], 2.15, "edge")
    s.frame = yaw(0)
    s.hall("Curb", [(97, 28), (100, 28)], "deep")
    s.hall("Roof vent", [(99, 23), (113, 23)], "vent")
    for i in range(8):
        s.frame = sector(i * 45 + 22.5)
        s.box("Vent post", 24, 0, 99, 3.8, 3.8, 15, "oak")
    s.frame = yaw(0)
    for side in [-1, 1]:
        s.box("Louvre upright", 0, side * 23, 99, 3.8, 3.8, 15, "oak")
    for z in [101, 105, 109]:
        s.hall("Louvre", [(z, 24), (z + 2, 22)], "bronze")
    s.hall("Bonnet", [(111, 25), (113, 30), (115, 30)], "edge")
    s.hall("Bonnet slate", [(115, 30), (119, 19), (128, 8)], "tile")
    for j in range(8):
        s.frame = sector(j * 45 + 22.5)
        s.tube("Bonnet rib", [(32.4, 0, 115), (20.55, 0, 119.4), (8.5, 0, 128.5)], 1.2, "light")
    s.frame = yaw(0)
    s.hall("Crown", [(128, 8), (131, 7)], "brass")
    s.lathe("Finial", 0, 0, [(131, 2), (135, 4), (139, 2), (142, 0.65)], "glint", 8)


def stack(s):
    # The flue bisects the west roof sector. Leave solid masonry in this bay.
    s.frame = move(-46 - HALF, 0, 0)
    s.box("Flue base", 0, 0, 0, 23, 26, 65, "brick", 1.2)
    s.box("Flue", 0, 0, 60, 17, 22, 42, "brick", 1)
    for z in [65, 90, 98]:
        s.box("Brick band", 0, 0, z, 20, 24, 3, "band")
    for j, y in enumerate((-5.9, 5.9)):
        z = 118 - 8 * j
        s.box("Pot", 0, y, 101, 10, 9, z - 101, "brick", 0.6)
        s.box("Cowl", 0, y, z - 3, 13, 11.5, 5, "sand", 0.6)
        s.box("Flue opening", 0, y, z + 2, 8, 7, 0.35, "shadow", 0.1)
    s.frame = yaw(0)


def still(s):
    # A single silhouette links the heater and the low receiver.
    s.frame = move(60 + HALF, -51, 0) @ yaw(12)
    s.lathe(
        "Firebrick furnace", 0, 0, [(0, 20), (6, 20), (7, 18), (22, 18), (25, 16)], "brick", 12, 0.5
    )
    for z in [3, 20, 24]:
        s.lathe("Bond", 0, 0, [(z, 19), (z + 2, 19)], "band", 12, 0.28)
    s.frame = s.frame @ yaw(-25)
    s.arch("Fire arch", 0, -15, 1, 9, 7, 3.8, "base")
    s.arch("Fire opening", 0, -18.8, 1, 6.6, 6, 0.5, "shadow")
    s.box("Embers", 0, -19.2, 2, 9, 1, 2.4, "amber")
    s.frame = s.frame @ yaw(25)
    s.lathe("Pot", 0, 0, [(24, 13), (27, 16), (33, 19), (40, 19), (43, 18)], "bronze", 16, 0.5)
    s.lathe(
        "Alembic",
        0,
        0,
        [(42, 19.5), (48, 18.5), (54, 14), (59, 8), (62, 6), (68, 5)],
        "copper",
        16,
        0.4,
    )
    s.lathe("Rim", 0, 0, [(40, 19.6), (43, 20.5), (45, 19.5)], "glint", 16)
    s.lathe("Finishing ring", 0, 0, [(61, 6.5), (64, 6.5)], "glint")
    s.tube(
        "Beak",
        [
            (0, 0, 65),
            (0, 0, 72),
            (3, 0, 77),
            (9, 0, 79),
            (16, 0, 77),
            (28, 0, 64),
            (39, 0, 56),
            (44, 0, 51),
            (44, 0, 43),
        ],
        [4.8, 4.6, 4.4, 4, 3.8, 3.4, 3.1, 2.9, 2.8],
        "copper",
        10,
    )
    for x in [34, 54]:
        for y in [-9, 9]:
            s.box("Stand", x, y, 0, 4, 4, 12, "wood")
    s.box("Stand top", 44, 0, 11, 29, 25, 4, "oak", 0.6)
    flask(s, 44, 0, 15, 12, "aqua")


def bench(s):
    s.frame = move(4, -69, 0) @ yaw(6)
    for x in [-18, 18]:
        for y in [-7, 7]:
            s.box("Bench foot", x, y, 0, 4, 4, 16, "wood")
    s.box("Rail", 0, -7, 11, 40, 3, 5, "wood")
    s.box("Bench", 0, 0, 15, 46, 22, 3, "oak", 0.6)
    s.box("Sample slab", 5, 0, 18, 33, 18, 1, "ivory")
    flask(s, -3, 0, 19, 7.3, "amber")
    flask(s, 13, 0, 19, 7.3, "iris")
    s.lathe("Herb bowl", -16, 0, [(18, 3), (23, 6), (25, 6)], "band", 8)
    s.lathe("Leaves", -16, 0, [(25, 5.6), (28, 3)], "leaf", 8)
    s.frame = yaw(0)


def paving(s, rows, frame=None):
    def flag(coords, i):
        s.rings(
            "Court stone",
            [[(x, y, z) for x, y in coords] for z in (-0.7, 0.45)],
            ["flag1", "flag2", "flag3"][i % 3],
            0.22,
        )

    s.frame = yaw(0) if frame is None else frame
    for i, (y, x0, x1) in enumerate(rows):
        x = x0
        j = 0
        while x < x1:
            bnd = min(x1, x + (13 if j == 0 and i % 2 else 21))
            if x1 - bnd < 7:
                bnd = x1
            flag(
                [
                    (x + 0.14, y + 0.14),
                    (bnd - 0.14, y + 0.14),
                    (bnd - 0.14, y + 10.86),
                    (x + 0.14, y + 10.86),
                ],
                j * 2 + i,
            )
            j += 1
            x = bnd


def long_hall(s):
    walls(s)
    roof(s)
    stack(s)
    still(s)
    bench(s)
    paving(
        s,
        [
            (-30, 36 + HALF, 111 + HALF),
            (-41, -70 - HALF, 119 + HALF),
            (-52, -75 - HALF, 119 + HALF),
            (-63, -76 - HALF, 119 + HALF),
            (-74, -66 - HALF, 83 + HALF),
            (-85, -46 - HALF, 35),
        ],
    )


def build(design="hall"):
    if design not in DESIGNS:
        raise ValueError(design)
    study = Study()
    study.root["design"] = design
    if design == "hall":
        long_hall(study)
    elif design == "court":
        from .alchemist_court import court

        court(study)
    else:
        from .alchemist_elbow import elbow

        elbow(study)
    bpy.context.view_layer.update()
    return study.collection
