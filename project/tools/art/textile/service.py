"""Dockmaster. Derive a separate AE assembly from the staged, saved Standard."""
import json
from pathlib import Path
import shutil
import sys
import numpy as np
from PIL import Image
from stage import MOD, PAINT, A, ex, point, patch
from register_paint import register
from companions import editable
from csc_model import texture_check
from render_ae_asset import DEFAULT_SDK

CART=A+"_Cart"
# The rolls rest across the lip of the box and share the cart terrain pivot.
# The two support edges are at 11.05 above the axle pivot, bottom of cloth at .84.
CART_SCALE=1.24
CART_POS=(34,-252,.59)
CART_YAW=85
ROLL_SCALE=.66
ROLL_POS=(-2.30,.26,11.05-.84*ROLL_SCALE)

def build(source,out):
    assert not out.is_relative_to(MOD) and out!=source
    out.mkdir(exist_ok=True)
    for folder in ("Source","maps","Textures","Materials","Assets","Geometries","context"):
        shutil.copytree(source/folder,out/folder,dirs_exist_ok=True)
    for name in ("models.json","native.json","placements.json","poses3.npz","poses4.npz","poses5.npz","uv-after.json"):
        shutil.copy2(source/name,out/name)
    register(out,True)
    editable(Image.open(out/"maps/B_source.png"),out)
    base="CSC_Atlas_B_TAILORS_2"
    patch(out,"B",base,base)
    profile=json.loads((out/"maps/regions.json").read_text())
    inputs=[(out/"maps"/(s+".png"),s[0],profile) for s in ("B_source","B","N","G")]
    texture_check.check([inputs[1]],out/"base-check.json")
    texture_check.check(inputs,out/"texture-check.json")
    mat=ex.read_xml(source/"Materials"/(PAINT+".mtl"))
    ex.set_text(mat,"m_Name",PAINT+"_2")
    for e in mat.iter("m_ObjectName"):
        if e.get("text")=="CSC_Atlas_B_TAILORS":
            e.set("text",base)
    ex.write_xml(out/"Materials"/(PAINT+"_2.mtl"),mat)
    master=ex.read_xml(source/"Assets"/(A+".ast"))
    ex.set_text(master,"m_Name",A+"_2")
    ex.set_text(master,"m_Description","Textile Workshop, Dockmaster")
    for e in master.iter("m_ObjectName"):
        if e.get("text")==PAINT:e.set("text",PAINT+"_2")
    pts=master.find(ex.POINTS)
    ref=next(p for p in pts if p.find(".//m_EntryName[@text='"+A+"_Loom']") is not None)
    # Use state-only wrappers to suppress the quarry's native ruined wagon
    # and the roll stack's Unbuilt group. Neither source asset is edited.
    cart=ex.read_xml(DEFAULT_SDK/"Civ6/pantry/Assets/IMP_QuarryREDO_Cart.ast")
    models=cart.find(ex.MODELS)
    for m in list(models):
        if m.find("m_GeoName").get("text")!="IMP_QuarryREDO_Cart":models.remove(m)
    assert len(models)==1
    ex.set_text(cart,"m_Name",CART)
    sail=ex.read_xml(MOD/"Assets/CSC_TAILORS_Sail_Roll_Stack.ast")
    ex.set_text(sail,"m_Name",CART+"_Canvas")
    for asset in (cart,sail):
        asset.find(ex.POINTS).clear()
        for state in asset.findall(".//m_GroupStates/Element"):
            if state.find("m_StateName").get("text")!="Worked":
                for item in state.findall(".//m_ParamName[@text='Visible']/.."):
                    item.find("m_bValue").text="false"
    cargo=point(ref,"Sailcloth","IMP_QuarryREDO_Cart",ROLL_POS,0,ROLL_SCALE,CART+"_Canvas")
    cart.find(ex.POINTS).append(cargo)
    ex.write_xml(out/"Assets"/(CART+"_Canvas.ast"),sail)
    ex.write_xml(out/"Assets"/(CART+".ast"),cart)
    pts.append(point(ref,"Dockmaster",A,CART_POS,CART_YAW,CART_SCALE,CART))
    ex.write_xml(out/"Assets"/(A+"_2.ast"),master)
    print("Service cart",CART_POS,CART_SCALE,"canvas",ROLL_POS,ROLL_SCALE)

if __name__=="__main__":
    build(*[Path(p).resolve() for p in sys.argv[1:]])
