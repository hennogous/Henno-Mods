"""Fit the Firaxis Market's two scaffold bays to CSC's existing export frame."""

import json
from math import cos, radians, sin
from pathlib import Path
from types import SimpleNamespace

import numpy as np


def rotation(degrees):
    a = radians(degrees)
    return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])


def market_frames(out, renderer):
    """Return both bays in the coordinates expected by the three site fitters."""
    path = renderer.DEFAULT_SDK / "Civ6/pantry/Geometries/DIS_COM_Market_CON.fgx"
    # The bay split and fitted end panel below depend on this SDK mesh.
    if renderer.digest(path) != "78a25e95e73511cf712aaba9341d5d14b66ab5b3e5608913eafae3966bd55008":
        raise ValueError(f"Market scaffold changed. Recheck bay and panel placement in {path}")
    files = {str(path): {}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files), out / "cache", out)
    raw = json.loads(Path(files[str(path)]["extracted"]).read_text(encoding="utf-8-sig"))
    mesh, = (m for m in raw["meshes"] if m["name"] == "Object19929")
    # The original CSC export used first-corner order. Preserve UV splits and
    # winding, including the boundary between the 269 and 319 vertex bays.
    order = list(dict.fromkeys(i for face in mesh["triangles"] for i in face[:3]))
    index = {v: i for i, v in enumerate(order)}
    faces = [[index[a], index[b], index[c], mat] for a, b, c, mat in mesh["triangles"]]
    if len(order) != 588 or len(faces) != 272:
        raise ValueError("Unexpected Market construction topology")

    # Measured against all 588 UV1/UV2 correspondences in the fitted L2 kit.
    # Keep its two bearings and terrain offsets, including the small shift of
    # the first bay's end panel. The shared shading basis was rotated once
    # with the complete kit (see docs/art/l2-placement-and-fixed-props.md).
    bays = (
        (rotation(74.22377163), [-164.699622, -27.150188, -3.421070]),
        (rotation(28.46716059), [-173.409831, -19.573670, -5.207420]),
    )
    basis = rotation(11.6467995805)
    vertices = []
    for i, src in enumerate(order):
        v = mesh["vertices"][src].copy()
        turn, offset = bays[0 if i < 269 else 1]
        xyz = turn @ v["position"] + offset
        if 200 <= src <= 203:
            xyz += [2.59225, 2.57734, 0]
        v["position"] = xyz.tolist()
        for key in ("normal", "tangent", "binormal"):
            v[key] = (basis @ v[key]).tolist()
        vertices.append(v)
    return {"vertices": vertices, "triangles": faces}
