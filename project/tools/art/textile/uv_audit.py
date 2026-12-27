"""Report UV shape, seams, folds, orientation and light coverage on actual FGX triangles."""
import json
import sys
from pathlib import Path
import numpy as np
def intersections(triangles):
    """Separating-axis test on all four meshes together. Shared edges are OK."""
    lo=triangles.min(axis=1)
    hi=triangles.max(axis=1)
    order=lo[:,0].argsort()
    hits=[]
    for index,i in enumerate(order):
        candidates=order[index+1:np.searchsorted(lo[order,0],hi[i,0]-1e-6)]
        candidates=candidates[(hi[candidates,1]>lo[i,1]+1e-6)&(lo[candidates,1]<hi[i,1]-1e-6)]
        if len(candidates)==0:
            continue
        a=np.broadcast_to(triangles[i],(len(candidates),3,2))
        b=triangles[candidates]
        edges=np.concatenate([a-np.roll(a,1,1),b-np.roll(b,1,1)],axis=1)
        axes=edges[:,:,::-1]*[1,-1]
        axes/=np.maximum(np.linalg.norm(axes,axis=2,keepdims=True),1e-10)
        x,y=a@axes.transpose(0,2,1),b@axes.transpose(0,2,1)
        depth=np.minimum(x.max(1),y.max(1))-np.maximum(x.min(1),y.min(1))
        hits.extend((int(i),int(j)) for j in candidates[(depth>1e-5).all(1)])
    return hits


