"""Offline checks for a staged Workshop pair. Use actual exported triangles and DDS."""
from pathlib import Path
import json
import sys
import shutil
import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import window_calibration as calibration

w=Path(sys.argv[1])
a="CSC_TAILORS_Textile_Workshop"
def read(path):
    return json.loads((w/path).read_text(encoding="utf-8-sig"))
spec=json.loads(Path(__file__).with_name("profile.json").read_text())
# Supply the unmodified historical control only inside the comparison fixture.
ref=w/"checks"
(ref/"Textures").mkdir(parents=True,exist_ok=True)
for path in [Path("Civ Supply Chains/Textures/CSC_Atlas_E_BAKERS.dds"),w/"Textures/CSC_Quarter_Windows_E.dds"]:
    shutil.copy2(path,ref/"Textures"/path.name)
issues=calibration.audit(ref,None,a,spec,w)
print("Calibration",read(a+"-window-calibration.json").get("window"),issues)
assert not issues
native=read("native.json")
m=native[a]
h=np.array([v["position"][2] for v in m["vertices"]])
uv3=np.array([v["uv3"] for v in m["vertices"]])*512
for label,lo,hi in [("Terrace",43.8,54.6),("Living",43,55)]:
    sel=(uv3[:,1]<255)&(np.isclose(h,lo)|np.isclose(h,hi))
    assert sel.sum()==4 and np.allclose(np.sort(h[sel]),[lo,lo,hi,hi])
    assert np.allclose(np.sort(uv3[sel],axis=0),[[5,133],[5,133],[123,211],[123,211]])
    print(label,"pane and spill mapping verified")
assert (uv3[:,1]<255).sum()==8
for name,item in read("uv-after.json").items():
    assert not any(item[k] for k in ("course_errors","grain_errors","uv_folds","uv2_folds","uv3_folds"))
    assert not item.get("shared_ao_overlaps")
    for slot in ("uv","uv2","uv3"):
        for key,data in item[slot].items():
            assert not (data["collapsed"] or data["over_2"]),(name,slot,key)
for n in ["base-check","texture-check","dds-check"]:
    import hashlib
    for report in read(n+".json"):
        assert not report["findings"],report["findings"]
        assert hashlib.sha256((w/"maps"/report["file"]).read_bytes()).hexdigest()==report["sha256"]
counts={name:len(m["vertices"]) for name,m in native.items()}
standard = counts[a] + counts[a+"_Loom"] + counts[a+"_Rack"]
# The native audit also reads both Bakery scaffold sections from the FGX.
budgets = {
    "Standard": standard,
    "Service": standard + counts[a+"_Cart"],
    "Construction": counts[a+"_CON+PIL"] + counts["WorkshopStock"] + 588,
    "Pillaged": counts[a+"_CON+PIL"] + counts["WorkshopBreakage"],
}
assert max(budgets.values()) <= 2200, budgets
print("Visible Workshop budgets", budgets)
print("Native",counts)

if (w/"Assets"/(a+"_2.ast")).exists():
    # The standard UV audit uses the Workshop sheets. Check the Service
    # folds separately on the sailrack's shared paint and neutral AO.
    job=read("job-Worked.json")
    root=job["assets"][job["root"]]
    main=next(item for item in root["models"] if item["id"]==a)
    canvas=next(g for g in main["groups"] if g["mesh"]=="TerraceSails")
    rack=next(item for item in job["assets"].values() if item["id"]==a+"_SailRack")
    mat=job["materials"][canvas["material"]]
    donor=job["materials"][rack["models"][0]["groups"][0]["material"]]
    assert mat["id"]==donor["id"]=="CSC_ALL_Props_01" and mat["textures"]==donor["textures"]
    fgx=read(job["geometries"][main["geometry"]]["extracted"])
    parts={m["name"]:m for m in fgx["meshes"]}
    dyes,sails=[parts[key] for key in ("TerraceDyes","TerraceSails")]
    assert dyes["triangles"]==sails["triangles"]
    def layer(mesh,key):
        return np.array([v[key] for v in mesh["vertices"]])
    corners=np.array(sails["triangles"])[:,:3]
    for key,scale in (("uv",3.95),("uv2",.25)):
        # A positive uniform ratio on both edges preserves the checked
        # grain direction, tangent parity and stretch of every triangle.
        source=layer(dyes,key)[corners]
        mapped=layer(sails,key)[corners]
        assert np.allclose(np.diff(mapped,axis=1),scale*np.diff(source,axis=1),atol=1e-6)
    uv=layer(sails,"uv")
    assert np.all((uv>.257)&(uv<.369))
    ao=np.array(Image.open(mat["textures"]["AO"]["source"]).getchannel("R"))
    coords=layer(sails,"uv2")*ao.shape[::-1]
    x,y=coords.min(0).astype(int)
    X,Y=coords.max(0).astype(int)
    assert ao[y-4:Y+5,x-4:X+5].min()==255
    print("Sailrack material and canvas bounds verified on",len(corners),"terrace triangles")

# Check card alignment at the footprint of each lost eave and item.
# The shared card is wider than its visible irregular stain.
if (w/"instances-Pillaged.json").exists():
    job=read("job-Pillaged.json")
    g=next(item for name,item in job["geometries"].items() if "Single_PIL_Decal" in name)
    mesh=read(g["extracted"])["meshes"][0]
    p=np.asarray([v["position"]+[1] for v in mesh["vertices"]])
    assert np.allclose(sorted(np.linalg.norm(p-p[0],axis=1))[1:3],[50.21,100.42],atol=.1)
    angle=np.radians(48)
    c,s=np.cos(angle),np.sin(angle)
    targets={"Hall":[[-41,-33],[-41,28]],"South":[[-35,-33],[38,-33]],
             "Portico":[[-4,-78],[-4,-33]],"Canopy":[[-3,-80],[37,-80]],
             "Loom":[[-7,-68],[-7,-44]],"Rack":[[-8,-84],[18,-94]]}
    result={}
    decal=next(m for m in job["materials"].values() if m["id"]=="Ruin_Debris_Decal")
    alpha=np.asarray(Image.open(decal["textures"]["BaseColor"]["source"]).convert("RGBA"))[:,:,3]
    assert np.allclose([v["uv"] for v in mesh["vertices"]],[[0,1],[1,1],[1,0],[0,0]],atol=.002)
    for row in read("instances-Pillaged.json"):
        if "/Debris_" not in row["semantic_path"]: continue
        label=row["semantic_path"].split("/Debris_")[1].split("/")[0]
        xy=((p@np.array(row["matrix_world"]).T)[:,:2]-spec["origin"][:2])@[[c,-s],[s,c]]
        uv=(np.array(targets[label])-xy[0])@np.linalg.inv(xy[[1,3]]-xy[0])
        assert (uv>=0).all() and (uv<=1).all(),(label,uv)
        # Sample the visible decal, including the native V flip.
        samples=[]
        for u,v in uv:
            x,y=round(u*alpha.shape[1]),round((1-v)*alpha.shape[0])
            samples.append(float(alpha[y-2:y+3,x-2:x+3].mean()))
        assert min(samples)>=128,(label,samples)
        result[label]={"mean_alpha":samples,"plane":xy.tolist(),"anchors":targets[label],"uv":uv.tolist()}
    assert set(result)==set(targets)
    (w/"debris.json").write_text(json.dumps(result,indent=2))
    print("Damage anchors inside measured native projections",list(result))
