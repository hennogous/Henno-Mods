"""Build the isolated Standard FGX files and inspect the converter output."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np

tools = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(tools / "art"), str(tools / "art/apothecaries_delivery")]
from models import convert, ex, renderer



def bakery_scaffolds(out):
    """Reuse the Bakery's brown kit frames. Preserve their paint, UVs and hard edges."""
    path=Path("Civ Supply Chains/Geometries/CSC_Level_2_CON+PIL.fgx").resolve()
    files={str(path):{}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/"cache",out)
    raw=json.loads(Path(files[str(path)]["extracted"]).read_text(encoding="utf-8-sig"))
    donor=next(m for m in raw["meshes"] if m["name"]=="Scaffolding")
    from model import rot
    v=np.array([sum((row[k] for k in ("position","normal","tangent","binormal","uv","uv2","uv3")),[])
                for row in donor["vertices"]])
    assert len(v)==588
    # The source contains two complete independent frames. Separate them
    # along the Bakery wall before placing them on the Tailor bearings.
    mask=((v[:,:3]-[-112,-30,0])@rot(60))[:,0]>0
    assert (mask[:269]).all() and not mask[269:].any()
    assert not np.ptp(mask[np.asarray(donor["triangles"])[:,:3]].astype(int),axis=1).any()
    revised=any((folder/'site.json').exists() for folder in (out,out.parent))
    angle=15 if revised else -35
    frames=[(mask,-43,.89,34,-32),(~mask,-92,.89,-70,8)] if revised else [(mask,-43,.89,25,-25),(~mask,-92,.89,-60,9)]
    for sel,yaw,scale,x,y in frames:
        q=v[sel,:3]@rot(yaw).T
        q[:,:2]-=(q[:,:2].max(0)+q[:,:2].min(0))/2
        origin=np.array([-160,-37,0])
        print('Scaffold extents',q.min(0)*scale,q.max(0)*scale)
        v[sel,:3]=origin+(q*scale+[x,y,0])@rot(angle).T
        for i in (3,6,9):
            v[sel,i:i+3]=v[sel,i:i+3]@rot(angle+yaw).T
    return dict(name="Scaffolding",materials=[dict(name="Pillage_Construction_01")],
                vertices=v.tolist(),triangles=donor["triangles"])


def main(out):
    directory=out/"Geometries"
    directory.mkdir(exist_ok=True)
    (out/"CN6").mkdir(exist_ok=True)
    files={}
    template=ex.read_xml(Path("Civ Supply Chains/Geometries/CSC_APOTHECARIES_Herbalist.geo"))
    data=json.loads((out/"models.json").read_text())
    if (out/'court.json').exists():
        data.append(json.loads((out/'court.json').read_text()))
    # The two state props have independent Blender masters. Bind them to
    # the shell armature on output and inspect every resulting native group.
    extras={m["asset_id"]:m["meshes"][0] for m in data if m["asset_id"] in ("TailorStock","TailorBreakage")}
    shell=next(m for m in data if m["asset_id"].endswith("_CON+PIL"))
    shell["meshes"].extend(extras.values())
    shell["meshes"].append(bakery_scaffolds(out))
    for model in data:
        n=model["asset_id"]
        if n in extras:continue
        cn=out/"CN6"/(n+".cn6")
        path=directory/(n+".fgx")
        ex.write_cn6(cn,model)
        convert(cn,path)
        geo=ex.geometry(model,template)
        ex.set_text(geo,"m_Description",n)
        ex.write_xml(path.with_suffix(".geo"),geo)
        files[str(path)]={}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/"cache",out)
    native={}
    for model in data:
        n=model["asset_id"]
        source=shell["asset_id"] if n in extras else n
        raw=json.loads(Path(files[str(directory/(source+".fgx"))]["extracted"]).read_text(encoding="utf-8-sig"))
        m=next(mesh for mesh in raw["meshes"] if mesh["name"]==model["meshes"][0]["name"])
        if n.endswith("_CON+PIL"):
            scaffold=next(g for g in raw['meshes'] if g['name']=='Scaffolding')
            (out/'scaffold.json').write_text(json.dumps(scaffold))
        native[n]=m
        vs=m["vertices"]
        print(n,len(vs),len(m["triangles"]))
        assert len(vs)==len(model["meshes"][0]["vertices"])
        for layer in ("uv","uv2","uv3"):
            uv=np.array([v[layer] for v in vs])
            if layer!="uv3" and model['kind']!='decal':
                uv=(uv-[.5,0])*2
            assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
            if layer!="uv3":
                a,b,c=uv[np.asarray(m['triangles'])[:,:3]].transpose(1,0,2)
                assert abs(np.linalg.det(np.stack([b-a,c-a],1))).min()>1e-10
    (out/"native.json").write_text(json.dumps(native))


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
