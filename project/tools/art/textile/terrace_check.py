"""Blender self-check on exported-path samples against the new stair and loom."""
import bpy
import sys
import json
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree

trial,poses=map(Path,sys.argv[sys.argv.index("--")+1:])
data=json.loads((trial/"terrace.json").read_text())
# Cross-check the mesh itself rather than the design constants.
hall=np.array(data[0]["points"])
assert not np.any((hall[:,0]<-40)&(hall[:,1]>-21)&(hall[:,1]<2)&(hall[:,2]<1))
stair_obj=next((p for p in data if p["label"].startswith("07")),None)
if stair_obj:
    v=np.array(stair_obj["points"])
    assert abs(v[:,0].min()+38)<1e-6
    levels={round(float(f[0,2]),2) for f in v[np.array(stair_obj["faces"])]
            if np.ptp(f[:,2])<1e-5 and np.ptp(f[:,1])>10 and f[0,2]>1 and f[:,0].min()<-12}
    assert len(levels)==8
    if stair_obj["label"]=="07  Inset stair":
        assert v[:,1].min()>16 and v[:,1].max()<=30.5
        assert abs(max(levels)-37.6)<1e-5
        # Walk from the landing to the door at x=0, y=8. Include overhanging rods.
        for part in data:
            if part["label"][:2] in ("08","09"):
                points=np.array(part["points"])
                assert not np.any((points[:,0]>-20)&(points[:,1]>0))
        assert [len(p["points"]) for p in data if p["label"].startswith("09")]==[60,60,30]
        print("Inset stair within original wall. Five fabrics and clear route to the door.")
    if stair_obj["label"]=="07  Far stair":
        assert v[:,1].min()>29 and abs(max(levels)-37.6)<1e-5
        # A person can step from the landing onto the deck and turn toward the room.
        posts=np.array(next(p["points"] for p in data if p["label"].startswith("08")))
        assert 29-posts[:,1].max()>9
        print("Far landing, rack clearance",29-posts[:,1].max())
    print("8 steps, flush foot")
else:
    print("No exterior stair")
for part in data:
    v=np.array(part["points"])
    uv=np.array(part["uv"])
    faces=np.array(part["faces"])
    assert np.abs(np.linalg.det(uv[faces[:,1:]]-uv[faces[:,:1]])).min()>1e-10
    if part["label"][:2] in ("02","04"):
        roof=v[(uv[:,0]<.25)&(uv[:,1]<.14)]
        assert np.allclose([roof[:,0].min(),roof[:,0].max()],[-4,39])
        if "roof_slope" in part:
            assert len(roof)==4 and np.ptp(roof[:,2]+.18*roof[:,0])<1e-5
            assert np.isclose(np.ptp(roof[:,2]),7.74) and np.allclose(roof[roof[:,0]==39,2],roof[:,2].min())
            print(part["label"],"single plane, rise",round(np.ptp(roof[:,2]),2))
        else:
            assert np.isclose(np.ptp(roof[:,2]),15.7)
            assert np.allclose(roof[roof[:,2]==roof[:,2].max(),0],17.5)
    assert np.all(v[np.array(part["light"])[:,1]<.5,2]>=43)
print("No apron. Matched roof spans. Only upper glazing emits.")
trees={o["label"]:BVHTree.FromPolygons(o["points"],o["faces"],all_triangles=True) for o in data}
stair=trees[stair_obj["label"]] if stair_obj else None
for name,tree in trees.items():
    if name[:2] in ("01","06","07"):
        continue  # bolts into the hall and the deck
    assert stair is None or not stair.overlap(tree),name
for name,tree in trees.items():
    if name.startswith("09"):
        for other,test in trees.items():
            if other==name or other.startswith("08"):
                continue
            assert not tree.overlap(test),(name,other)
print("Clear spacing around the drying cloths and any stairs")
# Use both actual footprints. The far stair sits across the hall from the loom.
obstacles=[np.array(p["points"]) for p in data if p["label"][:2] in ("07","11")]
for site in "3456":
    positions=np.load(poses/("poses"+site+".npz"))
    for name,key in [("body","faces"),("load","bfaces")]:
        vs=positions[name]
        faces=positions[key].tolist()
        low,high=vs.min(1),vs.max(1)
        samples=np.flatnonzero(np.logical_or.reduce([
            ((low<=points.max(0))&(high>=points.min(0))).all(1) for points in obstacles]))
        for i in samples:
            t=BVHTree.FromPolygons(vs[i].tolist(),faces,all_triangles=True)
            assert stair is None or not t.overlap(stair),(site,name,i)
            assert not t.overlap(trees["11  Loom and fibre"]),(site,name,i)
        print(site,name,len(vs),"frames checked,",len(samples),"within broad bounds")
