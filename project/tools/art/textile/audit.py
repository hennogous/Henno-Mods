"""Audit only the staged meshes. Do not register an active hero against the legacy kit."""
from pathlib import Path
import sys
import json
import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import audit_hero as audit


def main(out):
    spec=json.loads(Path(__file__).with_name("profile.json").read_text())
    meshes=list(json.loads((out/"native.json").read_text()).values())
    worked,shell=[audit.Surface(m,spec) for m in meshes[:2]]
    issues=list(audit.architecture_issues(worked,shell,spec))
    # Long ties sample a second painted strip in the same B cell. Check
    # their own bounds on both meshes, keeping the 0.2 unit contact limit.
    for label,point in spec["long_timber_contacts"].items():
        for state,surface in (("Worked",worked),("CON+PIL",shell)):
            if not audit.inside(surface.near(point,.2),spec["long_timber_rect"]).any():
                issues.append(f"missing {state} long timber at {label}")
    issues.extend(audit.roof_issues(worked,shell,spec))
    if "--ao" in sys.argv:
        sheet=np.zeros((1024,1024),dtype=np.uint8)
        sheet[:512,:512]=np.asarray(Image.open(out/"maps/AO.png"))
        issues.extend(audit.state_ao_issues(dict(zip(("Worked","CON+PIL"),meshes)),sheet,spec["atlas_rect"]))
    counts=[len(m["vertices"]) for m in meshes]
    print("Native vertex counts",counts,"Worked + loom + rack",sum(counts[:4])-counts[1])
    print("Native geometry findings",len(issues),*issues,sep="\n")
    (out/"structure-audit.json").write_text(json.dumps(dict(vertices=counts,issues=issues),indent=2))
    if issues:
        raise SystemExit(1)


if __name__=="__main__":
    main(Path(sys.argv[1]))
