"""Preserve the CSC sail stack, with the upper roll's shading following its own faces."""
from pathlib import Path
from types import SimpleNamespace
import sys
import json
import numpy as np
from native import renderer, convert, ex

MOD=Path("Civ Supply Chains").resolve()
STACK="CSC_TAILORS_SailRollStack"
NAME=STACK+"_Cart"


def build(out):
    # Only the corrected cart stack ships. Keep the pre-correction normals
    # with the authoring tools so repeated rebuilds use the same donor.
    source=Path(__file__).resolve().parents[1]/"inputs"/(STACK+".fgx")
    files={str(source):{}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/"cache",out)
    mesh=json.loads(Path(next(iter(files.values()))["extracted"]).read_text(encoding="utf-8-sig"))["meshes"][0]
    v=np.array([sum((row[k] for k in ("position","normal","tangent","binormal","uv","uv2","uv3")),[])
                for row in mesh["vertices"]])
    assert len(v)==180
    f=np.array(mesh["triangles"])[:,:3]
    tri=v[f]
    edges=tri[:,1:]-tri[:,:1]
    normal=np.cross(edges[:,0,:3],edges[:,1,:3])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    basis=np.linalg.solve(edges[:,:,12:14],edges[:,:,:3])
    # The donor repeats roll one normals on roll three, darkening the
    # outside of the bundle. Smooth the cloth, keep end caps separate.
    for i in range(120,180):
        adjacent=(f==i).any(1)
        share=np.linalg.norm(v[f,:3]-v[i,:3],axis=2).min(1)<.001
        match=share&((normal@normal[adjacent].T).max(1)>.38)
        n=normal[match].mean(0)
        n/=np.linalg.norm(n)
        t,b=basis[adjacent].mean(0)
        t-=n*(t@n)
        t/=np.linalg.norm(t)
        side=np.cross(n,t)
        v[i,3:12]=np.r_[n,t,side*np.sign(-b@side)]
    assert np.all((normal*v[f,3:6].mean(1)).sum(1)>0)
    data=dict(asset_id=NAME,kind="model",meshes=[dict(name=mesh["name"],vertices=v.tolist(),
              materials=[dict(name="CSC_TAILORS_SailRoll")],triangles=mesh["triangles"])])
    (out/"CN6").mkdir(exist_ok=True)
    path=out/"CN6"/(NAME+".cn6")
    ex.write_cn6(path,data)
    convert(path,out/"Geometries"/(NAME+".fgx"))
    geo=ex.geometry(data,ex.read_xml(MOD/"Geometries/CSC_APOTHECARIES_Herbalist.geo"))
    ex.set_text(geo,"m_Description",NAME)
    ex.write_xml(out/"Geometries"/(NAME+".geo"),geo)


if __name__=="__main__":
    build(Path(sys.argv[1]))
