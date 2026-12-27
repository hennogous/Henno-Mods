"""Audit one reviewed custom hero pair, including native FGX surfaces and UVs.

Run with --out outside the repo. Requires the same Windows extractor as
render_ae_asset.py. A passing result still needs matched in-game review.
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

import audit_quarter_bases as bases
import companion_maps
import window_calibration

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "project/tools/blender"))
import render_ae_asset as renderer
from csc_model import texture_check


def inside(uv, rect):
    return np.all((uv >= rect[:2]) & (uv <= rect[2:]), axis=-1)


class Surface:
    """Triangle queries in house-local coordinates, independent of vertex order."""

    def __init__(self, mesh, spec):
        a = math.radians(spec["yaw"])
        c, s = math.cos(a), math.sin(a)
        self.rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        self.origin = np.array(spec["origin"])
        verts = mesh["vertices"]
        self.xyz = (np.array([v["position"] for v in verts]) - self.origin) @ self.rotation
        self.indices = np.array(mesh["triangles"])[:, :3]
        self.tri = self.xyz[self.indices]
        # Express UVs within the building's region so repacking the entire
        # sheet requires only an atlas_rect change, not new window probes.
        rect = np.array(spec["atlas_rect"])
        self.uv = (np.array([v["uv"] for v in verts]) - rect[:2]) / (rect[2:] - rect[:2])
        self.uv3 = np.array([v["uv3"] for v in verts])
        self.normal = np.cross(self.tri[:, 1] - self.tri[:, 0], self.tri[:, 2] - self.tri[:, 0])
        self.area = np.linalg.norm(self.normal, axis=1)
        self.normal /= np.maximum(self.area[:, None], 1e-10)

    def hits(self, point, direction=None, *, cull_backfaces=False):
        # Orthogonal projection for a surface probe, ray-plane intersection
        # for a sightline. Then reject points outside the triangle.
        delta = self.tri[:, 0] - point
        dot = lambda a, b: (a * b).sum(axis=1)
        dist = dot(delta, self.normal)
        if direction is not None:
            denom = self.normal @ direction
            dist = np.divide(dist, denom, out=np.zeros_like(dist), where=abs(denom) > 1e-8)
            valid = (dist > 0) & (abs(denom) > 1e-8)
            if cull_backfaces:
                valid &= denom < 0
        else:
            direction = self.normal
            valid = self.area > 1e-8
        offset = dist[:, None] * direction - delta
        ab = self.tri[:, 1] - self.tri[:, 0]
        ac = self.tri[:, 2] - self.tri[:, 0]
        v = dot(np.cross(offset, ac), self.normal) / np.maximum(self.area, 1e-10)
        w = dot(np.cross(ab, offset), self.normal) / np.maximum(self.area, 1e-10)
        weights = np.stack([1 - v - w, v, w], axis=1)
        valid &= weights.min(axis=1) >= -1e-4
        uv = (weights[:, :, None] * self.uv[self.indices]).sum(axis=1)
        return abs(dist[valid]), uv[valid]

    def near(self, point, tolerance):
        dist, uv = self.hits(point)
        return uv[dist <= tolerance]


def sightline_issues(surface, probes, state, description="front-facing surface"):
    """Test the nearest visible triangle along a unit ray in the hero's local frame."""
    for label, (point, direction, expected) in probes.items():
        dist, _ = surface.hits(np.asarray(point), np.asarray(direction), cull_backfaces=True)
        if not len(dist) or abs(dist.min() - expected) > .15:
            yield f"{state} missing {description} at {label}"


def portal_issues(surface, spec, state):
    """Test a delivery bay or open shop without its separate attachments."""
    portal = spec.get("service_portal") or spec.get("shop_opening")
    if not portal:
        return
    axis = np.asarray(portal["outward"], float)
    # A two-sided viewport can hide an unlined wall. Check the first
    # front-facing hit from inside the passage on each surviving surface.
    yield from sightline_issues(surface, portal.get("lining", {}), state, "inward-facing lining")
    for point in portal["clear"]:
        if (surface.hits(np.asarray(point), axis)[0] < portal["depth"]).any():
            yield f"{state} opening obstructed at {point}"
    for label, point in portal.get("posts", {}).items():
        if not inside(surface.near(point, .25), spec["timber_rect"]).any():
            yield f"{state} missing delivery timber at {label}"


