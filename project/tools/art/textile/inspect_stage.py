"""Read the staged Standard AST and its DDS bindings through the project resolver."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image

tools=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(tools/"art"),str(tools/"blender/csc_model/references")]
from native import ReferenceAssembly, ae
import audit_hero as audit
from csc_model import texture_check


def inspect(out):
    resolver=ae.Resolver(Path("Civ Supply Chains").resolve(),ae.DEFAULT_SDK)
    for folder in ("Assets","Geometries","Textures","Materials"):
        for path in (out/folder).iterdir():
            resolver.index[path.name.casefold()]={path}
    stem="CSC_TAILORS_Textile_Workshop"
    service=(out/"Assets"/(stem+"_2.ast")).exists()
    report={}
    for state in ("Worked","Construction","Pillaged","Unbuilt","Unworked"):
        study=ReferenceAssembly(resolver,state)
        key=study.asset(out/"Assets"/(stem+("_2" if service else "")+".ast"))
        study.filter_attachments(None)
        study.anchors()
        if state in ("Worked","Construction","Pillaged"):
            ae.prepare_geometry(study,out/"cache",out)
            job=dict(root=key, state=state,resource=None,output=str(out),
                     assets=study.assets,geometries=study.geometries,materials=study.materials,
                     warnings=study.warnings,inputs=dict(resolver.inputs))
            (out/f"job-{state}.json").write_text(json.dumps(job))
        visible=[]
        def visit(path):
            asset=study.assets[path]
            for m in asset["models"]:
                if m["groups"]:
                    visible.append(m["id"])
            for p in asset["attachments"]:
                visit(p["asset"])
        visit(key)
        # Check the restored finished-cloth rack separately from the dye rail.
        rack=stem+"_SailRack" if service else "CSC_TAILORS_Rugs"
        assert sum(a["id"]==rack for a in study.assets.values())==1
        rack_model="CSC_TAILORS_SailRack" if service else "WON_Great_Zimbabwe_RugsF"
        assert visible.count(rack_model)==int(state=="Worked"),(state,visible)
        assert visible.count("CSC_ALL_Basket.001")==2*int(state=="Worked"),state
        assert visible.count("CSC_ALL_Barrel_Classical_Worked")==int(state=="Worked"),(state,visible)
        if service:
            for item in (stem+"_Cart","CSC_TAILORS_SailRollStack_Cart"):
                assert visible.count(item)==int(state=="Worked"),(state,item,visible)
        print(state,visible)
        report[state]=dict(visible=visible,warnings=study.warnings)
        if state=="Worked":
            assert stem in visible and stem+"_Loom" in visible and stem+"_Rack" in visible
        elif state in ("Construction","Pillaged"):
            assert stem+"_CON+PIL" in visible and stem not in visible
            assert not any(n in visible for n in (stem+"_Loom",stem+"_Rack"))
        elif state=="Unbuilt":
            # The shared terrain cards remain in every state, as in their
            # own ASTs. No structure, effects mesh or yard stock may remain.
            assert sorted(visible)==["CSC_ALL_Organic_Patch_M"]+["CSC_ALL_Organic_Patch_S"]*4
    (out/"states.json").write_text(json.dumps(report,indent=2))
    names=["CSC_Atlas_"+slot+"_TAILORS" for slot in ("B","N","G","M","AO2")]+["CSC_Quarter_Windows_E"]
    for name in names:
        assert str(out/"Textures"/(name+".dds")) in resolver.inputs,name
    if service: names[0]+="_2"
    profile=json.loads((out/"maps/regions.json").read_text())
    inputs=[]
    for slot,name in zip(("B","N","G","M","AO2","E"),names):
        raw=(out/"Textures"/(name+".dds")).read_bytes()
        n=512 if slot=="E" else 1024
        channels=raw[88]//8
        data=np.frombuffer(raw,"uint8",n*n*channels,128).reshape(n,n,channels)
        if slot=="E":
            light=data[:,:,:3]
            source=np.asarray(Image.open(out/"maps/E.png"))
            assert np.array_equal(light[128:256,:128],source[128:256,:128])
            continue
        cell=data[:512,:512]
        cell=cell[:,:,0] if channels==1 else cell[:,:,:3]
        src=np.asarray(Image.open(out/"maps"/(("AO" if slot=="AO2" else slot)+".png")))
        assert np.array_equal(cell,src),name
        if slot in ("B","N","G"):
            dest=out/"maps"/(slot+"_dds.png")
            Image.fromarray(cell).save(dest)
            inputs.append((dest,slot,profile))
        if slot=="AO2":
            ao=data[:,:,0]
    texture_check.check(inputs,out/"dds-check.json")
    meshes=json.loads((out/"native.json").read_text())
    spec=json.loads(Path(__file__).with_name("profile.json").read_text())
    worked=audit.Surface(meshes[stem],spec)
    shell=audit.Surface(meshes[stem+"_CON+PIL"],spec)
    probes={"rear window":[[44,166],[24,166],[10,166]]}
    issues=list(audit.spill_issues(worked,probes,audit.inside(worked.uv3,spec["light_rect"])))
    issues.extend(audit.falloff_issues(light,probes))
    issues.extend(audit.state_ao_issues({"Worked":meshes[stem],"Shell":meshes[stem+"_CON+PIL"]},ao,spec["atlas_rect"]))
    smoke=np.array([7,-6,48])@shell.rotation.T+shell.origin
    issues.extend(audit.smoke_issues(shell,smoke))
    for n,m in meshes.items():
        uv=np.array([v["uv3"] for v in m["vertices"]])
        if n!=stem:
            assert not audit.inside(uv,spec["light_rect"]).any()
    print("DDS, light and smoke findings",issues)
    assert not issues


if __name__=="__main__":
    inspect(Path(sys.argv[1]).resolve())

