from pathlib import Path
import numpy as np
from PIL import Image
import sys,json
from workshop import rot

def road_edges(w):
    d=json.loads((w/'context/bases.json').read_text(encoding="utf-8-sig"))
    a=d['assets'][d['roots']['CSC_TAILORS_Classical_Base_02']]
    road=next(m for m in a['models'] if 'Road' in m['id'])
    g=json.loads(Path(d['geometries'][road['geometry']]['extracted']).read_text(encoding='utf-8-sig'))
    for k in road['groups']:
        if not k['mesh'].startswith("CSC_Road"):continue
        m=next(m for m in g["meshes"] if m["name"]==k["mesh"])
        v=np.array([i['position'][:2] for i in m["vertices"]])
        uv=np.array([i['uv'] for i in m["vertices"]])
        tex=np.asarray(Image.open(d['materials'][k['material']]['textures']['BaseColor']['source']).convert("RGBA"))[:,:,3]
        for t in m['triangles']:
            p=v[t[:3]]
            if p[:,0].min()>80 or p[:,0].max()<-75 or p[:,1].min()>-120 or p[:,1].max()<-270:continue
            u=uv[t[:3]]
            yield k['mesh'],p,u,tex

def measure(w):
    from scipy.ndimage import map_coordinates
    from scipy.spatial import cKDTree
    # Sample the 50 percent alpha edge of the road, excluding yard wear
    # and transparent decal margins. Include both era layers at the junction.
    previous=np.array([25.628,-142,0])
    current=np.array(json.loads(Path(__file__).with_name("profile.json").read_text())["origin"])
    all_points=[]
    names=[]
    for name,p,u,tex in road_edges(w):
        lo=np.maximum(p.min(0),[-75,-270]);hi=np.minimum(p.max(0),[80,-120])
        if (hi<=lo).any():continue
        inv=np.linalg.inv(p[1:]-p[0])
        x=np.arange(lo[0],hi[0],.12)
        y=np.arange(lo[1],hi[1],.12)
        xy=np.stack(np.meshgrid(x,y),2)
        c=(xy-p[0])@inv
        coords=u[0]+c@(u[1:]-u[0])
        alpha=map_coordinates(tex,(coords[:,:,::-1]*tex.shape-.5).transpose(2,0,1),order=1,output=float)
        alpha[(c.min(2)<0)|(c.sum(2)>1)]=0
        for axis in (0,1):
            values=np.moveaxis(alpha,axis,0)
            q=np.moveaxis(xy,axis,0)
            i,j=np.where(np.diff(values>=127.5,axis=0))
            edge=q[i,j]+(q[i+1,j]-q[i,j])*((127.5-values[i,j])/(values[i+1,j]-values[i,j]))[:,None]
            all_points.extend(edge)
            names.extend([name]*len(edge))
    tree=cKDTree(all_points)
    def gap(q):
        distance,i=tree.query(q)
        return dict(corner=q.tolist(),road=names[i],point=all_points[i].tolist(),gap=distance)
    def frontage(origin):
        return {key:gap((origin+rot(48)@point)[:2]) for key,point in
                {"stair":[-38,28.45,0],"door":[-38,-8,0],"corner":[-38,-33,0]}.items()}
    return dict(before=frontage(previous),after=frontage(current),shift=(current-previous).tolist())

if __name__=="__main__":
    w=Path(sys.argv[1])
    result=measure(w)
    (w/"road.json").write_text(json.dumps(result,indent=2))
    print(result)