def architecture_issues(worked, shell, spec):
    yield from portal_issues(worked, spec, "Worked")
    yield from portal_issues(shell, spec, "CON+PIL")
    # A missing window can expose the underside of an otherwise hidden ceiling.
    for state, model in (("Worked", worked), ("CON+PIL", shell)):
        yield from sightline_issues(model, spec.get("sightlines", {}).get(state, {}), state)
    if not spec["surfaces"] or not any(len(p) > 1 for p in spec["surfaces"].values()):
        yield "missing retained architecture and UV probes"
    if not spec["frames"] or not spec["openings"]:
        yield "missing window frame or aperture checks"
    # Oak runs along U. Compare two points on a board, independent of how
    # long that board remains after the roof and yard are stripped back.
    for label, (a, b) in spec.get("grain", {}).items():
        for state, model in (("Worked", worked), ("CON+PIL", shell)):
            if not any(abs(u - x) > max(.001, 4 * abs(v - y))
                       for u, v in model.near(a, .5) for x, y in model.near(b, .5)):
                yield f"{state} check grain along {label}"
    for label, probe in spec["surfaces"].items():
        for state, model in (("Worked", worked), ("CON+PIL", shell)):
            uv = model.near(probe[0], .5)
            if not len(uv):
                yield f"{state} missing surface at {label}"
            elif len(probe) > 1 and not np.any(abs(uv - probe[1]).max(axis=1) < .006):
                yield f"{state} UV mismatch at {label}"
    # A missing pane is not enough. Check the surviving framing against the
    # intact painted jambs, then check daylight through the former wall.
    for label, (point, expected) in spec["frames"].items():
        uv = worked.near(point, .5)
        if not np.any(abs(uv - expected).max(axis=1) < .006):
            yield f"Worked window mismatch at {label}"
        if not inside(shell.near(point, 2.3), spec["timber_rect"]).any():
            yield f"missing timber frame at {label}"
    # A window can survive intact while a rafter stops in mid-air. Probe
    # the cut ends inside their seats and the underside of retained tiles.
    # Keep the tolerance much smaller than a post or the window probe.
    for label, point in spec.get("shell_timber_contacts", {}).items():
        if not inside(shell.near(point, .2), spec["timber_rect"]).any():
            yield f"missing CON+PIL timber at {label}"
    for label, (point, axis) in spec["openings"].items():
        axis = np.array(axis, dtype=float)
        axis /= np.linalg.norm(axis)
        start = point - axis * 3
        if not (worked.hits(start, axis)[0] < 8).any():
            yield f"missing intact panel at {label}"
        if (shell.hits(start, axis)[0] < 8).any():
            yield f"blocked shell opening at {label}"


def smoke_issues(shell, origin):
    # Tile coordinates already include the baked placement. Camera direction
    # matches the CSC gameplay review rig, not every possible player rotation.
    camera = np.array([0, -980, 850]) @ shell.rotation
    source = (origin - shell.origin) @ shell.rotation
    def screened(height):
        return bool(len(shell.hits(source + [0, 0, height], camera)[0]))
    if not all(screened(h) for h in (1, 3)):
        yield "smoke source exposed to gameplay camera"
    # A rafter may cross the centreline again above the opening. Require
    # a visible stretch just above the source, not a single lucky ray.
    if not any(all(not screened(z) for z in range(h, h + 5)) for h in range(5, 26)):
        yield "smoke has no clear exit above the source"


def roof_issues(worked, shell, spec):
    """Measure model units per UV in both principal directions of every roof face."""
    roof = spec.get("roof_uv")
    if not roof:
        return
    for label, model, count in zip(("Worked", "CON+PIL"), (worked, shell), roof["triangles"], strict=True):
        mask = inside(model.uv, roof["rect"])[model.indices].all(axis=1)
        if mask.sum() != count:
            yield f"{label} roof has {mask.sum()} triangles in its swatch, expected {count}"
            continue
        uv = model.uv[model.indices[mask]]
        xyz = model.tri[mask]
        edges = uv[:, 1:] - uv[:, :1]
        if np.any(abs(np.linalg.det(edges)) < 1e-12):
            yield f"{label} collapsed roof UVs"
            continue
        # Area alone misses a tile squashed in one direction and elongated
        # in the other. Singular values also catch shear on the hip faces.
        scales = np.linalg.svd(np.linalg.solve(edges, xyz[:, 1:] - xyz[:, :1]), compute_uv=False)
        if not np.allclose(scales, roof["span"], rtol=.01):
            yield f"{label} roof UV stretch or density change ({scales.min():.2f}–{scales.max():.2f} units/UV)"


