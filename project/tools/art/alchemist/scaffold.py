"""Fit the Bakery's two scaffold bays to the stepped workshop and tower."""

from hashlib import sha256
import json
from types import SimpleNamespace

import numpy as np
from surfaces import rot, world

# Share the lower-frame bearing with the AST seed. The deck sits 29.63
# units above the Firaxis prop pivot before scaling.
TOWER_FRAME = (108, 24, 0)
TOWER_SCALE = 0.78
DECK_HEIGHT = 29.63


def staging(mod, out):
    # The source mesh is in tile space, including Bakery placement and deep
    # terrain extensions. Recheck the two bays and bearings after a donor edit.
    import render_ae_asset as renderer

    path = (mod / "Geometries/CSC_Level_2_CON+PIL.fgx").resolve()
    if sha256(path.read_bytes()).hexdigest() != (
        "208340e1dd3e506713218835a608befa871b688f5e6fd7e94642f230d9b4f1b9"
    ):
        raise ValueError("Bakery staging changed. Recheck orientation and foot levels.")
    files = {str(path): {}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files), out / "cache", out)
    with open(files[str(path)]["extracted"], encoding="utf-8-sig") as file:
        meshes = json.load(file)["meshes"]
    source = next(m for m in meshes if m["name"] == "Scaffolding")
    vertices = source["vertices"]
    xyz = np.array([v["position"] for v in vertices])
    tower = xyz[:, 1] > -40
    triangles = source["triangles"]
    assert tower.sum() == 269 and len(vertices) == 588
    assert all(len(set(tower[t[:3]])) == 1 for t in triangles)
    result = [None] * len(vertices)

    for upper in (False, True):
        # The tower frame sits on the two narrow planks of the lower Firaxis
        # scaffold. Its four uprights must land on wood, clear of the ladder.
        if upper:
            selected = tower
            donor_yaw, site_yaw = 45, -29
            scale = np.array([0.56, 0.75, 0.75])
            origin = world(TOWER_FRAME) + rot(site_yaw) @ [
                -2.30,
                -4.5,
                DECK_HEIGHT * TOWER_SCALE,
            ]
        else:
            selected = ~tower
            donor_yaw, site_yaw = -3.4, 61
            scale = np.full(3, 0.75)
            origin = world([-52, -61, 37])

        # Centre in the donor's unrotated frame before aligning to this site.
        basis = rot(donor_yaw)
        local = xyz[selected] @ basis
        centre = (local.max(axis=0) + local.min(axis=0)) / 2
        centre[2] = 0
        local -= centre
        # The terrace is flat, unlike the Bakery plot. Shorten the two
        # downhill legs to match the pair on the high side.
        if not upper:
            local[local[:, 2] < -15, 2] += 16.25
        local[:, 2] += 9.40 if upper else 2.22
        align = rot(site_yaw)
        pos = origin + (local * scale) @ align.T
        transform = align @ np.diag(scale) @ basis.T
        normal_matrix = np.linalg.inv(transform).T
        for i, point in zip(np.flatnonzero(selected), pos, strict=True):
            v = vertices[i]
            n = normal_matrix @ v["normal"]
            n /= np.linalg.norm(n)
            t = transform @ v["tangent"]
            t /= np.linalg.norm(t)
            b = transform @ v["binormal"]
            b /= np.linalg.norm(b)
            result[i] = [*point, *n, *t, *b, *v["uv"], *v["uv2"], *v["uv3"]]
    return dict(
        name="Scaffolding",
        materials=[dict(name="Surface")],
        vertices=result,
        triangles=triangles,
    )
