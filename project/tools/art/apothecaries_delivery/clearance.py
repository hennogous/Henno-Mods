"""Sample the cooked-input native clips and test mesh intersections on flat ground."""
import json
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Euler
from mathutils.bvhtree import BVHTree

sys.path.insert(0,bpy.utils.user_resource("SCRIPTS",path="addons"))
from civ6_animation import backend,core
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"blender"))
from csc_model.herbalist_site import ORIGIN, YAW, SCALE, GATE_X

out=Path(sys.argv[sys.argv.index("--")+1])
nexus=sys.argv[-1]
src=Path(__file__).resolve().parents[4]/"Civ Supply Chains"
stage=out/"stage"
name="CSC_APOTHECARIES_Delivery"
donkey="CSC_ALL_Delivery_Donkey.fgx"
backend.run(nexus,"extract",stage/"Geometries"/(name+".fgx"),stage/"Animations"/(name+".fgx"),
            out/"verify",30,0,0)
motion=core.parse_na2(out/"verify/clip.na2")[0]
assert motion["count"]==2041
tracks={k:np.array(v).reshape(-1,4,4).transpose(0,2,1) for k,v in motion["tracks"].items()}
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from delivery_pace import check_pace
check_pace(tracks["DonkeyPath"])
d=json.loads((out/"resolved.json").read_text())
objects={}
moving={}
fixed=[]


def meshes(key):
    for model in d["assets"][key]["models"]:
        g=model["geometry"]
        if not g:
            continue
        if g not in objects:
            data=json.loads(Path(d["geometry"][g]["extracted"]).read_text(encoding="utf-8-sig"))
            objects[g]={m["name"]:m for m in data["meshes"]}
        for group in model["groups"]:
            m=objects[g][group["mesh"]]
            first=group["first"]
            pts=np.array([v["position"] for v in m["vertices"]])
            tris=np.array(m["triangles"])[first:first+group["count"],:3]
            yield group["mesh"],pts,tris


def place(key,mat,label):
    ast=d["assets"][key]
    if ast["id"]==name:
        moving["origin"]=mat
        for mesh,pts,tris in meshes(key):
            if mesh=="Herbalist_Service_Doors":
                moving["gate"]=(pts,tris)
        cargo=next(p for p in ast["attachments"] if p["bone"]=="Cargo")
        _,pts,tris=next(meshes(cargo["asset"]))
        moving["cargo"]=(pts*cargo["scale"],tris)
        return
    for mesh,pts,tris in meshes(key):
        if mesh=="CSC_APOTHECARIES_Herbalist_Mesh":
            moving["frame_start"]=len(tris)-36
        xyz=pts@mat[:3,:3].T+mat[:3,3]
        fixed.append((label+"/"+mesh,BVHTree.FromPolygons(xyz.tolist(),tris.tolist(),all_triangles=True)))
    for p in ast["attachments"]:
        transform=np.eye(4)
        x,y,z=p["rotation"]
        transform[:3,:3]=np.array(Euler((x,y,-z)).to_matrix())*p["scale"]
        transform[:3,3]=np.array(p["position"])*10
        # AE can rename the storage socket (e.g. Store_40 on 04). Identify
        # the receiving floor by its actual asset, keeping other sockets unique.
        child = d["assets"][p["asset"]]["id"]
        place(p["asset"],mat@transform,child if child in (
            "CSC_APOTHECARIES_Storage_L", "CSC_APOTHECARIES_Storage_L_2") else p["id"])


for key in d["roots"]:
    place(key,np.eye(4),d["assets"][key]["id"])