def state_ao_issues(meshes, sheet, rect):
    """Check native UV2 against the red channel, including faces below ground.

    Sample whole groups, since an exposed face can legitimately bake white.
    This supplements the full island and padding checks at bake time.
    """
    occupied = set()
    for label, mesh in meshes.items():
        indices = np.asarray(mesh["triangles"])[:, :3]
        verts = mesh["vertices"]
        uv = np.array([v["uv2"] for v in verts])
        if not inside(uv, rect).all() or np.any(uv >= 1):
            yield f"{label} AO outside allocated cell"
            continue
        triangles = uv[indices] * sheet.shape[::-1]
        area = abs(np.linalg.det(triangles[:, 1:] - triangles[:, :1])) / 2
        undersized = np.count_nonzero(area < .5)
        if undersized:
            yield f"{label} {undersized}/{len(area)} UV2 triangles cover less than half an AO texel"
        centers = triangles.mean(axis=1)
        keys = set(map(tuple, np.round(centers, 3)))
        if occupied.intersection(keys):
            yield f"{label} reuses intact AO sample positions"
        occupied.update(keys)
        x, y = centers.astype(int).T
        values = sheet[y, x]
        z = np.array([v["position"][2] for v in verts])[indices]
        below = (z.max(axis=1) <= 0) & (z.min(axis=1) < 0)
        building, footings = values[~below], values[below]
        if not below.any():
            # A continuous plinth can cross grade without a horizontal seam.
            # Use texel centres strictly inside the buried part of each face.
            # Keep the existing whole-face test for separately modelled bases.
            buried = []
            for tri, heights in zip(triangles, z):
                if heights.min() >= 0:
                    continue
                x0, y0 = np.floor(tri.min(0)).astype(int)
                x1, y1 = np.ceil(tri.max(0)).astype(int)
                yy, xx = np.mgrid[y0:y1, x0:x1]
                xy = np.column_stack((xx.ravel(), yy.ravel())) + .5
                edges = tri[1:] - tri[0]
                if abs(np.linalg.det(edges)) < 1e-10:
                    continue
                ab = (xy - tri[0]) @ np.linalg.inv(edges)
                weights = np.column_stack((1 - ab.sum(1), ab))
                hit = (weights.min(1) > 0) & (weights @ heights < 0)
                buried.extend(sheet[yy.ravel()[hit], xx.ravel()[hit]])
            footings = np.asarray(buried)
            building = values[z.mean(axis=1) >= 0]
        for region, samples in (("building", building), ("footings", footings)):
            if not len(samples) or np.ptp(samples) < 8:
                yield f"{label} flat or missing {region} AO"


def spill_issues(worked, probes, walls):
    """A painted halo is ineffective if UV3 stops at the frame."""
    tri = worked.uv3[worked.indices[walls[worked.indices].all(axis=1)]] * 512
    edges = np.roll(tri, -1, axis=1) - tri
    for name, (_, near, far) in probes.items():
        for sample in (near, far):
            # Signed edge tests accept either winding and exclude collapsed UVs.
            delta = np.asarray(sample) - tri
            cross = edges[..., 0] * delta[..., 1] - edges[..., 1] * delta[..., 0]
            covered = (np.min(cross, axis=1) >= -1e-5) | (np.max(cross, axis=1) <= 1e-5)
            if not np.any(covered & (abs(cross.sum(axis=1)) > 1e-4)):
                yield f"{name} light spill at {sample} has no receiving frame or wall"


def falloff_issues(rgb, probes):
    """Sample pane, receiving frame and outer wall before and after filtering."""
    for name, samples in probes.items():
        if any(not (2 <= x < rgb.shape[1] - 2 and 2 <= y < rgb.shape[0] - 2) for x, y in samples):
            yield f"{name} light probe too close to the sheet boundary"
            continue
        for radius in (0, 2):
            core, near, far = [
                rgb[y-radius:y+radius+1, x-radius:x+radius+1, 0].mean()
                for x, y in samples
            ]
            # The near sample must remain visibly above the dark wall even
            # after averaging. Ignore a few code values of resampling noise.
            if not (core > near > far and near >= 12 and near - far >= 6):
                yield f"{name} lacks soft window falloff at filter radius {radius}"


