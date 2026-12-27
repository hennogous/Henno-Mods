"""Create an isolated Standard overlay. Never modify the kit or another atlas cell."""
from pathlib import Path
import sys
import json
import hashlib
from math import radians
from copy import deepcopy

import numpy as np
from PIL import Image

from workshop import A, ROOT, ANGLE, COTTON, rot
from native import ex

MOD=Path("Civ Supply Chains").resolve()
SHELL=A+"_CON+PIL"
PAINT=A+"_Paint"
RUGS="CSC_TAILORS_Rugs"


def attach_cloth_rack(pts,kit):
    """Keep the saved AE pose, terrain pivot, package and culling settings."""
    def racks(parent):
        return [p for p in parent if p.find(f".//m_EntryName[@text='{RUGS}']") is not None]
    original=racks(kit)
    if len(original)!=1 or racks(pts):
        raise ValueError("Check existing cloth rack instances before seeding the Standard assembly")
    pts.append(deepcopy(original[0]))


def world(p):
    return ROOT+rot(ANGLE)@p


def workshop_promoted():
    # The archived kit can be removed from the mod. Its replacement binds
    # the dedicated shell, which the original shared kit never used.
    ast=ex.read_xml(MOD/"Assets"/(A+".ast"))
    return any(g.get("text")==SHELL for g in ast.iter("m_GeoName"))


def patch(out, key, src, dest):
    # All donors use the 128-byte legacy DDS header with R8 or RGBA8 surfaces.
    donor=MOD/"Textures"/(src+".dds")
    if key=="B" and not workshop_promoted() and donor.with_stem(src+"_old").exists():
        donor=donor.with_stem(src+"_old")
    if key=="E" and (out/"Originals"/donor.name).exists():
        donor=out/"Originals"/donor.name
    raw=bytearray(donor.read_bytes())
    original=bytes(raw)
    channels=raw[88]//8
    width=512 if key=="E" else 1024
    assert raw[:4]==b"DDS " and raw[84:88]==bytes(4) and channels in (1,4)
    img=Image.open(out/"maps"/(key+".png"))
    if key=="E":
        img=img.crop((0,128,128,256))
        assert not np.frombuffer(original,dtype="uint8",count=512*512*4,offset=128).reshape(512,512,4)[128:256,:128,:3].any()
    level=width
    offset=128
    previous=None
    while level:
        size=level*level*channels
        region=np.frombuffer(raw,"uint8",size,offset).reshape(level,level,channels)
        old=np.frombuffer(original,"uint8",size,offset).reshape(region.shape)
        extent=level//(4 if key=="E" else 2)
        if extent:
            y=extent if key=="E" else 0
            sl=np.s_[y:y+extent,:extent]
            new=img.resize((extent,extent),Image.Resampling.LANCZOS)
            region[sl]=np.array(new.convert("RGBA" if channels==4 else "L")).reshape(extent,extent,channels)
            mask=np.ones((level,level),bool)
            mask[sl]=False
            assert np.array_equal(old[mask],region[mask])
        else:
            region[:]=np.rint(previous.reshape(level,2,level,2,channels).mean((1,3)))
        offset+=size
        previous=region
        level//=2
    assert offset==len(raw)
    (out/"Textures"/(dest+".dds")).write_bytes(raw)
    descriptor=ex.read_xml(MOD/"Textures"/(src+".tex"))
    for t in descriptor.iter():
        if "text" in t.attrib:
            t.set("text",t.get("text").replace(src,dest))
    ex.set_text(descriptor,"m_SourceFilePath",dest+".dds")
    ex.write_xml(out/"Textures"/(dest+".tex"),descriptor)


def point(ref, label, owner, pos, yaw=0, scale=1, asset=None):
    item=deepcopy(ref)
    for k,v in zip("xyz",pos):
        item.find("m_position/"+k).text=f"{v/10:.8f}"
    item.find("m_orientation/z").text=f"{-radians(yaw):.8f}"
    item.find("m_scale").text=str(scale)
    for k in ("m_ModelInstanceName","m_BoneName"):
        ex.set_text(item,k,owner)
    ex.set_text(item,"m_Name",label)
    if asset:
        item.find(".//m_EntryName").set("text",asset)
    return item