def inspect(path):
    native=json.loads((path/"native.json").read_text())
    cells=json.loads((path/"Source/registration.json").read_text())["uv_rectangles"]
    report={}
    ao=[]
    for name,m in native.items():
        vs=m["vertices"]
        f=np.asarray(m["triangles"])[:,:3]
        p=np.array([v["position"] for v in vs])[f]
        d=p[:,1:]-p[:,:1]
        normal=np.cross(d[:,0],d[:,1])
        area=np.linalg.norm(normal,axis=1)
        assert area.min()>1e-6
        e=d[:,0]/np.linalg.norm(d[:,0],axis=1)[:,None]
        basis=np.stack([e,np.cross(normal/area[:,None],e)],1)
        metric=d@basis.transpose(0,2,1)
        uv=np.array([v["uv"] for v in vs])[f]*1024
        regions=np.full(len(f),"",dtype=object)
        for key,(a,b,c,h) in cells.items():
            inside=np.all((uv>=[a+3.99,b+3.99]) & (uv<=[c-3.99,h-3.99]),axis=(1,2))
            regions[inside]=key
        assert all(regions)
        groups={'uv3':{}}
        # A lattice face includes both painted rails. Check that the long
        # and short lintels retain the same number of diamonds per unit.
        fascia=uv[regions=="fascia"]
        if len(fascia):
            assert len(fascia)==14
            assert np.allclose(fascia[:,:,1].min(1),225,atol=.01)
            assert np.allclose(fascia[:,:,1].max(1),255,atol=.01)
            sides=p[regions=="fascia"]
            widths=np.linalg.norm(sides[:,1,:2]-sides[:,0,:2],axis=1)
            pitch=np.ptp(fascia[:,:,0],axis=1)/widths
            assert np.allclose(pitch,120/49.25,atol=.001)
            groups["lattice_texels_per_unit"]=[float(pitch.min()),float(pitch.max())]
        # Hard edges split the hanging rug into separate indexed quads.
        # Compare coincident FGX positions across both folds as well as
        # checking each indexed chart for distortion below.
        if "cloth" in regions:
            corners={}
            for i in np.unique(f[regions=="cloth"]):
                vertex=vs[i]
                corners.setdefault(tuple(vertex["position"]),[]).append(vertex["uv"])
            jumps=[float(np.ptp(x,axis=0).max()*1024) for x in corners.values() if len(x)>1]
            groups["cloth_fold_jumps_texels"]=jumps
            assert len(jumps)==4 and max(jumps)<.01, (name,jumps)
        for slot in ["uv","uv2","uv3"]:
            xy=np.array([v[slot] for v in vs])[f]*(512 if slot=="uv3" else 1024)
            assert np.isfinite(xy).all()
            jac=np.linalg.solve(metric,xy[:,1:]-xy[:,:1])
            lengths=np.linalg.svd(jac,compute_uv=False)
            ratios=lengths[:,0]/np.maximum(lengths[:,1],1e-12)
            det=np.linalg.det(jac)
            active=np.ones(len(f),bool)
            if slot=="uv3":
                active=xy[:,:,0].max(axis=1)>6.2
                assert (active==(regions=="window")).all()
            if slot=="uv2":
                ao.append(xy)
                assert np.all((xy>=1.99)&(xy<=510.01))
            # Shared indexed edges inside a chart must retain handedness.
            edges={}
            folds=[]
            for i,face in enumerate(f):
                if not active[i]:continue
                for a,b in zip(face,np.roll(face,1)):
                    key=tuple(sorted((int(a),int(b))))
                    if key in edges and det[edges[key]]*det[i]<=0:
                        folds.append((edges[key],i))
                    edges[key]=i
            # U follows the timber length, V points down vertical courses.
            axes=basis.transpose(0,2,1)@jac
            if slot=="uv":
                # Texture V increases down the image. Horizontal courses on
                # roofs, walls and the window should have no vertical U drift.
                vertical=np.ptp(p[:,:,2],axis=1)>1e-4
                courses=np.isin(regions,["tile","stone","sandstone","brick","plaster","window","fascia","warp","fan"])
                axis=axes/np.maximum(np.linalg.norm(axes,axis=1)[:,None,:],1e-10)
                groups["course_errors"]=np.where(vertical&courses&
                    ((abs(axis[:,2,0])>.002)|(axis[:,2,1]>=0)))[0].tolist()
                # For each beam, the first quad of every side contains a
                # longitudinal edge. Test both ends of each pair of rings.
                groups["grain_errors"]=[]
                groups["checked_strips"]={}
                groups["ridge_wraps"]=[]
                used=set()
                for i,t in enumerate(f):
                    if i in used or regions[i] not in ("wood","timber","ridge","dyed"):continue
                    if i+8>len(f):continue
                    ix=f[i:i+8]
                    if len(np.unique(ix))!=10 or not np.all(regions[i:i+8]==regions[i]):continue
                    if not np.all(ix[::2,2]-ix[::2,0]==6):continue
                    used.update(range(i,i+8))
                    material=regions[i]
                    checked=groups["checked_strips"]
                    checked[material]=checked.get(material,0)+1
                    indexes=ix[::2,0]
                    before=np.array([vs[k]["uv"] for k in indexes])
                    after=np.array([vs[k+5]["uv"] for k in indexes])
                    if material=="ridge":
                        # Check at all four corners rather than a single
                        # pixel on the camera-facing side.
                        points=np.array([vs[k]["position"] for k in indexes])
                        top=int(np.argmax((points[:,2]+np.roll(points[:,2],-1))/2))
                        v=(before[:,1]*1024-148)/56
                        groups["ridge_wraps"].append(dict(id=i,top=top,
                            crown_v=float((v[top]+v[(top+1)%4])/2),
                            side_edges=[float(v[0]),float(v[3])]))
                    if np.any(abs(after[:,1]-before[:,1])>1e-5):
                        groups["grain_errors"].append(i)
            for key in sorted(set(regions[active])):
                ids=np.where((regions==key)&active)[0]
                r=ratios[ids]
                density=np.sqrt(abs(det[ids]))
                worst=int(ids[r.argmax()])
                g=dict(triangles=len(ids),stretch=[float(x) for x in np.percentile(r,[50,95,100])],
                    texels_per_unit=[float(x) for x in np.percentile(density,[0,50,100])],
                    worst=worst,collapsed=int(sum(abs(det[ids])<1e-8)),
                    negative_uv_handedness=int(sum(det[ids]<0)),
                    over_2=[int(i) for i in ids[ratios[ids]>2.001]],
                    over_4=[int(i) for i in ids[ratios[ids]>4.001]])
                groups.setdefault(slot,{})[key]=g
            groups[slot+"_folds"]=folds
        report[name]=groups
    report[next(iter(report))]["shared_ao_overlaps"]=intersections(np.concatenate(ao))
    return report


if __name__=="__main__":
    report=inspect(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(report,indent=2))
    for slot in ("uv","uv2","uv3"):
        print(slot, "folds",sum(len(a[slot+"_folds"]) for a in report.values()))
        for key in sorted(set().union(*(a[slot] for a in report.values()))):
            rows=[a[slot][key] for a in report.values() if key in a[slot]]
            if rows:
                print(key,sum(x["triangles"] for x in rows),"max",round(max(x["stretch"][2] for x in rows),2),
                      ">2",sum(len(x["over_2"]) for x in rows),">4",sum(len(x["over_4"]) for x in rows))
