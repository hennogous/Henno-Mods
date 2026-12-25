"""Layer Apothecaries 03 onto the saved 02. Only the test ArtDef substitutes the 02 row."""
from copy import deepcopy
import argparse
import math
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET

from models import Q, D, H, src, tools, ex, gate_name, paint, rig, shared_crane, local_crane, box, pivot

sys.path.insert(0,str(tools/"art"))
from audit_quarter_bases import apothecaries_tree_issues, centre_issues, entry, field, models, points, position, text, xml

L = Q+"Storage_L"
base = Q+"Classical_Base_03"
prior = base[:-1]+"2"
pot = "CSC_ALL_Pot_Orange_Worked"
basket = H+"_Basket"


def asset(n):
    return xml(src/"Assets"/(n+".ast"))


def replace(node, names):
    for sub in node.iter():
        value = sub.get("text")
        if value in names:
            sub.set("text",names[value])


def point(ast,p,label,x,y,z,angle,scale=1,bone=None):
    item = deepcopy(p)
    ex.set_text(item,"m_Name",label)
    if bone:
        for key in ["m_BoneName","m_ModelInstanceName"]:
            ex.set_text(item,key,bone)
    for k,v in zip("xyz",[x,y,z]):
        item.find("m_position/"+k).text=f"{v/10:.7f}"
    item.find("m_orientation/z").text=f"{-math.radians(angle):.8f}"
    item.find("m_scale").text=f"{scale:.6f}"
    ast.find(".//m_Points").append(item)
    return item


def large_store():
    # Keep the accepted crane receiving bay, internal staircase, plinth and
    # lean-to. Leave the receiving lane near local x=-57 unobstructed.
    ast=asset("CSC_BAKERS_Storage_L")
    replace(ast,{"CSC_BAKERS_Storage_L":L,"CSC_BAKERS_NE":Q+"NE"})
    # The donor's damaged shell has Tailors mesh group names. Preserve
    # those lookup keys, but bind the same Quarter material in every state.
    for obj in ast.iter("m_ObjectName"):
        if obj.get("text") == "CSC_TAILORS_NE":
            obj.set("text", Q+"NE")
    for p in points(ast):
        if entry(p).startswith("CSC_BAKERS_Flour") or entry(p)=="DIS_Pot":
            ast.find(".//m_Points").remove(p)
        if entry(p)=="DIS_COM_Crate":
            # The sled swings through the back corner before docking, then
            # swings out again past the front crate on its return.
            if text(p)=="newAttachmentPoint_17":
                p.find("m_position/x").text="-2.950000"
                p.find("m_scale").text="0.800000"
            if text(p)=="newAttachmentPoint_5":
                p.find("m_position/x").text="-5.400000"
                p.find("m_position/y").text="3.700000"
    stock=points(asset(Q+"Storage_M"))
    # Crates, terracotta and herbs at the front, between the two rear piers
    # and under the extension. Keep elevated goods parented to the store.
    for ref,tag,x,y,z,angle,scale in [
        (13,"OpenBay",-29.5,-21,11.7,18,.52),
        (11,"FootJar",-32,-36,0,10,.98),
        (5,"SmallJar",7,-36,0,-12,.74),
        (13,"InsideEast",20,-16,.3,32,.74),
        (11,"EastJar",22,-32,0,-8,1.10),
        (5,"BackStock",-46,22,.1,18,1),
        (13,"BackCrate",-54,37,15.2,-90,.63),
        (13,"Shade",-88,-26,.2,-12,.66),
        (5,"StoreJar",8,-21,.1,32,.88),
        (11,"ShadeCrate",-78,-16,14.7,-9,.82),
        (11,"UpperJar",-23,32,41.9,10,1.03),
        (5,"UpperSmall",-8,34,41.9,10,.81)]:
        point(ast,stock[ref],"Apoth_"+tag,x,y,z,angle,scale,"CSC_Storage_L")
    return ast