def geometry_issues(native, spec, base, ast):
    worked = Surface(native[base][spec.get("standing_mesh", base + "_Mesh")], spec)
    shell = Surface(native[base + "_CON+PIL"][base + "_Shell"], spec)
    yield from architecture_issues(worked, shell, spec)
    yield from roof_issues(worked, shell, spec)
    for slot, target in bases.smoke_points(ast, spec["smoke"]):
        for p in bases.points(ast):
            if bases.text(p) == target:
                yield from smoke_issues(shell, bases.position(p))
    lit = inside(worked.uv3, spec["light_rect"])
    # The receiver strips sit outside the window calibration rectangle.
    # Each globe has seven rings of nine vertices and an eight-point disk.
    for name, receiver in spec.get("receiver_lights", {}).items():
        column = receiver["column"]
        rect = [(column - 32) / 512, 0, (column + 32) / 512, .25]
        mask = inside(worked.uv3, rect)
        height = worked.xyz[mask, 2] - receiver["base"]
        uv = worked.uv3[mask] * 512
        if (mask.sum() != 71 or not np.allclose(uv[:, 0], column, atol=.1)
                or not np.allclose(uv[:, 1], 113 - 4 * height, atol=.1)):
            yield f"{name} receiver UV3 does not follow the glass and liquid"
        if np.any(np.ptp(mask[worked.indices].astype(int), axis=1)):
            yield f"{name} receiver UV3 crosses another chart"
        if inside(shell.uv3, rect).any():
            yield f"damaged shell still uses {name} emission"
    # A lit furnace can share the window cell. Check the dedicated subregion
    # separately so the floor bounds on window panes stay strict.
    if "equipment_light_rect" in spec:
        equipment = inside(worked.uv3, spec["equipment_light_rect"])
        low, high = spec["equipment_heights"]
        if (not equipment.any() or not lit[equipment].all()
                or not np.all((worked.xyz[equipment, 2] >= low) & (worked.xyz[equipment, 2] <= high))):
            yield "equipment UV3 missing or outside the equipment height range"
        if np.any(np.ptp(equipment[worked.indices].astype(int), axis=1)):
            yield "UV3 triangles cross the equipment allocation"
        if inside(shell.uv3, spec["equipment_light_rect"]).any():
            yield "damaged shell still uses equipment emission"
        lit &= ~equipment
    # A lit dormer sits above the eaves. Keep the floor bounds on the
    # ordinary wall panels and check the roof opening independently.
    if "dormer_light_rect" in spec:
        dormer = inside(worked.uv3, spec["dormer_light_rect"])
        low, high = spec["dormer_heights"]
        if (not dormer.any() or not lit[dormer].all()
                or not np.all((worked.xyz[dormer, 2] >= low) & (worked.xyz[dormer, 2] <= high))):
            yield "dormer UV3 missing or outside the roof opening"
        if np.any(np.ptp(dormer[worked.indices].astype(int), axis=1)):
            yield "UV3 triangles cross the dormer allocation"
        lit &= ~dormer
    if spec.get("spill_probes") and spec.get("glass_and_frame_share_panel"):
        # The Workshop paints glass, timber and plaster on a single quad.
        # Check the receiver against that panel and retain the full window
        # height and triangle checks below for every lit vertex.
        yield from spill_issues(worked, spec["spill_probes"], lit)
    elif spec.get("spill_probes"):
        glass = np.logical_or.reduce([inside(worked.uv, r) for r in spec["window_paint_rects"]])
        walls = lit & ~glass
        low, high = spec["spill_heights"]
        if not np.all((worked.xyz[walls, 2] >= low) & (worked.xyz[walls, 2] <= high)):
            yield "window spill outside the occupied wall"
        yield from spill_issues(worked, spec["spill_probes"], walls)
        lit &= glass
    low, high = spec["window_heights"]
    if not lit.any() or not np.all((worked.xyz[lit, 2] >= low) & (worked.xyz[lit, 2] <= high)):
        yield "window UV3 missing or outside the occupied floor"
    if np.any(np.ptp(lit[worked.indices].astype(int), axis=1)):
        yield "UV3 triangles cross the window allocation"
    yard = spec.get("breakage", []) + spec.get("construction_supplies", [])
    furnishings = set(spec.get("furnishings", []))
    for appearance in spec.get("unlit_furnishings", {}).values():
        furnishings.update(appearance)
    for geo, groups in ((base, sorted(furnishings)), (base + "_CON+PIL", yard)):
        for group in groups:
            if group not in native[geo]:
                yield f"{geo} missing {group}"
            elif inside(np.array([v["uv3"] for v in native[geo][group]["vertices"]]), spec["light_rect"]).any():
                yield f"{group} overlaps the window allocation"
    for name in native:
        # A projected wear decal has no window texture or emissive shader.
        if name != spec.get("wear") and name.startswith(base + "_") and not name.endswith("_CON+PIL"):
            for mesh in native[name].values():
                if inside(np.array([v["uv3"] for v in mesh["vertices"]]), spec["light_rect"]).any():
                    yield f"{name} prop UV3 overlaps the window allocation"
    mesh = next(iter(native[bases.DEBRIS].values()))
    xyz = np.array([v["position"] for v in mesh["vertices"]])
    # The card is slightly rotated even before AE placement. Measure its
    # short and long edges, excluding the diagonal, not an axis-aligned box.
    spans = sorted(np.linalg.norm(xyz - xyz[0], axis=1))[1:3]
    if len(xyz) != 4 or not np.allclose(spans, [50.21, 100.42], atol=.5):
        yield f"recalibrate debris plane dimensions {spans}"


