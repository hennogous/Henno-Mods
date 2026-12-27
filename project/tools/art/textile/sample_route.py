"""Recreate Blender clearance fixtures from the native Tailors clip readback.

Arguments are the Working Files Delivery directory, a resolved context/bases.json
and an output directory. motion.npz is the preserved shared 30 Hz gait sample.
"""
import json
from pathlib import Path
import sys

import numpy as np


def rotation(yaw):
    c, s = np.cos(yaw), np.sin(yaw)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def world_tracks(path):
    lines = path.read_text().splitlines()
    assert "FrameCount: 2041" in lines and "FPS: 30" in lines
    for name in ("DonkeyPath", "Cargo"):
        start = lines.index(name) + 1
        yield np.loadtxt(lines[start:start + 2041]).reshape(-1, 4, 4).transpose(0, 2, 1)


def sample(delivery, context, out):
    out.mkdir(exist_ok=True, parents=True)
    job = json.loads(context.read_text())
    bale = next(g for g in job["geometries"].values() if g["id"] == "CSC_ALL_Textile_Bale")
    mesh = json.loads(Path(bale["extracted"]).read_text(encoding="utf-8-sig"))["meshes"][0]
    stock = np.array([v["position"] for v in mesh["vertices"]]) * .8
    gait = np.load(delivery / "motion.npz")
    path, cargo = world_tracks(delivery / "verify/clip.na2")
    for idx in ("3", "4", "5", "6"):
        name = "CSC_TAILORS_Classical_Base_0" + idx
        asset = job["assets"][job["roots"][name]]
        anchor = next(p for p in asset["attachments"] if "Delivery.ast" in p["asset"])
        rot = rotation(-anchor["rotation"][2])
        position = np.array(anchor["position"]) * 10

        def local(vertices, track):
            points = vertices @ track[:, :3, :3].transpose(0, 2, 1) + track[:, None, :3, 3]
            return ((points @ rot.T + position - [9, -160, 0]) @ rotation(np.radians(48))).astype("f")

        np.savez(out / f"poses{idx}.npz", body=local(gait["body"], path), load=local(stock, cargo),
                 stockbody=local(gait["body"], gait["path"]), stockload=local(stock, gait["cargo"]),
                 faces=gait["faces"], bfaces=np.array(mesh["triangles"])[:, :3])


if __name__ == "__main__":
    sample(*map(Path, sys.argv[1:]))