def cargo_asset():
    ast=asset(basket)
    replace(ast,{basket:box,basket+"_Mesh":box+"_Mesh"})
    return ast


def delivery():
    ast=asset("CSC_TAILORS_Delivery")
    replace(ast,{"CSC_TAILORS_Delivery":D,"CSC_ALL_Delivery":D,"CSC_ALL_Delivery_Rig":rig,
                 "CSC_TAILORS_NE":Q+"NE","CSC_ALL_Textile_Bale":box})
    cargo,donkey=points(ast)
    assert entry(cargo)==box and text(cargo,"m_BoneName")=="Cargo"
    assert entry(donkey)=="CSC_ALL_Delivery_Donkey" and text(donkey,"m_BoneName")=="DonkeyPath"
    assert ast.find(".//m_dsgName").get("text")=="Standard_LandmarkNoRandomOffset"
    cargo.find("m_scale").text="0.660000"
    model,=models(ast)
    groups=model.find("m_GroupStates")
    for g in list(groups):
        if text(g,"m_MeshName")=="CSC_ALL_Delivery_Donkey":
            groups.remove(g)
        else:
            ex.set_text(g,"m_MeshName",text(g,"m_MeshName").replace(shared_crane,local_crane))
    assert len(groups)==45
    for template in list(groups)[:5]:
        g=deepcopy(template)
        ex.set_text(g,"m_MeshName",gate_name)
        ex.set_text(g,"m_GroupName",paint)
        ex.set_text(field(g,"Material"),"m_ObjectName",Q+"NE")
        groups.append(g)
    return ast


def district():
    ast=asset(prior)
    replace(ast,{prior:base})
    # Copy the road's actual mesh bindings as a unit. The six road control
    # attachments and the well are already in the saved base.
    donor=asset("CSC_BAKERS_Classical_Base_03")
    group=ast.find("m_GeometrySet/m_ModelInstances")
    group.remove(models(ast)[1])
    road=next(x for x in models(donor) if text(x,"m_GeoName").endswith("03_Road_Decals"))
    group.append(deepcopy(road))
    old={text(p):p for p in points(ast)}
    pts=ast.find(".//m_Points")
    # Identity follows the saved AE placements. Clear the west yard and the
    # centre lane, including overhead strings that would cut across the load.
    for p in list(pts):
        x,y,_=position(p)
        n=entry(p)
        if (n==Q+"Storage_M" or (-125<y<115 and x<-64) or
            (y>=110 and x<65 and n!="IMP_Farm_Decal_Transition_04") or
            (-250<y<-125 and -120<x<-50) or (n=="Shrub_90_Curve_End" and x<0)):
            pts.remove(p)
    for target in (L,D):
        orig=next(p for p in points(donor) if entry(p)==target.replace(Q,"CSC_BAKERS_"))
        p=deepcopy(orig)
        replace(p,{entry(p):target})
        ex.set_text(p,"m_Name",target)
        pts.append(p)
    def prop(n,label,x,y,angle=0,s=1,z=0):
        template=next(p for p in old.values() if entry(p)==n)
        return point(ast,template,label,x,y,z,angle,s)
    prop("RES_Tea_Bld_C","Store_Tea",-78,219,-23,.49)
    prop("RES_Spices_Bld_A","Store_Spice",-154,190,20,.47)
    prop("Tree_C_Lg_Dirt","Store_Trees",-119,208,0,1.42)
    prop("IMP_QuarryREDO_Cart","Store_Cart",-162,148,-38,1.20)
    prop(pot,"Cart_Jar",-163,148,5,.95,5)
    prop("CSC_ALL_Organic_Patch_L","Store_Cart_Patch",-158,150,20,.43)
    prop(basket,"Store_Arrivals",-139,169,12,.76)
    prop("DIS_Roped_Flags","Store_Pennants",39,147,32,1)
    prop("Tree_B_Lg","WestPine",-219,124,-32,1.30)
    prop("Tree_C_Lg","TurnPine",-107,-222,16,.91)
    return ast


