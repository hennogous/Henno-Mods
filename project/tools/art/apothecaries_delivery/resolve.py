"""Resolve the 03 and Service assembly against the actual saved native assets."""
import json
from pathlib import Path
import sys
from assemble import base
from models import D, H, src, renderer, tools, check_delivery_materials
from types import SimpleNamespace
sys.path.insert(0,str(tools/"blender/csc_model/references"))
from native import ReferenceAssembly

out = Path(sys.argv[1]).resolve()
stage=out/"stage"
check_delivery_materials(stage/"Geometries"/(D+".fgx"),out)
r=renderer.Resolver(src,renderer.DEFAULT_SDK)
for f in stage.glob("*/*"):
    if f.suffix in (".geo",".ast",".xlp",".fgx"):
        r.index[f.name.casefold()]={f}
assembly=renderer.Assembly(r)
roots=[assembly.asset(stage/"Assets"/(base+".ast")),assembly.asset(src/"Assets"/(H+"_2.ast"))]
renderer.prepare_geometry(assembly,out/"cache",out)
(out/"resolved.json").write_text(json.dumps(dict(roots=roots,assets=assembly.assets,geometry=assembly.geometries)))
print(len(assembly.assets),len(assembly.geometries))

# Keep the draped roads in the visual review but out of the collision test.
visual=ReferenceAssembly(r,"Worked")
ids=(base,H+"_2")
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