def palette_issues(mod, spec):
    """Compare the approved paint regions, excluding atlas gutters."""
    origin = np.array(spec["atlas_rect"][:2])
    span = np.array(spec["atlas_rect"][2:]) - origin

    def region(sheet, rect):
        rect = np.array(rect).reshape(2, 2)
        area = np.rint((origin + span * rect) * sheet.size).astype(int).flatten()
        return sheet.crop(tuple(area))

    tones = []
    if not spec.get("texture_profile"):
        yield "missing B, N and G material review profile"
        return
    profile = texture_check.profile_for(spec["texture_profile"])
    yield from companion_maps.issues(mod, spec)
    checked = set()
    for suffix in ("", "_2"):
        mat = bases.xml(mod / "Materials" / (bases.hero_paint(spec, suffix) + ".mtl"))
        name = bases.text(bases.field(mat, "BaseColor"), "m_ObjectName")
        with Image.open(mod / "Textures" / (name + ".dds")) as sheet:
            tones.append([np.asarray(region(sheet, spec[key]).convert("L")).mean()
                          for key in ("roof_rect", "trim_rect")])
        normal = bases.text(bases.field(mat, "Normal"), "m_ObjectName")
        gloss = bases.text(bases.field(mat, "Gloss"), "m_ObjectName")
        for slot, ident in (("B", name), ("N", normal), ("G", gloss)):
            if (slot, ident) in checked:
                continue
            if not ident or not (mod / "Textures" / (ident + ".dds")).is_file():
                yield f"missing {slot} map for {spec['paint']}{suffix}"
                continue
            checked.add((slot, ident))
            yield from texture_check.audit(mod / "Textures" / (ident + ".dds"), slot,
                                           profile, spec["atlas_rect"])["findings"]
    (roof, trim), (bright, dark) = tones
    if not (roof < trim and bright > dark and bright > roof and dark < trim):
        yield "expected dark roof/light trim and the reverse on Service paint"


