"""Blender background job. Reuse the native storage crane and the shared rig with a Tailors-only approach."""
import sys
import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, bpy.utils.user_resource("SCRIPTS", path="addons"))
from civ6_animation import backend, core
out, nexus, *options = sys.argv[sys.argv.index("--") + 1:]
art = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(art))
from delivery_pace import check_pace, pace_approaches
site = json.loads((art/"heroes/CSC_TAILORS_Textile_Workshop.json").read_text())
# The original control points were authored in the previous 48-degree frame.
turn_degrees = site["yaw"] - 48
if options and float(options[0]) != turn_degrees:
    raise ValueError("Requested turn disagrees with the active Workshop profile")
out = Path(out)
src = Path(__file__).resolve().parents[4] / "Civ Supply Chains"
name = "CSC_TAILORS_Delivery"
rig_name = "CSC_ALL_Delivery_Rig"
base = "CSC_ALL_Delivery.fgx"
ani = out/"stage/Animations"
for folder in [out/"source", ani]:
    folder.mkdir(parents=True, exist_ok=True)
backend.run(nexus, "extract", src/"Geometries"/base, src/"Animations"/base, out/"source", 30, 0, 0)
raw = core.parse_na2(out/"source/clip.na2")[0]
assert raw["count"] == 2041 and raw["fps"] == 30
tracks = {k: np.array(v).reshape(-1,4,4).transpose(0,2,1).copy()
          for k,v in raw["tracks"].items() if not k.startswith("Donkey_")}


def R(t):
 c,s=np.cos(t),np.sin(t)
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])

# The door is in the negative-X wall. Turn about the sled center, not
# the off-axis bone pivot. Preserve the unloading and crane tracks.
def bend(P):
 anchor=np.array([-31.39355,167.99297,0])
 rot=R(.386455)
 A=R(np.radians(48))
 def local(X):return ((X@rot.T+anchor)-[9,-160,0])@A
 loc=local(P[:,:3,3])
 yaw=np.arctan2(P[:,1,0],P[:,0,0])+.386455-np.radians(48)
 q=loc.copy();q[:,0]+=5*np.sin(yaw);q[:,1]-=5*np.cos(yaw)
 pose=np.column_stack([q[:,:2],np.degrees(yaw)])
 pose[1300:,2]%=360
 target=pose.copy()
 def fit(seq):
  for (i,u,du),(k,v,dv) in zip(seq,seq[1:]):
   t=np.arange(k-i)[:,None]/(k-i);s=(3-2*t)*t*t
   target[i:k]=(1-s)*np.array(u)+s*np.array(v)+t*(1-t)*(k-i)/30*((1-t)*np.array(du)-t*np.array(dv))
 def at(i):return (i,pose[i],(pose[i+1]-pose[i-1])*15)
 stop=(0,0,0)

 fit([(0,(-2.5,-8,0),stop),(57,(-2.5,-8,0),stop),(101,(-34,-8,0),(-29,0,0)),(143,(-67,-4.8,-7),(-17,5,-24)),(175,(-79,9,-66),(-5,21,-64)),(205,(-80,26,-119),(9,16,-54)),(235,(-66,38,-158),(22,7,-24)),at(265)])
 fit([at(1509),(1542,(-80,19,82),(-1,-18,54)),(1570,(-76,2,134),(10,-13,62)),(1606,(-62,-7,173),(16,-3,14)),(1650,(-39,-8,180),(18,0,0)),(1725,(0,-8,180),stop),(1740,(0,-8,180),stop)])
 # Carry the two door crossings with the Workshop, easing back to the
 # original road before the storage yard. Keep the crane transfer fixed.
 origin=site["origin"]
 offset=(np.asarray(origin)-[9,-160,0])@A
 frame=np.arange(len(target))
 blend=np.clip(np.maximum((221-frame)/90,(frame-1510)/82),0,1)
 target[:1740,:2]+=(blend**2*(3-2*blend))[:1740,None]*offset[:2]
 # Shorten the sweep around the tree at the outside of the bend. The
 # returning empty sled swings farther out than the departing load.
 for center,amount in ((145,4.0),(1597,8.6)):
  t=(frame-center)/28
  target[:,0]+=amount*np.exp(-t*t)
 # Rotate the complete sled at the doorway. Fade the rigid transform
 # along the approach, leaving the storage crane and its transfer fixed.
 if turn_degrees:
  blend=np.clip(np.maximum((215-frame)/79,(frame-1515)/91),0,1)
  turns=turn_degrees*blend**2*(3-2*blend)
  for i,angle in enumerate(turns):
   target[i,:2]=offset[:2]+R(np.radians(angle))[:2,:2]@(target[i,:2]-offset[:2])
   target[i,2]+=angle
  # Pull in the outer sweep around tree 74. The longer return swing also
  # has to clear the Dockmaster cart while the sled turns into the doorway.
  if turn_degrees==20:
   pull=6.5*np.exp(-((frame-174)/34)**2)+11.5*np.exp(-((frame-1591)/42)**2)
   target[:,:2]+=pull[:,None]*R(np.radians(20))[:2,0]
 for i in [*range(320),*range(1430,1740)]:
  turn=R(np.radians(target[i,2]-pose[i,2]))
  d=np.r_[target[i,:2],q[i,2]]

  for key in (('DonkeyPath','Cargo','Cargo_TipUpright') if i<320 else ('DonkeyPath',)):
   mat=tracks[key][i]
   mat[:3,:3]=rot.T@A@turn@A.T@rot@mat[:3,:3]
   mat[:3,3]=rot.T@(A@(turn@(local(mat[:3,3])-q[i])+d)+[9,-160,0]-anchor)
 t=np.clip(np.arange(60)/30,0,1)
 for key in ['Cargo','Cargo_TipUpright']:
  tracks[key][1680:1740,2,3]-=30*t*t*(3-2*t)
 for key in ['Cargo','Cargo_TipUpright','DonkeyPath']:
  assert np.linalg.norm(tracks[key][1740,:3,0])<.001
  tracks[key][1740:]=tracks[key][0]