origin=moving["origin"]
gate,faces=moving["gate"]
bag,bfaces=moving["cargo"]
bpy.ops.wm.read_factory_settings(use_empty=True)
core.import_native(src/"Animations"/donkey,src/"Geometries"/donkey,nexus)
scene=bpy.context.scene
ob=next(o for o in scene.objects if o.type=="MESH")
hits={}
walk=[]
hinges=[]
for i in range(2041):
    scene.frame_set(i+1)
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=ev.to_mesh()
    if not i:
        mesh.calc_loop_triangles()
        body_faces=[list(t.vertices) for t in mesh.loop_triangles]
    coords=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get("co",coords)
    ev.to_mesh_clear()
    m=origin@tracks["DonkeyPath"][i]@np.array(ev.matrix_world)
    body=coords.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    walk.append(body)
    doors=[]
    for j,k in enumerate(("SouthGate","NorthGate")):
        transform=origin@tracks[k][i]
        doors.append(gate[j*24:j*24+24]@transform[:3,:3].T+transform[:3,3])
    panels=np.concatenate(doors)
    hinges.append(panels)
    gt=BVHTree.FromPolygons(panels.tolist(),faces.tolist(),all_triangles=True)
    for label,other in fixed:
        crossings=gt.overlap(other)
        if label.endswith("/CSC_APOTHECARIES_Herbalist_Mesh"):
            # The last 36 triangles are the two jambs and header added in
            # entrance(). Only those pieces may touch the hinged leaves.
            crossings=[pair for pair in crossings if pair[1]<moving["frame_start"]]
        if crossings:
            hits.setdefault("door vs "+label,[]).append(i)
    ct=origin@tracks["Cargo"][i]
    load=bag@ct[:3,:3].T+ct[:3,3]
    for part,points,triangles in [("sled",body,body_faces),("load",load,bfaces)]:
        if np.ptp(points,axis=0).max()<.1 or points[:,2].max()<0:
            continue
        tree=BVHTree.FromPolygons(points.tolist(),triangles,all_triangles=True)
        for label,other in fixed+[("doors",gt)]:
            if tree.overlap(other):
                hits.setdefault(part+" vs "+label,[]).append(i)
np.savez(out/"sweep.npz",walk=np.array(walk,np.float32),faces=body_faces,doors=hinges)
(out/"contacts.json").write_text(json.dumps(hits))
print("Frames 2041, static meshes",len(fixed))
for k,frames in hits.items():
    print(k,len(frames),round(min(frames)/30,2),round(max(frames)/30,2))
    # The runners contact the plank surface. The delivered basket sinks
    # through the receiving floor inside the store during the hidden reset.
    if k.startswith("sled vs ") and k.endswith("/DIS_PRD_Wood_Plank"):
        assert min(frames)>=21*30 and max(frames)<=36*30
    elif k in ("load vs CSC_APOTHECARIES_Storage_L/CSC_Storage_L_Bldg",
               "load vs CSC_APOTHECARIES_Storage_L_2/CSC_Storage_L_Bldg"):
        assert min(frames)>=45*30 and max(frames)<=46*30
    else:
        raise AssertionError(k)

# During spawn and reset, every vertex must fit behind the closed leaves
# and within the actual tapered, chamfered lower-storey wall footprint.
for i in [*range(32),*range(1746,2041)]:
    assert np.abs(hinges[i]-hinges[0]).max()<.15, i
    ct=origin@tracks["Cargo"][i]
    goods=bag@ct[:3,:3].T+ct[:3,3]
    check=np.vstack([walk[i],goods[goods[:,2]>0]])
    local=(check-[*ORIGIN,0])@np.array(Euler((0,0,np.radians(YAW))).to_matrix())
    x,y,z=local.T
    w=34*SCALE+(11*SCALE-z)/np.where(z<=11*SCALE,16,34)
    house=(abs(x)<w)&(abs(y)<w-3*SCALE)&(abs(x)+abs(y)<2*w-11*SCALE)&(z<45*SCALE)
    bay=(x>GATE_X+1)&(x<-25)&(abs(y)<13)&(z<28)
    assert np.all(house|bay),(i,local[~(house|bay)][:3])
print("Closed-door spawn and reset enclosed")

# The 02 leaves live in tile coordinates. Compare both ends of the round-
# tripped 03 animation to their matching export, including hinge placement.
rows=(out/"CSC_APOTHECARIES_Herbalist_ClosedDoors.cn6").read_text().splitlines()
closed=np.array([row.split()[:3] for row in rows[rows.index("vertices")+1:rows.index("triangles")]], float)
error=np.abs(closed-np.array([hinges[0],hinges[-1]])).max()
assert error < .15, error
print("Fixed and moving leaves agree within", round(error,4))

# Preserve the tight bend even when a wider swing would miss every prop.
# Measure the harness centre in the house frame rather than the offset rig
# origin. Allow two units above the measured 35.8 and 26 for clip sampling.
local_axes=np.array(Euler((0,0,np.radians(YAW))).to_matrix())
poses=origin @ tracks["DonkeyPath"]
forward=poses[:,:3,0]
forward=forward/np.linalg.norm(forward,axis=1)[:,None]
centres=poses[:,:3,3]+5*np.cross(forward,[0,0,1])
path=(centres-[*ORIGIN,0])@local_axes
for label,start,end,limit in [("Departure",90,300,38), ("Return",1410,1650,28)]:
    section=path[start:end+1,:2]
    reach=GATE_X-section[:,0].min()
    print(label,"reach beyond portal",round(reach,2))
    assert 0 < reach <= limit and section[:,1].min() >= -3, label
