"""Blender background job. Reuse the native storage crane and the separately animated donkey."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, bpy.utils.user_resource("SCRIPTS", path="addons"))
from civ6_animation import backend, core

out, nexus = sys.argv[sys.argv.index("--") + 1:]
out = Path(out)
src = Path(__file__).resolve().parents[4] / "Civ Supply Chains"
name = "CSC_APOTHECARIES_Delivery"
rig_name = name + "_Rig"
base = "CSC_ALL_Delivery.fgx"
geo, ani = out/"stage/Geometries", out/"stage/Animations"
for folder in [out/"source", geo, ani]:
    folder.mkdir(parents=True, exist_ok=True)
backend.run(nexus, "extract", src/"Geometries"/base, src/"Animations"/base, out/"source", 30, 0, 0)
raw = core.parse_na2(out/"source/clip.na2")[0]
assert raw["count"] == 2041 and raw["fps"] == 30
tracks = {k: np.array(v).reshape(-1,4,4).transpose(0,2,1).copy()
          for k,v in raw["tracks"].items() if not k.startswith("Donkey_")}
tracks[rig_name] = tracks.pop("CSC_ALL_Delivery_Rig")
t = np.arange(2041)/30


def smooth(s):
    u = np.clip(s, 0, 1)
    return u*u*(3-2*u)


# Stay on the straight section leading to the Herbalist. The existing crane,
# the turn in the lane, and the 68 s local gait keep their native timing.
path = tracks["DonkeyPath"]
direction = path[60,:3,0] / np.linalg.norm(path[60,:3,0])
shift = -11.1*(1-smooth((t-2)/3)) + 5.4*smooth((t-53)/4.5)
path[:,:3,3] += shift[:,None]*direction
# Hold the entire sled inside while the shutters close. Only turn or shrink
# behind closed doors. Move the tiny rig back inside before the next cycle.
path[1726:1747] = path[1725]
path[1747:1762] = np.array(
    [core.world_matrix(v) for v in raw["tracks"]["DonkeyPath"][1726:1741]])
path[1747:1762,:3,3] = path[1725,:3,3]
path[1762:,:3,3] = path[1725,:3,3] + smooth((t[1762:]-59)/2)[:,None]*(path[0,:3,3]-path[1725,:3,3])
path[-1] = path[0]
for key in ["Cargo","Cargo_TipUpright"]:
    c = tracks[key]
    c[:,:3,3] -= 11.1*(1-smooth((t-2)/3)+smooth((t-54)/2))[:,None]*direction
    # Keep the deposited load underground until the returning animal is gone.
    c[1680:1771] = c[1680]
    c[1771:1831] = np.array([core.world_matrix(v) for v in raw["tracks"][key][1681:1741]])
    c[1771:1831,:3,3] -= 11.1*direction
    c[1831:,:3,3] = c[1830,:3,3]+smooth((t[1831:]-62)/3)[:,None]*(c[0,:3,3]-c[1830,:3,3])
    c[-1] = c[0]
    # The flat underside sits on the sled deck below the shared Cargo
    # pivot. Raise it together with the hook and shorten the hidden slide
    # so the wider corners clear the inside face of the rear wall.
    c[:,2,3]-=1.5*smooth(t)*(1-smooth((t-28)/4))
    c[:,1,3]+=3*smooth((t-43)/2)*(1-smooth((t-47)/2))
for key in ["Hoist","Load"]:
    tracks[key][:,2,3]-=1.5*smooth((t-24)/3)*(1-smooth((t-28)/4))


def rotation(angle):
    c,s = math.cos(angle),math.sin(angle)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])


# House-local coordinates to the unrotated delivery pivot. The delivery
# attachment uses Bakers 03's storage transform, not Tailors' offset storage.
axes = rotation(math.radians(16)-.386455)
offset = rotation(-.386455) @ np.array([18+31.39355,-162-167.99297,0])
# A lateral shift alone would put the back runner through the far wall.
# Straighten the approach around the house centre. Transform the carrier and
# cargo together and blend into the original path outside the threshold.
blend = 1-smooth((t-5.15)/2.55)+smooth((t-51)/3.2)
for i,amount in enumerate(blend):
    turn=rotation(math.radians(-16)*amount)
    delta=offset-turn@offset+axes@np.array([-1.8,.3,0])*amount
    for key in ("DonkeyPath","Cargo","Cargo_TipUpright"):
        pose=tracks[key][i]
        pose[:3]=turn@pose[:3]
        pose[:3,3]+=delta

openness = (smooth((t-1.08)/.88)-smooth((t-5.65)/.9)
            + smooth((t-52.6)/.9)-smooth((t-57.36)/.75))
for key, side in [("SouthGate",1),("NorthGate",-1)]:
    hinge = axes @ [-36,-side*13.4,0] + offset
    gate = np.repeat(np.eye(4)[None,:,:],len(t),axis=0)
    gate[:,:3,:3] = [rotation(math.radians(side*145)*v) for v in openness]
    gate[:,:3,3] = hinge-gate[:,:3,:3]@hinge
    tracks[key] = gate
np.savez(out/"target.npz", **tracks)
# NA2 world tracks define the evaluated pose. Export through the same bone
# basis conversion as the original coordinated delivery.
lines = (out/"source/model.cn6").read_text().splitlines()
parents = {}
for row in lines[2:35]:
    number, label, rest = row.split('"')
    parents[label] = lines[int(rest.split()[0])+2].split('"')[1] if int(number) else None
for key in ("SouthGate","NorthGate"):
    parents[key] = "CSC_ALL_Delivery_Rig"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = rig_name
bones = rig.data.edit_bones
bones.remove(bones[0])
names = [rig_name]+[k for k in parents if k in tracks]
assert set(names)==set(tracks), names
for key in names[1:]:
    bone = bones.new(key)
    bone.head, bone.tail = Vector((0,0,0)), Vector((0,1,0))
    if parents[key] != "CSC_ALL_Delivery_Rig":
        bone.parent = bones[parents[key]]
bpy.ops.object.mode_set(mode='OBJECT')
rows = ["// Apothecaries delivery","FrameSets: 1","FrameCount: 2041","FirstFrame: 1",
        "LastFrame: 2041","FPS: 30",f"Bones: {len(names)}"]
for key in names:
    rows.append(key)
    rows.extend(" ".join(f"{n:.10g}" for n in v.T.flat) for v in tracks[key])
clip = out/"delivery.na2"
clip.write_text("\n".join(rows)+"\n")
core.import_na2(clip,rig,action_name=name)
bpy.context.scene.frame_set(811)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"route.blend"))
report = core.export_animation(ani/(name+".fgx"),rig,nexus,1,2041,include_model=False,overwrite=True)
assert abs(report["duration"]-68)<.001
print("Exported",report["bones"])