bend(tracks["DonkeyPath"])
pace_approaches(tracks)
np.savez(out/"target.npz", **tracks)
# NA2 world tracks define the evaluated pose. Export through the same bone
# basis conversion as the original coordinated delivery.
lines = (out/"source/model.cn6").read_text().splitlines()
parents = {}
for row in lines[2:35]:
    number, label, rest = row.split('"')
    parents[label] = lines[int(rest.split()[0])+2].split('"')[1] if int(number) else None
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = rig_name
bones = rig.data.edit_bones
bones.remove(bones[0])
names = [rig_name]+[k for k in parents if k in tracks and k != rig_name]
assert set(names)==set(tracks), names
for key in names[1:]:
    bone = bones.new(key)
    bone.head, bone.tail = Vector((0,0,0)), Vector((0,1,0))
    if parents[key] != "CSC_ALL_Delivery_Rig":
        bone.parent = bones[parents[key]]
bpy.ops.object.mode_set(mode='OBJECT')
rows = ["// Tailors delivery","FrameSets: 1","FrameCount: 2041","FirstFrame: 1",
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

test=out/"verify"
test.mkdir(exist_ok=True)
backend.run(nexus,"extract",src/"Geometries"/base,ani/(name+".fgx"),test,30,0,0)
decoded=core.parse_na2(test/"clip.na2")[0]
assert decoded["count"]==2041 and decoded["fps"]==30
for key in ("DonkeyPath","Cargo","Cargo_TipUpright"):
    got=np.array(decoded["tracks"][key]).reshape(-1,4,4).transpose(0,2,1)
    if key == "DonkeyPath":
        check_pace(got)
    delta=abs(got-tracks[key])
    print("Maximum errors",key,delta[:,:3,3].max(),delta[:,:3,:3].max(),flush=True)
    # Bound drift on the two authored bends. Exclude the crane transfer
    # and the hidden reset inside the building from the doorway tolerance.
    crossing=np.r_[0:320,1509:1680]
    assert np.max(delta[crossing,:3,3])<.05
    assert np.max(delta[:1738,:3,3])<.25
