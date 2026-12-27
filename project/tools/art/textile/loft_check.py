"""Check the hanging cloth on the exported Standard building in background Blender."""
import json,sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

w=Path(sys.argv[sys.argv.index("--")+1])
m=json.loads((w/"native.json").read_text())["CSC_TAILORS_Textile_Workshop"]
v=np.array([p["position"] for p in m["vertices"]])
uv=np.array([p["uv"] for p in m["vertices"]])*1024
f=np.array(m["triangles"])[:,:3]
cells=json.loads((w/"Source/registration.json").read_text())["uv_rectangles"]
def faces(key):
    x,y,r,b=cells[key]
    return np.where(((uv[f] > [x,y])&(uv[f] < [r,b])).all((1,2)))[0]
cloth=np.concatenate([faces(k) for k in ("weft","dyed","warp","yarn")])
rest=np.setdiff1d(np.arange(len(f)),cloth)
def tree(ii,points):
    return BVHTree.FromPolygons(points.tolist(),f[ii].tolist(),all_triangles=True)

# Clip the two top corners by 0.01 units along each fabric edge to
# exclude the intended contact with the underside of the drying rail.
test=v.copy()
verts=np.unique(f[faces("yarn")])
anchors=verts[np.isclose(v[verts,2],56.2)]
assert len(anchors)==10*4
for j in anchors:
    # Follow the same U on this specific quad. Several lengths share UVs.
    incident=np.unique(f[np.any(f==j,axis=1)])
    hems=incident[(v[incident,2]<50)&np.isclose(uv[incident,0],uv[j,0])]
    assert len(hems)==1
    k=hems[np.argmin(np.linalg.norm(v[hems]-v[j],axis=1))]
    delta=v[k]-v[j]
    assert delta[2]<-10
    test[j]+=delta*(.01/-delta[2])
hits=tree(cloth,test).overlap(tree(rest,v))
print("CHECK cloth intersections",len(hits),flush=True)
assert not hits,[(int(cloth[i]),int(rest[j])) for i,j in hits]
# Recover the hang points from the upper edges on the exported mesh.
scene=tree(np.arange(len(f)),v)
a=np.radians(48)
rotation=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
local=(v-[9,-160,0])@rotation
lengths={}
for face in f[faces("yarn")]:
    top=face[np.isclose(v[face,2],56.2)]
    if len(top)!=2:
        continue
    x,y=np.round(local[top,:2].mean(0),1)
    ids=[int(i) for i in faces("yarn") if abs(local[f[i],0].mean()-x)<3
         and abs(local[f[i],1].mean()-y)<1]
    assert len(ids)==4,(x,y,ids)
    # Use the first side's Y, regardless of the native triangle order.
    corners=np.unique(f[ids])
    y=np.round(local[corners,1].min(),1)
    lengths[float(x),float(y)]=ids
assert len(lengths)==10
assert sorted(sum(lengths.values(),[]))==list(faces("yarn"))

def visibility(ids,direction):
    visible=0
    total=0
    for i in ids:
        p,q,r=v[f[i]]
        if np.cross(q-p,r-p)@np.array(direction)<=0:
            continue
        for u in range(10):
            for t in range(10-u):
                point=Vector(p+((u+.3)*(q-p)+(t+.3)*(r-p))/10)
                hit=scene.ray_cast(point+direction*300,-direction)[2]
                visible+=int(hit in ids)
                total+=1
    return {"visible_samples":visible,"total_samples":total}

result={}
for name,delta in dict(quarter=(0,-980,834),rear=(0,980,274),corner=(-610,830,490),
                       east=(560,830,405),yard=(-240,-980,250),high=(-140,980,834)).items():
    direction=Vector(delta if name=="quarter" else rotation@delta).normalized()
    view={xy:visibility(ids,direction) for xy,ids in lengths.items()}
    seen=[xy for xy,counts in view.items() if counts["visible_samples"]]
    print("CHECK",name,len(seen),"lengths",seen,flush=True)
    result[name]={str(xy):counts for xy,counts in view.items()}
    if name=="quarter":
        assert len({y for x,y in seen})>=4
    if name in ("rear","high"):
        assert any(x < -18 for x,y in seen) and any(-18 < x < 0 for x,y in seen)
(w/"loft-visibility.json").write_text(json.dumps(result,indent=2))