def build(out, regenerate):
    stage=out/"stage"
    for folder in ("Assets","XLPs","ArtDefs"):
        (stage/folder).mkdir(exist_ok=True,parents=True)
    # Saved AE edits are authoritative. Rebuilding the initial proposal from
    # 02 is an explicit operation, and only writes to the inspection pantry.
    for n,recipe in [(box,cargo_asset),(D,delivery),(L,large_store),(base,district)]:
        obj=recipe() if regenerate else asset(n)
        assert text(obj)==n
        labels=[text(p) for p in points(obj)]
        assert len(labels)==len(set(labels)), n
        dest=stage/"Assets"/(n+".ast")
        if regenerate:
            ex.write_xml(dest,obj)
        else:
            shutil.copyfile(src/"Assets"/dest.name,dest)
        print(n,len(labels))
    ast=xml(stage/"Assets"/(base+".ast"))
    route=xml(stage/"Assets"/(D+".ast"))
    meshes={text(g,"m_MeshName") for g in models(route)[0].find("m_GroupStates")}
    shared={text(g) for g in xml(src/"Geometries/CSC_ALL_Delivery.geo").find("m_Meshes")}
    assert not meshes & shared, f"Delivery mesh names overlap the shared rig: {meshes & shared}"
    assert len(meshes)==10 and gate_name in meshes
    assert not list(centre_issues(base,ast,"03"))
    tree_issues = list(apothecaries_tree_issues(ast))
    assert not tree_issues, tree_issues
    assert [text(v,"m_GeoName") for v in models(ast) if text(v,"m_GeoName").endswith("_Road_Decals")]==[
        "CSC_ALL_Classical_Base_03_Road_Decals"]
    for target in (L,D):
        attachment,=[p for p in points(ast) if entry(p)==target]
        assert math.dist(position(attachment),pivot)<.001
        assert abs(float(attachment.findtext("m_orientation/z"))+.386455)<.00001
        assert float(attachment.findtext("m_scale"))==1
    xlp=Path("XLPs/CSC_Tilebases.xlp")
    lib=xml(src/xlp)
    entries=lib.find("m_Entries")
    for n in (box,D,L,base):
        if not any(text(p,"m_EntryID")==n for p in entries):
            row=deepcopy(next(p for p in entries if text(p,"m_EntryID")==prior))
            replace(row,{prior:n})
            entries.append(row)
    ex.write_xml(stage/xlp,lib)
    # Both pre-delivery bases need the same stationary leaves. Never add
    # these to 03, whose parent clip already carries the moving pair.
    closed=H+"_ClosedDoors"
    for early in (Q+"Ancient_Base_02", prior):
        before=asset(early)
        leaves=[m for m in models(before) if text(m,"m_GeoName")==closed]
        target=stage/"Assets"/(early+".ast")
        if leaves:
            if len(leaves)!=1:
                raise ValueError(f"Duplicate closed doors on {early}")
            shutil.copyfile(src/"Assets"/target.name,target)
            continue
        panel=deepcopy(models(asset(H))[0])
        replace(panel,{H:closed,H+"_Mesh":closed+"_Mesh"})
        for obj in panel.iter("m_ObjectName"):
            if obj.get("text") in (paint, Q+"E"):
                obj.set("text", Q+"NE")
        before.find("m_GeometrySet/m_ModelInstances").append(panel)
        ex.write_xml(target,before)
    # This preview has no Stage 3 hero yet. Never install this selector into
    # production, where the normal Herbalist must continue to resolve to 02.
    ad=Path("ArtDefs/CSC_Landmarks.artdef")
    art=(src/ad).read_bytes()
    assert art.count(prior.encode())==1
    (stage/ad).write_bytes(art.replace(prior.encode(),base.encode()))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--regenerate",action="store_true",help="Recreate the proposal from 02 instead of reading saved 03 assets")
    args=parser.parse_args()
    build(args.out.resolve(),args.regenerate)
