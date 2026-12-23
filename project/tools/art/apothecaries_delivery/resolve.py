"""Resolve the 03 and Service assembly against the actual saved native assets."""
import json
from pathlib import Path
import sys
from assemble import base
from models import D, H, src, renderer, tools, check_delivery_materials
from types import SimpleNamespace
sys.path.insert(0,str(tools/"blender/csc_model/references"))
from native import ReferenceAssembly

import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("out", type=Path)
parser.add_argument("--neighbour", type=Path, help="Optional staged Apothecary pantry for both active Services")
parser.add_argument("--standard", action="store_true", help="Review both heroes without the parked Service carts")
args = parser.parse_args()
out = args.out.resolve()
stage=out/"stage"
check_delivery_materials(stage/"Geometries"/(D+".fgx"),out)
r=renderer.Resolver(src,renderer.DEFAULT_SDK)
for f in stage.glob("*/*"):
    if f.suffix in (".geo",".ast",".xlp",".fgx",".dds",".mtl"):
        r.index[f.name.casefold()]={f}
suffix="" if args.standard else "_2"
ids=[base,H+suffix]
if args.neighbour:
    # Only take the new occupant. Preview bases can include a second
    # Herbalist or force the wrong era, invalidating the clearance check.
    for f in args.neighbour.resolve().glob("*/CSC_APOTHECARIES_Apothecary*"):
        if f.suffix in (".geo",".ast",".fgx",".mtl",".dds"):
            r.index[f.name.casefold()]={f}
    ids.append("CSC_APOTHECARIES_Apothecary"+suffix)
assembly=renderer.Assembly(r)
roots=[assembly.asset(r.resolve(n,".ast")) for n in ids]
renderer.prepare_geometry(assembly,out/"cache",out)
(out/"resolved.json").write_text(json.dumps(dict(roots=roots,assets=assembly.assets,geometry=assembly.geometries)))
print(len(assembly.assets),len(assembly.geometries))

# Keep the draped roads in the visual review but out of the collision test.
visual=ReferenceAssembly(r,"Worked")
keys={n:visual.asset(r.resolve(n,".ast")) for n in ids}
visual.filter_attachments(None)
visual.anchors()
ref=renderer.DEFAULT_SDK/"Civ6/pantry/Geometries/Hex.fgx"
guide=SimpleNamespace(geometries={str(ref):dict(id="Hex",source=str(ref))})
renderer.prepare_geometry(guide,out/"cache",out)
renderer.prepare_geometry(visual,out/"cache",out)
(out/"hex.json").write_bytes(Path(guide.geometries[str(ref)]["extracted"]).read_bytes())
(out/"bases.json").write_text(json.dumps(dict(roots=keys,assets=visual.assets,
    geometries=visual.geometries,materials=visual.materials,warnings=visual.warnings)))
