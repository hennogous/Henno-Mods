"""Translate the existing Workshop and its FX as one unit. Leave road traffic in place."""
from pathlib import Path
import json
import sys
from copy import deepcopy
import numpy as np
from native import ex
from workshop import A,rot

MOD=Path("Civ Supply Chains").resolve()
ORIGIN=np.array(json.loads(Path(__file__).with_name("profile.json").read_text())["origin"])


def bind_terrace(hero,service):
    models=hero.find("m_GeometrySet/m_ModelInstances")
    groups=next(m for m in models if m.find("m_GeoName").get("text")==A).find("m_GroupStates")
    for row in list(groups):
        if row.find("m_MeshName").get("text") in ("TerraceDyes","TerraceSails"):
            groups.remove(row)
    body=[row for row in groups if row.find("m_MeshName").get("text")==A+"_Mesh"]
    assert len(body)==5
    for mesh in ("TerraceDyes","TerraceSails"):
        canvas=mesh=="TerraceSails"
        for item in body:
            row=deepcopy(item)
            row.find("m_MeshName").set("text",mesh)
            fields={v.find("m_ParamName").get("text"):v for v in row.find("m_Values/m_Values")}
            if canvas:
                fields["Material"].find("m_ObjectName").set("text","CSC_ALL_Props_01")
            fields["EmissiveEnabled"].find("m_bValue").text="false"
            if canvas!=service:
                fields["Visible"].find("m_bValue").text="false"
            groups.append(row)


def stage(w,alt):
    import shutil
    for target,suffix in [(w,""),(alt,"_2")]:
        name=A+suffix+".ast"
        hero=ex.read_xml(MOD/"Assets"/name)
        pts=hero.find(ex.POINTS)
        chimney=next(p for p in pts if p.find("m_Name").get("text")=="CSC_Chimney")
        assert any(t.get("text")=="FXm_Chimney_Smoke_Sml_01" for t in hero.iter("m_FXName"))
        # Derive the delta from the saved flue for idempotent migrations.
        delta=ORIGIN+rot(48)@[29,12,92]-np.array([10*float(c.text) for c in chimney.find("m_position")])
        assert abs(delta[2])<.001
        for p in pts:
            if p.find("m_Name").get("text")=="Dockmaster":continue
            for field,amount in zip(p.find("m_position"),delta):
                field.text=f"{float(field.text)+amount/10:.8f}"
        chimney.find("m_scale").text="0.80"
        bind_terrace(hero,bool(suffix))
        ex.write_xml(target/"Assets"/name,hero)
        if suffix:shutil.copy2(w/"Assets"/(A+".ast"),target/"Assets")
        for stem in [A,A+"_CON+PIL"]:
            for ext in (".geo",".fgx"):
                shutil.copy2(w/"round/Geometries"/(stem+ext),target/"Geometries")
        for f in ("models.json","native.json"):
            shutil.copy2(w/"round"/f,target)
    shutil.copy2(w/"placements.json",alt)


if __name__=="__main__":
    stage(*map(Path,sys.argv[1:]))
