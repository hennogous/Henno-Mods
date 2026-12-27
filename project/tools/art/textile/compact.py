"""Gallery 28 to 29. Compact native splits without repacking the painted islands."""
import sys,json
import numpy as np
from pathlib import Path


def prune(m,keep):
    faces=np.asarray(m['triangles'])[keep].copy()
    used,indices=np.unique(faces[:,:3].ravel(),return_inverse=True)
    faces[:,:3]=indices.reshape(-1,3)
    m["vertices"]=[m["vertices"][i] for i in used]
    m["triangles"]=faces.tolist()


def wheels(mesh):
    # Refit the two ten-sided wheels to octagons. Keep the two hubs,
    # separate cap normals, tyre seam and all existing atlas slots.
    v=np.asarray(mesh["vertices"])
    f=np.asarray(mesh["triangles"])
    keep=np.ones(len(f),bool)
    for start,first in [(110,76),(190,140)]:
        for index in (start,start+10):
            ring=v[index:index+10]
            transform=np.linalg.lstsq(np.c_[ring[:,1:3],np.ones(10)],ring[:,12:16],rcond=None)[0]
            rad=np.arange(8)*np.pi/4
            ring[:8,1:3]=np.c_[5*np.sin(rad),5-5*np.cos(rad)]
            ring[:8,12:16]=np.c_[ring[:8,1:3],np.ones(8)]@transform
        for offset in range(6):
            f[first+offset,:3]=[start,start+offset+2,start+offset+1]
            f[first+8+offset,:3]=[start+10,start+11+offset,start+12+offset]
        for j in range(9):
            rad=j*np.pi/4
            for side in range(2):
                k=start+20+2*j+side
                v[k]=v[start+20+(2*side if j==0 else side)]
                v[k,1:3]=[5*np.sin(rad),5-5*np.cos(rad)]
                normal=rad+(np.pi/8 if j==0 else -np.pi/8 if j==8 else 0)
                v[k,3:6]=[0,np.sin(normal),-np.cos(normal)]
                v[k,12:16]=(1-j/8)*v[start+20+side,12:16]+j/8*v[start+40+side,12:16]
            if j<8:
                a=start+20+2*j
                f[first+16+2*j:first+18+2*j,:3]=[(a,a+2,a+1),(a+2,a+3,a+1)]
        keep[first+6:first+8]=False
        keep[first+14:first+16]=False
        keep[first+32:first+36]=False
    mesh.update(vertices=v.tolist(),triangles=f.tolist())
    prune(mesh,keep)


def build(old,out):
    models=json.loads((old/"models.json").read_text())
    for i,model in enumerate(models):
        m=model["meshes"][0]
        if i==4:
            wheels(m)
        else:
            f=np.array(m["triangles"])[:,:3]
            hits=np.load(out/f"hits{i}.npy")
            # Remove only back and buried faces whose removal actually
            # releases vertices. Keep the original lattice panels whole.
            keep=(hits>0)|np.isin(f,np.unique(f[hits>0])).all(1)
            # Even below the normal camera arc the doorway must have
            # inward-facing lintel and ceiling surfaces.
            if i in (0,1):keep[122:130]=True
            if i==0:
                keep[230:232]=True
                keep[282:284]=keep[292:294]=keep[738:740]=True
            if i==1:
                keep[298:300]=keep[308:310]=True
            if i==3:
                # One continuous flared dye bath below the rolled rim.
                # Connect the foot directly to the outer lip.
                ids=np.r_[42,43,46:59:2]
                rim=np.r_[61,60,62:69] + 9
                assert len(ids)==len(rim)==9
                for j in range(8):
                    a,b,c,d=ids[j],ids[j+1],rim[j+1],rim[j]
                    m['triangles'][28+2*j:30+2*j]=[[int(a),int(b),int(c),0],[int(a),int(c),int(d),0]]
                keep[44:76]=False
            if i==5:
                # Two long joists and a spare ridge cap on the deck.
                keep[24:90]=False
                keep[100:]=False
                keep[98:100]=True
            prune(m,keep)
        print(model["asset_id"],len(m["vertices"]))
    (out/"models.json").write_text(json.dumps(models))

if __name__=="__main__":
    build(*map(Path,sys.argv[1:]))