def audit(mod, base, spec, out, pantry, blp):
    mod = mod.resolve()
    rows = bases.xml(mod / "ArtDefs/CSC_Landmarks.artdef").findall("m_RootCollections/Element/Element")
    district = "DISTRICT_CSC_" + spec["quarter"] + "_QUARTER"
    variants = [r for d in rows if bases.text(d) == district
                for c in d.findall("m_ChildCollections/Element")
                if bases.text(c, "m_CollectionName") == "BuildingVariants" for r in c.findall("Element")]
    xlp = bases.xml(mod / "XLPs/CSC_Tilebases.xlp")
    names = {bases.text(r, "m_EntryID"): bases.text(r, "m_ObjectName") for r in xlp.findall("m_Entries/Element")}
    issues, assets = [], {}
    brief = ROOT / spec["brief"].split("#")[0]
    if not brief.is_file():
        issues.append(f"{base} missing architecture brief {brief}")

    def asset(name):
        if name not in assets:
            if name.startswith("CSC_") and name not in names:
                issues.append(f"{name} missing from tilebase XLP")
            folder = mod if name.startswith("CSC_") else pantry
            path = folder / "Assets" / (names.get(name, name) + ".ast")
            assets[name] = bases.xml(path) if path.is_file() else None
        return assets[name]

    issues.extend(window_calibration.audit(mod, pantry, base, spec, out))
    issues.extend(bases.hero_pair_issues(mod, base, spec, asset, variants))
    # Loads attached to carts share their terrain pivot. Resolve these before
    # extraction so their vertices and visibility count in each scene.
    for parent, load in spec.get("cart_loads", {}).items():
        cart = asset(parent)
        cargo = asset(load)
        if cart is None or cargo is None:
            issues.append(f"{parent} missing cart or load {load}")
            continue
        if [bases.entry(p) for p in bases.points(cart) if bases.entry(p)] != [load]:
            issues.append(f"{parent} expected one attached {load}")
        if set().union(*(bases.visible(m) for m in bases.models(cargo))) != {"Worked"}:
            issues.append(f"{load} should be visible only on the working cart")
    # A second-level garden prop can have several shared meshes. Resolve and
    # count each instance, including repeated uses of the same foliage asset.
    nested = spec.get("nested_props", {})
    for parent, expected in nested.items():
        owner = asset(parent)
        if owner is None:
            issues.append(f"missing prop parent {parent}")
            continue
        attached = Counter(bases.entry(p) for p in bases.points(owner)
                           if bases.entry(p) and bases.entry(p) != bases.DEBRIS)
        if attached != Counter(expected):
            issues.append(f"{parent} check nested prop counts {attached}")
        for name in expected:
            child = asset(name)
            if child is None or set().union(*(bases.visible(m) for m in bases.models(child))) != {"Worked", "Unworked"}:
                issues.append(f"{parent} check nested prop {name} and visibility")
    if blp:
        issues.extend(bases.package_issues(mod, blp))
    if issues and (any(v is None for v in assets.values())
                   or not all(n in assets for n in (base, base + "_2", bases.DEBRIS))):
        return issues
    # Keep texture findings independent of native checks. A low-contrast
    # swatch must never hide a missing wall, bad AO or a vertex overrun.
    missing = False
    # Extract the current production files, never a hand-selected JSON snapshot.
    files = {}
    for ast in assets.values():
        for model in bases.models(ast):
            name = bases.text(model, "m_GeoName")
            path = mod / "Geometries" / (name + ".fgx")
            if not path.exists():
                path = pantry / "Geometries" / path.name
            # Only resolve declared expansion references from their own
            # Pantry. Do not mask a missing custom FGX with a name search.
            if not path.exists() and name in spec.get("dlc_geometry", {}):
                path = pantry.parent / "DLC" / spec["dlc_geometry"][name] / "pantry" / "Geometries" / path.name
            if not path.is_file() or not path.with_suffix(".geo").is_file():
                issues.append(f"missing geometry {name}")
                missing = True
            files[str(path)] = {}
    if missing:
        return issues
    try:
        issues.extend(palette_issues(mod, spec))
    except FileNotFoundError as error:
        return issues + [f"missing palette input {error.filename}"]
    renderer.prepare_geometry(SimpleNamespace(geometries=files), out / "cache", out)
    native = {}
    for key, record in files.items():
        path = Path(key)
        meshes = json.loads(Path(record["extracted"]).read_text(encoding="utf-8-sig"))["meshes"]
        native[path.stem] = {m["name"]: m for m in meshes}
        geo = renderer.read_xml(path.with_suffix(".geo"))
        expected = [(bases.text(m), int(m.findtext("m_nVertexCount")), int(m.findtext("m_nPrimitiveCount")))
                    for m in geo.findall("m_Meshes/Element")]
        if expected != [(m["name"], len(m["vertices"]), len(m["triangles"])) for m in meshes]:
            issues.append(f"{path.stem} FGX and GEO disagree")
    standing = spec.get("standing_mesh", base + "_Mesh")
    if (standing not in native.get(base, {}) or base + "_Shell" not in native.get(base + "_CON+PIL", {})
            or not native.get(bases.DEBRIS)):
        return issues + [f"{base} missing structural mesh"]
    issues.extend(geometry_issues(native, spec, base, asset(base)))
    for key in ("state_ao", "light"):
        if spec.get(key) and not (mod / "Textures" / (spec[key] + ".dds")).is_file():
            return issues + [f"missing {key} sheet {spec[key]}"]
    if spec.get("state_ao"):
        meshes = {"Worked": native[base][standing],
                  "CON+PIL": native[base + "_CON+PIL"][base + "_Shell"]}
        with Image.open(mod / "Textures" / (spec["state_ao"] + ".dds")) as sheet:
            issues.extend(state_ao_issues(meshes, np.asarray(sheet.getchannel("R")), spec["atlas_rect"]))
    with Image.open(mod / "Textures" / (spec["light"] + ".dds")) as sheet:
        box = tuple(round(v * 512) for v in spec["light_rect"])
        rgb = np.asarray(sheet.convert("RGB"))
        for name, receiver in spec.get("receiver_lights", {}).items():
            strip = rgb[:128, receiver["column"], receiver["channel"]]
            if abs(int(strip.max()) - receiver["peak"]) > 3 or strip[:32].any():
                issues.append(f"{name} receiver glow missing, miscalibrated or above the neck")
        issues.extend(falloff_issues(rgb, spec.get("spill_probes", {})))
        warm = (rgb[:, :, 0] > rgb[:, :, 2]) & (rgb[:, :, 1] > rgb[:, :, 2])
        if "equipment_light_rect" in spec:
            x, y, right, bottom = (round(v * 512) for v in spec["equipment_light_rect"])
            if not warm[y:bottom, x:right].any():
                issues.append("no warm light in allocated equipment region")
            warm[y:bottom, x:right] = False
        x, y, right, bottom = box
        if not warm[y:bottom, x:right].any():
            issues.append("no warm light in allocated window region")
    for suffix in ("", "_2"):
        hero = asset(base + suffix)
        for state in ("Worked", "Construction", "Pillaged"):
            total = Counter()
            def count(ast):
                for model in bases.models(ast):
                    geo = bases.text(model, "m_GeoName")
                    active = {bases.text(g, "m_MeshName") for g in model.findall("m_GroupStates/Element")
                              if bases.text(g, "m_StateName") == state
                              and bases.field(g, "Visible").findtext("m_bValue") == "true"}
                    for mesh in active:
                        if mesh not in native.get(geo, {}):
                            issues.append(f"{geo} missing mesh {mesh}")
                            continue
                        category = "direct" if geo in (base, base + "_CON+PIL") else (
                            "bespoke" if geo.startswith(base + "_") else "shared")
                        total[category] += len(native[geo][mesh]["vertices"])
            count(hero)
            for p in bases.points(hero):
                if bases.entry(p):
                    child = asset(bases.entry(p))
                    if child is None:
                        issues.append(f"missing attachment {bases.entry(p)}")
                        continue
                    count(child)
                    for q in bases.points(child):
                        if bases.entry(q) in nested.get(bases.entry(p), {}) or bases.entry(q) == bases.DEBRIS or (
                                bases.entry(q) and bases.entry(q) == spec.get("cart_loads", {}).get(bases.entry(p))):
                            count(asset(bases.entry(q)))
            budget = total["direct"] + total["bespoke"]
            limit = spec.get("vertex_budget", 2200)
            print(base + suffix, state, dict(total), "scene", sum(total.values()),
                  "budget", budget, f"(review >{limit})" if budget > limit else "")
    return issues


def main():
    contracts = bases.profiles()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hero", choices=contracts)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--mod", type=Path, default=ROOT / "Civ Supply Chains")
    parser.add_argument("--pantry", type=Path, default=renderer.DEFAULT_SDK / "Civ6/pantry")
    parser.add_argument("--blp", type=Path)
    args = parser.parse_args()
    issues = audit(args.mod, args.hero, contracts[args.hero], args.out.resolve(), args.pantry.resolve(), args.blp)
    for issue in issues:
        print("-", issue)
    print(f"{len(issues)} hero findings. Review matched game captures separately.")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
