"""Build the isolated Standard FGX files and inspect the converter output."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np

tools = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(tools / "art"), str(tools / "art/apothecaries_delivery")]
from models import convert, ex, renderer
from audit_hero import Surface, sightline_issues, portal_issues


def bakery_scaffolds(out,angle=48):
    """Reuse the Bakery's brown kit frames. Preserve their paint, UVs and hard edges."""
    path=Path("Civ Supply Chains/Geometries/CSC_Level_2_CON+PIL.fgx").resolve()
    files={str(path):{}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/"cache",out)
    raw=json.loads(Path(files[str(path)]["extracted"]).read_text(encoding="utf-8-sig"))
    donor=next(m for m in raw["meshes"] if m["name"]=="Scaffolding")
    from workshop import rot
    v=np.array([sum((row[k] for k in ("position","normal","tangent","binormal","uv","uv2","uv3")),[])
                for row in donor["vertices"]])
    assert len(v)==588
    # The source contains two complete independent frames. Separate them
    # along the Bakery wall before placing them on the Workshop bearings.
    mask=((v[:,:3]-[-112,-30,0])@rot(60))[:,0]>0
    assert (mask[:269]).all() and not mask[269:].any()
    assert not np.ptp(mask[np.asarray(donor["triangles"])[:,:3]].astype(int),axis=1).any()
    for sel,yaw,scale,x,y in [(mask,-43,.89,-15,-54),(~mask,-92,.89,-51.8,16.3)]:
        q=v[sel,:3]@rot(yaw).T
        q[:,:2]-=(q[:,:2].max(0)+q[:,:2].min(0))/2
        origin=json.loads(Path(__file__).with_name('profile.json').read_text())['origin']
        v[sel,:3]=origin+(q*scale+[x,y,0])@rot(angle).T
        for i in (3,6,9):
            v[sel,i:i+3]=v[sel,i:i+3]@rot(angle+yaw).T
    return dict(name="Scaffolding",materials=[dict(name="Pillage_Construction_01")],
                vertices=v.tolist(),triangles=donor["triangles"])


def terrace_variants(model):
    """Keep the seven editable masters. Select just one set of folds in each AST."""
    hall,=model["meshes"]
    v=np.asarray(hall["vertices"])
    faces=np.asarray(hall["triangles"])
    # Identify the five dyed strips by their own painted islands. Blender
    # can reorder vertices on import, so never rely on a vertex range.
    drying=(v[:,2]>37)&(v[:,12]>.28)&(v[:,12]<.37)&(v[:,13]>.35)&(v[:,13]<.39)
    assert drying.sum()==80 and not np.ptp(drying[faces[:,:3]].astype(int),axis=1).any()
    def part(name,mask,points):
        triangles=faces[mask[faces[:,0]]].copy()
        triangles[:,:3]=(mask.cumsum()-1)[triangles[:,:3]]
        return dict(hall,name=name,vertices=points[mask].tolist(),triangles=triangles.tolist())
    sails=v.copy()
    # CSC_ALL_Props_01, same unbordered canvas as CSC_TAILORS_SailRack.
    # Use one positive scale in both axes so the fold tangent frames survive.
    for i in range(5):
        select=drying & (abs(v[:,12]-(.29375+i*.01719))<.007)
        assert select.sum()==16
        uv=v[select,12:14]
        sails[select,12:14]=(uv-(uv.min(0)+uv.max(0))/2)*3.95+[.28+.006*(i%3),.313]
    assert ((sails[drying,12:14]>.257)&(sails[drying,12:14]<.369)).all()
    # The prop atlas has a neutral AO margin below the shared islands.
    # Retain island separation without projecting the Workshop AO onto it.
    sails[drying,14:16]=v[drying,14:16]*.25+[.03,.82]
    model["meshes"]=[part(hall["name"],~drying,v),part("TerraceDyes",drying,v),
                     part("TerraceSails",drying,sails)]


def main(out):
    directory=out/"Geometries"
    directory.mkdir(exist_ok=True)
    (out/"CN6").mkdir(exist_ok=True)
    files={}
    template=ex.read_xml(Path("Civ Supply Chains/Geometries/CSC_APOTHECARIES_Herbalist.geo"))
    data=json.loads((out/"models.json").read_text())
    if "--single" not in sys.argv:
        terrace_variants(next(m for m in data if m["asset_id"].endswith("_Workshop")))
    # The two state props have independent Blender masters. Bind them to
    # the shell armature on output and inspect every resulting native group.
    extras={m["asset_id"]:m["meshes"][0] for m in data if m["asset_id"] in ("WorkshopStock","WorkshopBreakage")}
    shell=next(m for m in data if m["asset_id"].endswith("_CON+PIL"))
    shell["meshes"].extend(extras.values())
    spec=json.loads(Path(__file__).with_name("profile.json").read_text())
    if (out/'placement.json').exists():
        spec.update(json.loads((out/'placement.json').read_text()))
    shell["meshes"].append(bakery_scaffolds(out,spec['yaw']))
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
    errors=[]
    for model in data:
        n=model["asset_id"]
        source=shell["asset_id"] if n in extras else n
        raw=json.loads(Path(files[str(directory/(source+".fgx"))]["extracted"]).read_text(encoding="utf-8-sig"))
        m=next(mesh for mesh in raw["meshes"] if mesh["name"]==model["meshes"][0]["name"])
        if n.endswith("_Workshop") and len(model["meshes"])==3:
            parts={p["name"]:p for p in raw["meshes"]}
            dyes,sails=[parts[key] for key in ("TerraceDyes","TerraceSails")]
            assert len(dyes["vertices"])==len(sails["vertices"])==80
            assert dyes["triangles"]==sails["triangles"]
            for key in ("position","normal","tangent","binormal","uv3"):
                assert all(np.allclose(a[key],b[key]) for a,b in zip(dyes["vertices"],sails["vertices"]))
            (out/"sails.json").write_text(json.dumps(sails))
            # Retain the combined Standard surface for the UV and AO checks.
            count=len(m["vertices"])
            m=dict(m,vertices=m["vertices"]+dyes["vertices"],
                   triangles=m["triangles"]+[[a+count,b+count,c+count,*rest]
                                              for a,b,c,*rest in dyes["triangles"]])
        native[n]=m
        vs=m["vertices"]
        print(n,len(vs),len(m["triangles"]))
        assert len(vs)==len(model["meshes"][0]["vertices"])+(80 if n.endswith("_Workshop") and len(model["meshes"])==3 else 0)
        for layer in ("uv","uv2","uv3"):
            uv=np.array([v[layer] for v in vs])
            limit=1 if layer=="uv3" else .5
            assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=limit
        if n.endswith(("Workshop","_CON+PIL")):
            obj=Surface(m,spec)
            assert obj.area.min()>1e-6
            errors.extend(portal_issues(obj,spec,n))
            errors.extend(sightline_issues(obj,spec["sightlines"]["both"],n))
            for key,point in spec["surfaces"].items():
                if not len(obj.near(point[0],.2)):
                    errors.append(n+" missing "+key)
    (out/"native.json").write_text(json.dumps(native))
    (out/"probes.json").write_text(json.dumps(errors))
    if errors:
        raise ValueError(errors)
    print("Both native structures passed the inward-facing and foundation probes.")


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())