def stage(out):
    assert not out.is_relative_to(MOD)
    for folder in ("Textures","Materials","Assets","Originals"):
        (out/folder).mkdir(exist_ok=True)
    kit=[MOD/"Assets"/(A+".ast"),MOD/"Assets"/(A+"_2.ast")]
    kit.extend(MOD/"Geometries"/(A+suffix+ext) for suffix in ("","_PIL_Decals") for ext in (".geo",".fgx"))
    kit.extend(MOD/"Textures"/("CSC_Atlas_B_TAILORS"+suffix+".dds") for suffix in ("","_2"))
    hashes={}
    promoted=workshop_promoted()
    for path in kit:
        copy=out/"Originals"/(path.stem+"_old"+path.suffix)
        # A re-export after promotion uses the frozen pre-swap AE bindings.
        data=(copy if promoted else path).read_bytes()
        if not copy.exists():
            copy.write_bytes(data)
        assert copy.read_bytes()==data, "Source changed since snapshot"
        hashes[path.name]=hashlib.sha256(data).hexdigest()
    (out/"Originals/sha256.json").write_text(json.dumps(hashes,indent=2))
    for k in ("B","N","G","M","AO","E"):
        if k=="E":
            src=dest="CSC_Quarter_Windows_E"
        else:
            slot="AO2" if k=="AO" else k
            dest="CSC_Atlas_"+slot+"_TAILORS"
            src=dest if k=="B" else "CSC_Atlas_"+slot
        patch(out,k,src,dest)
    material=ex.read_xml(MOD/"Materials/CSC_APOTHECARIES_Herbalist_Paint.mtl")
    ex.set_text(material,"m_Name",PAINT)
    for e in material.iter("m_ObjectName"):
        e.set("text",e.get("text").replace("_APOTHECARIES","_TAILORS"))
    ex.write_xml(out/"Materials"/(PAINT+".mtl"),material)
    data={m["asset_id"]:m for m in json.loads((out/"models.json").read_text())}
    master=ex.read_xml(MOD/"Assets/CSC_APOTHECARIES_Apothecary.ast")
    refs=list(master.find(ex.POINTS))
    kitrefs=list(ex.read_xml(out/"Originals"/(A+"_old.ast")).find(ex.POINTS))
    def save(r,n):
        ex.set_text(r,"m_Name",n)
        ex.set_text(r,"m_Description","Textile Workshop")
        ex.write_xml(out/"Assets"/(n+".ast"),r)
    pts=master.find(ex.POINTS)
    pts.clear()
    pts.append(point(refs[0],"CSC_Chimney",A,world([-29,9,97.3])))
    pts.append(point(refs[2],"newAttachmentPoint_1",SHELL,world([-20,-6,42])))
    for label,x,y,ang,scale in [("Hall",-44,-1,89.465,1.16),("South",3,-29.5,-.535,1.39),
                                  ("Portico",-8,-58.25,89.465,.78),("Canopy",18,-84,-.535,.70)]:
        pts.append(point(refs[3],"Debris_"+label,SHELL,world([x,y,.15]),ang+ANGLE,scale))
    worked=["Worked","Unworked"]
    for n,p in json.loads((out/"placements.json").read_text()).items():
        r=ex.read_xml(MOD/"Assets/CSC_APOTHECARIES_Apothecary_Bench.ast")
        r.find(ex.POINTS).clear()
        # Follow the tilted loom across its foot and the vat beside the rack.
        x,y,yaw,scale=((2.5,.75,89.465,.41) if n.endswith("_Loom") else (-.144,-3.159,-21.573,.48))
        r.find(ex.POINTS).append(point(refs[3],"Debris_"+n.split("_")[-1],n,[x,y,.19],yaw,scale))
        r.find(ex.MODELS).clear()
        r.find(ex.MODELS).append(ex.model_instance(data[n],{"Surface":PAINT},worked))
        save(r,n)
        pts.append(point(refs[7],"CSC_Attach_"+n,A,p[:3],p[3],1,n))
    for i,(ref,x,y,z,yaw,scale) in enumerate([
        (10,-46,10,0,-11,.82),(9,-25,-57,0,73,.49),(10,23,-42,0,0,.88),
        (4,21,-55,-.35,-7,.8),(4,14,17,-.35,0,.75),(10,27,17,0,0,.79)]):
        pts.append(point(kitrefs[ref],"Yard_"+str(i),A,world([x,y,z]),yaw+ANGLE,scale))
    attach_cloth_rack(pts,kitrefs)
    base=ex.read_xml(MOD/"Assets/CSC_TAILORS_Classical_Base_02.ast")
    basket=next(p for p in base.find(ex.POINTS)
                if p.find(".//m_EntryName[@text='CSC_TAILORS_Basket']") is not None)
    basket.find(".//m_Value[@text='OPTIONAL']").set("text","PERMANENT")
    for i,(x,y,scale,yaw) in enumerate(COTTON,1):
        pts.append(point(basket,f"Cotton_{i}",A,world([x,y,0]),ANGLE+yaw,scale))
    for label,size,x,y,ang,scale in [("Threshold","S",-43,-9,10,.72),
                                     ("Weaving","M",-14,-55,23,.68),
                                     ("Tenter","S",-2,-88,-14,.70)]:
        pts.append(point(refs[7],"Wear_"+label,A,world([x,y,.11]),ANGLE+ang,
                         scale,"CSC_ALL_Organic_Patch_"+size))
    for name,x,y,scale in [("Hall",-53.2,12,.79),("Shelter",-19,-56,.8)]:
        pts.append(point(refs[1],"Scaffold_"+name,A,world([x,y,0]),ANGLE,scale,"PROP_Scaffold_A"))
    models=master.find(ex.MODELS)
    models.clear()
    models.append(ex.model_instance(data[A],{"Surface":PAINT},worked))
    data[SHELL]["meshes"][0]["materials"][0]["state_parameters"]={"Pillaged":{"BurnMaterial":"DefaultBurnMaterial"}}
    models.append(ex.model_instance(data[SHELL],{"Surface":PAINT},["Construction","Pillaged"]))
    save(master,A)


if __name__=="__main__":
    stage(Path(sys.argv[1]).resolve())
