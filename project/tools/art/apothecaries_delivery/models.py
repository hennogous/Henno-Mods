"""Build the 03 prototype entrance and skinned crane in a separate cooker pantry."""
from pathlib import Path
from types import SimpleNamespace
import argparse
import json
import shutil
import math
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np

root = Path(__file__).resolve().parents[4]
tools = root/"project/tools"
sys.path[:0] = [str(tools/"blender"), str(tools/"blender/scene_export")]
import export_scene as ex
import render_ae_asset as renderer

src = root/"Civ Supply Chains"
Q = "CSC_APOTHECARIES_"
D,H = Q+"Delivery", Q+"Herbalist"
rig = D+"_Rig"
paint = H+"_Paint"
box = H+"_HerbBox"
gate_name = "Herbalist_Service_Doors"
# Both crane models are present in CSC_Tilebases. Keep their nine mesh
# identities distinct through CN6, GEO and the AST state bindings.
shared_crane = "CSC_Fixed_Crane_"
local_crane = "CSC_APOTH_Crane_"
origin = np.array([18,-162,0])
pivot = np.array([-31.39355,167.99297,0])


def rot(angle):
    c,s = math.cos(angle),math.sin(angle)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])


house = rot(math.radians(16))
storage = rot(.386455)


def quad(mesh, corners, tile, *, parent=False, crop=(0,0,1,1)):
    # UV1 shares the Herbalist's top-left quadrant. UV2 uses the neutral
    # 16 px border beside the joint 496 px bake. Keep UV3 outside the light.
    a,b,c,d = np.asarray(corners) @ house.T + origin
    if parent:
        a,b,c,d = (np.array([a,b,c,d])-pivot) @ storage
    unit = lambda v: v/np.linalg.norm(v)
    tangent, up = unit(b-a), unit(d-a)
    normal = unit(np.cross(tangent,up))
    start = len(mesh["vertices"])
    x,y,x1,y1 = crop
    for p,u,v in [(a,x,y1),(b,x1,y1),(c,x1,y),(d,x,y)]:
        uv = ((tile%4+(17+478*u)/512)/8, (tile//4+(17+478*v)/512)/8)
        mesh["vertices"].append([*p,*normal,*tangent,*up,*uv,(502+4*u)/1024,(502+4*v)/1024,.01,.99])
    for tri in ((0,1,2),(0,2,3)):
        mesh["triangles"].append([*(start+i for i in tri),0])


def timber(mesh, center, dims, leaf=None, *, fixed=False):
    for i in range(3):
        for sign in (-1,1):
            # For narrow rails align grain to the longest dimension.
            n = np.eye(3)[i]*sign
            j = max((j for j in range(3) if j!=i),key=lambda j:dims[j])
            u = np.eye(3)[j]
            face = leaf is not None and i==0
            if face:
                u = np.array([0,sign,0])
            v = np.cross(n,u)
            pts = [np.array(center)+(n+du*u+dv*v)*dims*.5 for du,dv in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            crop = (leaf/2,0,(leaf+1)/2,1) if face else (0,0,1,1)
            quad(mesh,pts,5 if face else 2,parent=leaf is not None and not fixed,crop=crop)


def convert(cn, dest, skinned=False):
    exe = tools/"cn6libs/CN6ToFGX.exe"
    with cn.with_suffix(".log").open("wb") as stream:
        subprocess.run([exe,cn,dest,"2",*(["--skinned"] if skinned else [])],
                       cwd=exe.parent,check=True,stdout=stream,stderr=subprocess.STDOUT,timeout=100)


def check_delivery_materials(path, out):
    """Verify the saved native material names, independently of AST overrides."""
    files={str(path):{}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/"cache",out)
    raw=json.loads(Path(files[str(path)]["extracted"]).read_text(encoding="utf-8-sig"))
    meshes=raw["meshes"]
    cranes=[m for m in meshes if m["name"].startswith(local_crane)]
    if len(cranes)!=9 or len(meshes)!=10 or sum(m["name"]==gate_name for m in meshes)!=1:
        raise ValueError(f"Unexpected delivery mesh set in {path}")
    wrong=[]
    for m in meshes:
        expected=paint if m["name"]==gate_name else Q+"NE"
        if m["materialName"]!=expected:
            wrong.append(f'{m["name"]}: {m["materialName"]} instead of {expected}')
    if wrong:
        raise ValueError(f"Invalid FGX material bindings in {path}: "+", ".join(wrong))


def entrance(out):
    folder = out/"stage/Geometries"
    files = {str(src/"Geometries"/(H+".fgx")):{}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/"cache",out)
    native = json.loads(Path(next(iter(files.values()))["extracted"]).read_text(encoding="utf-8-sig"))
    old, = native["meshes"]
    xyz = (np.array([v["position"] for v in old["vertices"]])-origin)@house
    tr = np.array(old["triangles"])
    # Match the saved 1492-vertex export. Guard the planter and the two west
    # wall quads so a later topology change cannot silently cut the wrong wall.
    assert len(xyz)==1492
    for i,j,low,high in [(12,14,[-35,-24,-5],[-34,24,11]),(28,30,[-34,-23,11],[-33,23,45]),
                         (272,368,[-46.28,-15.57,8],[-29.5,19.61,19.62])]:
        v = xyz[tr[i:j,:3].flatten()]
        assert np.allclose([v.min(0),v.max(0)],[low,high],atol=.03), (v.min(0),v.max(0))
    keep = np.delete(tr,np.r_[12:14,28:30,272:368],axis=0)
    indices, remap = np.unique(keep[:,:3].flatten(),return_inverse=True)
    keep[:,:3] = remap.reshape(-1,3)
    vertices = [sum((old["vertices"][i][k] for k in ("position","normal","tangent","binormal","uv","uv2","uv3")),[])
                for i in indices]
    mesh = dict(name=H+"_Mesh",materials=[dict(name=paint)],vertices=vertices,triangles=keep.tolist())
    # Carry the front chamfer's upright oak grain onto the rear chamfer.
    # Each chamfer has its own four UV vertices, in the same winding order.
    for dest,ref in zip(tr[26:28,:3].flat,tr[30:32,:3].flat):
        j=int(np.searchsorted(indices,dest))
        assert indices[j]==dest and xyz[dest,0]<-24 and xyz[dest,1]>21
        vertices[j][12:14]=old["vertices"][ref]["uv"]

    # Symmetric cheeks leave both chamfered corner posts visible. Crop
    # each side from its own end of the original stone and plaster fields.
    def edge(z):
        return 34+(11-z)/(16 if z<=11 else 34)
    for bot,top,tile in [(-5,11,3),(11,28,0),(28,45,0)]:
        for side in ([0] if bot==28 else [1,-1]):
            def line(z):
                w=edge(z)
                return [(-w,-13 if side==-1 else w-11,z),(-w,13 if side==1 else 11-w,z)]
            u,v={1:(0,.215),-1:(.785,1),0:(0,1)}[side]
            quad(mesh,[*line(bot),*line(top)[::-1]],tile,
                 crop=(u,.5 if bot==11 else 0,v,.5 if bot==28 else 1))
    for y in (-14.5,14.5):
        timber(mesh,[-34,y,13],[4,3,34])
    timber(mesh,[-34,0,30.5],[5,34,5])
    model = dict(asset_id=H,kind="building",meshes=[mesh])
    cn = out/(H+".cn6")
    ex.write_cn6(cn,model)
    convert(cn,folder/(H+".fgx"))
    ex.write_xml(folder/(H+".geo"),ex.geometry(model,ex.read_xml(src/"Geometries"/(H+".geo"))))

    # Ancient 02 shares the Worked wall but has no delivery rig. Put the
    # matching closed leaves on the early base in the preview pantry only.
    closed=H+"_ClosedDoors"
    fixed=dict(name=closed+"_Mesh",materials=[dict(name=paint)],vertices=[],triangles=[])
    for i in range(2):
        timber(fixed,[-36,-6.7+i*13.4,13],[1.7,13.55,32],1-i,fixed=True)
    model=dict(asset_id=closed,kind="building",meshes=[fixed])
    cn=out/(closed+".cn6")
    ex.write_cn6(cn,model)
    convert(cn,folder/(closed+".fgx"))
    ex.write_xml(folder/(closed+".geo"),ex.geometry(model,ex.read_xml(src/"Geometries"/(H+".geo"))))


def herb_box(out):
    """Lift the actual wicker pannier and leaf top from the parked Service cart."""
    files={str(src/"Geometries"/(H+"_Cart.fgx")):{}}
    renderer.prepare_geometry(SimpleNamespace(geometries=files),out/"cache",out)
    raw=json.loads(Path(next(iter(files.values()))["extracted"]).read_text(encoding="utf-8-sig"))
    cart,=raw["meshes"]
    faces=np.array(cart["triangles"])[90:100]
    ids,remap=np.unique(faces[:,:3].flatten(),return_inverse=True)
    original=[cart["vertices"][i] for i in ids]
    xyz=np.array([v["position"] for v in original])
    assert len(ids)==20 and np.allclose([xyz.min(0),xyz.max(0)],
        [[-15.475,-9.605,17],[1.475,9.605,27]],atol=.02)
    # Run the long side along the sled. At 0.66 scale the leaf surface
    # is 6.6 above Cargo, where the crane sling touches it.
    turn=rot(math.pi/2)
    vertices=[]
    for v in original:
        p=turn@(np.array(v["position"])-[-7,0,17])
        vertices.append([*p,*(turn@v["normal"]),*(turn@v["tangent"]),
                         *(turn@v["binormal"]),*v["uv"],*v["uv2"],*v["uv3"]])
    faces[:,:3]=remap.reshape(-1,3)
    mesh=dict(name=box+"_Mesh",materials=[dict(name=paint)],vertices=vertices,triangles=faces.tolist())
    model=dict(asset_id=box,kind="building",meshes=[mesh])
    cn=out/(box+".cn6")
    ex.write_cn6(cn,model)
    folder=out/"stage/Geometries"
    convert(cn,folder/(box+".fgx"))
    ex.write_xml(folder/(box+".geo"),ex.geometry(model,ex.read_xml(src/"Geometries"/(H+"_Basket.geo"))))


def delivery(out):
    folder = out/"stage/Geometries"
    data = (out/"source/model.cn6").read_text().splitlines()
    # Drop the old always-hidden combined donkey. The native child still
    # owns the gait. Preserve parent order and remap crane skin indices.
    bones,lookup,names = [],{},[]
    for line in data[2:data.index("meshes:10")]:
        number,label,tail = line.split('"')
        if label.startswith("Donkey_"):
            continue
        fields = tail.split()
        lookup[int(number)] = len(bones)
        fields[0] = str(lookup.get(int(fields[0]),-1))
        names.append(label if int(number) else rig)
        bones.append(f'{len(bones)} "{names[-1]}" '+" ".join(fields))
    gate = dict(vertices=[],triangles=[])
    for i,name in enumerate(("SouthGate","NorthGate")):
        names.append(name)
        bones.append(f'{len(bones)} "{name}" 0 0 0 0 0 0 0 1 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')
        timber(gate,[-36,-6.7+i*13.4,13],[1.7,13.55,32],1-i)
    lines = data[:2]+bones
    vertices = False
    for line in data[data.index("meshes:10"):data.index('mesh:"CSC_ALL_Delivery_Donkey"')]:
        if line=="triangles":
            vertices=False
        if vertices:
            parts=line.split()
            # Even zero-weight indices create native mesh bindings.
            parts[18:26]=[str(lookup[int(b if float(w) else parts[18])])
                          for b,w in zip(parts[18:26],parts[26:34])]
            line=" ".join(parts)
        if line=="vertices":
            vertices=True
        lines.append(line.replace("CSC_TAILORS_NE",Q+"NE").replace(shared_crane,local_crane))
    lines += [f'mesh:"{gate_name}"',"materials",f'"{paint}"',"vertices"]
    for i,v in enumerate(gate["vertices"]):
        bone = names.index("SouthGate" if i<24 else "NorthGate")
        lines.append(" ".join(f"{n:.8f}" for n in v)+f" {bone}"*8+" 255 0 0 0 0 0 0 0")
    lines.append("triangles")
    lines.extend(" ".join(map(str,t)) for t in gate["triangles"])
    cn = out/(D+".cn6")
    cn.write_text("\n".join(lines+["end"])+"\n")
    # Identical CN6 exports have produced different native material tables.
    # A successful geometry/skin report alone cannot detect this. Publish
    # only a checked candidate, preserving any previous good staged model.
    for attempt in range(1,5):
        trial=out/"conversion"/str(attempt)
        trial.mkdir(parents=True,exist_ok=True)
        candidate=trial/(D+".fgx")
        convert(cn,candidate,True)
        try:
            check_delivery_materials(candidate,out)
        except ValueError as error:
            if attempt==4:
                raise
            print(error)
            continue
        for suffix in (".fgx",".fgx.validation.json"):
            shutil.copyfile(candidate.with_suffix(suffix),folder/(D+suffix))
        break
    geo = ex.read_xml(src/"Geometries/CSC_ALL_Delivery.geo")
    for e in geo.iter():
        if e.get("text"):
            e.set("text",e.get("text").replace("CSC_ALL_Delivery",D)
                  .replace("CSC_TAILORS_NE",Q+"NE").replace(shared_crane,local_crane))
    bind=geo.find("m_Bones")
    bind.clear()
    for name in names:
        ET.SubElement(bind,"Element",text=name)
    mesh=geo.find("m_Meshes")[-1]
    ex.set_text(mesh,"m_Name",gate_name)
    ex.set_text(mesh.find("m_Groups")[0],"m_Name",paint)
    mesh.find("m_Groups/Element/m_nPrims").text="24"
    for tag,n in [("m_nBoundBoneCount",2),("m_nPrimitiveCount",24),("m_nVertexCount",48)]:
        mesh.find(tag).text=str(n)
    ex.write_xml(folder/(D+".geo"),geo)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--saved",action="store_true",help="Stage the saved delivery model and clip")
    args = parser.parse_args()
    out=args.out.resolve()
    if args.saved:
        check_delivery_materials(src/"Geometries"/(D+".fgx"),out)
        for folder,extensions in [("Geometries",(".geo",".fgx")),("Animations",(".anm",".fgx"))]:
            target=out/"stage"/folder
            target.mkdir(parents=True,exist_ok=True)
            for ext in extensions:
                shutil.copyfile(src/folder/(D+ext),target/(D+ext))
        for ext in (".geo",".fgx"):
            shutil.copyfile(src/"Geometries"/(box+ext),out/"stage/Geometries"/(box+ext))
    else:
        delivery(out)
        herb_box(out)
    entrance(out)
