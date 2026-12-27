"""Stage the selected inset terrace against the saved AE placements."""
from pathlib import Path
import math
import shutil
import sys
import json
from PIL import Image
from stage import MOD, PAINT, A, ex, patch, world, rot, point
from companions import editable
from csc_model import texture_check

SAIL=A+"_SailRack"
CART=A+"_Cart"
RUGS="CSC_TAILORS_Rugs"


def worked_only(root):
    for group in root.findall(".//m_GroupStates/Element"):
        if group.find("m_StateName").get("text")!="Worked":
            group.find(".//m_ParamName[@text='Visible']/../m_bValue").text="false"


def service_assets(target):
    # Retain the Workshop rack's saved feet and its occupied-lot visibility.
    rack=ex.read_xml(MOD/"Assets"/(SAIL+".ast"))
    ex.set_text(rack,"m_Name",SAIL)
    worked_only(rack)
    ex.write_xml(target/(SAIL+".ast"),rack)
    # Both Worked models now use the cart pivot. The native roll stack
    # already includes its offset and scale, so never attach it a second time.
    shutil.copy2(MOD/"Assets"/(CART+".ast"),target)
    for extension in (".geo", ".fgx"):
        shutil.copy2(MOD/"Geometries"/("CSC_TAILORS_SailRollStack_Cart"+extension),
                     target.parent/"Geometries")


def assembly(out,service):
    name=A+("_2" if service else "")+".ast"
    root=ex.read_xml(MOD/"Assets"/name)
    moves={"CSC_Chimney":(29,12,92),"newAttachmentPoint_1":(7,-6,48),
           "Yard_0":(8,-40,0),"Cotton_1":(11,-66.8,0),"Cotton_2":(-32,-51.8,0),
           "Yard_1":[-12,-60,0]+rot(20)@[-18,-1,0],
           "CSC_Attach_"+RUGS:(33.67,-100.18,12.1999)}
    pts=root.find(ex.POINTS)
    by_name={p.find("m_Name").get("text"):p for p in pts}
    shifted="Wear_Stair" in by_name
    for p in list(pts):
        key=p.find("m_Name").get("text")
        if key in ("Scaffold_Hall","Scaffold_Shelter","Wear_Stair","Wear_Loading","Receiving_Barrel"):
            pts.remove(p)
            continue
        if key in moves:
            for axis,v in zip("xyz",world(moves.pop(key))+[5,5,0]):
                p.find("m_position/"+axis).text=f"{v/10:.8f}"
        elif key!="Dockmaster" and not shifted:
            for axis in "xy":
                field=p.find("m_position/"+axis)
                field.text=f"{float(field.text)+.5:.8f}"
        if key=="Yard_1":p.find("m_orientation/z").text=f"{-math.radians(141):.8f}"
        if service and key=="CSC_Attach_"+RUGS:p.find(".//m_EntryName").set("text",SAIL)
        if key=="Dockmaster":p.find("m_position/z").text="0.00000000"
    # First barrel just inside the left return. Native max Y 6.483215
    # at .72 scale is tangent to the north reveal at y=12.
    pts.append(point(by_name["Cotton_1"],"Receiving_Barrel",A,
                     world((-28.65,12-.72*6.483215,0))+[5,5,0],48,.72,
                     "CSC_ALL_Barrel_Classical_Worked"))
    for label,local,yaw,scale in [("Stair",(-44.5,22,.11),57,.59),
                                  ("Loading",(-32,-82,.11),100,.75)]:
        pts.append(point(by_name["Wear_Threshold"],"Wear_"+label,A,
                         world(local)+[5,5,0],yaw,scale,"CSC_ALL_Organic_Patch_S"))
    from copy import deepcopy
    groups=next(m for m in root.find(ex.MODELS) if m.find("m_GeoName").get("text")==A+"_CON+PIL").find("m_GroupStates")
    for group in list(groups):
        if group.find("m_MeshName").get("text")!=A+"_Shell":
            if group.find("m_MeshName").get("text") in ("WorkshopStock","WorkshopBreakage","Scaffolding"):
                groups.remove(group)
            continue
        for mesh,state in (("WorkshopStock","Construction"),("WorkshopBreakage","Pillaged")):
            child=deepcopy(group)
            ex.set_text(child,"m_MeshName",mesh)
            shown=child.find("m_StateName").get("text")==state
            child.find(".//m_ParamName[@text='Visible']/../m_bValue").text=str(shown).lower()
            child.find(".//m_ParamName[@text='BurnMaterial']/../m_ObjectName").set("text",
                "DefaultBurnMaterial" if shown and state=="Pillaged" else "")
            groups.append(child)
    bakery=ex.read_xml(MOD/"Assets/CSC_BAKERS_Bakery.ast")
    frames=[g for g in bakery.findall(".//m_GroupStates/Element") if g.find("m_MeshName").get("text")=="Scaffolding"]
    assert len(frames)==5
    for group in frames:
        child=deepcopy(group)
        # The Bakery enables emission on the scaffold. This Workshop
        # only lights the occupied room, never the temporary frames.
        child.find(".//m_ParamName[@text='EmissiveEnabled']/../m_bValue").text="false"
        groups.append(child)
    assert not moves,moves
    ex.write_xml(out/"Assets"/name,root)


def stage(w,alt):
    for target,service in ((w,False),(alt,True)):
        for folder in ("Assets","Materials","Textures","Geometries"):
            (target/folder).mkdir(exist_ok=True)
        for file in ("native.json","models.json"):
            shutil.copy2(w/"round"/file,target)
        for g in (w/"round/Geometries").iterdir():
            if service or g.stem!=CART:shutil.copy2(g,target/"Geometries")
        for stem in ("_Loom","_Rack"):
            shutil.copy2(MOD/"Assets"/(A+stem+".ast"),target/"Assets")
        for ext in (".dds",".tex"):
            shutil.copy2(MOD/"Textures"/("CSC_ALL_E"+ext),target/"Textures")
        for suffix in (["","_2"] if service else [""]):
            shutil.copy2(MOD/"Materials"/(PAINT+suffix+".mtl"),target/"Materials")
        if service:
            shutil.copy2(w/"placements.json",target)
            service_assets(target/"Assets")
            for f in (w/"maps").iterdir():
                if not f.name.startswith("B"):shutil.copy2(f,target/"maps")
            shutil.copy2(w/"Textures/CSC_TAILORS_B.dds",target/"Textures")
            shutil.copy2(w/"Textures/CSC_TAILORS_B.tex",target/"Textures")
            shutil.copy2(w/"Assets"/(A+".ast"),target/"Assets")
            editable(Image.open(target/"maps/B_source.png"),target)
        for k in ("B","N","G","M","AO"):
            base="CSC_TAILORS_Alt_B" if k=="B" and service else "CSC_TAILORS_"+k
            patch(target,k,base,base)
        assembly(target,service)
        profile=json.loads((target/"maps/regions.json").read_text())
        inputs=[(target/"maps"/(s+".png"),s[0],profile) for s in ("B_source","B","N","G")]
        texture_check.check([inputs[1]],target/"base-check.json")
        texture_check.check(inputs,target/"texture-check.json")


if __name__=="__main__":
    stage(*map(Path,sys.argv[1:]))
