"""Resolve the Tailor site, saved kit props and stage-height controls for a Blender study.

Use host Python from the CSC workspace. Keep output and the FGX cache outside
the mod. Reuse the reference browser's XLP resolution and bind-pose reader.
"""

import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from functools import lru_cache

sys.path.insert(
    0, str(Path("project/tools").resolve() / "blender/csc_model/references")
)
from native import ReferenceAssembly, ae


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod", type=Path, required=True)
    parser.add_argument("--sdk", type=Path, default=ae.DEFAULT_SDK)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--paired",action="store_true")
    parser.add_argument("--overlay",type=Path,help="Use staged assets in front of the current AE project")
    args = parser.parse_args()
    out = args.out.resolve()
    if any(out.is_relative_to(root.resolve()) for root in (args.mod, args.sdk)):
        parser.error("Choose an inspection directory outside the mod and SDK")
    out.mkdir(parents=True, exist_ok=True)
    ae.read_xml = lru_cache(None)(ae.read_xml)
    ae.digest = lru_cache(None)(ae.digest)
    resolver = ae.Resolver(args.mod, args.sdk)
    if args.overlay:
        for folder in ('Assets','Textures','Geometries','Materials','XLPs'):
            for path in (args.overlay.resolve()/folder).glob('*.*'):
                resolver.index[path.name.casefold()]={path}
    assembly = ReferenceAssembly(resolver, "Worked")
    ids = ["CSC_TAILORS_Classical_Base_0" + i for i in "35"]
    ids += ["CSC_TAILORS_" + b for b in ("Textile_Workshop", "Tailor", "Fashion_House")]
    ids += ["CSC_BAKERS_Bakery", "CSC_BAKERS_Wind_Mill", "CSC_APOTHECARIES_Apothecary"]
    if args.paired:
        ids += ['CSC_TAILORS_Classical_Base_06','CSC_TAILORS_Textile_Workshop_2',
                'CSC_TAILORS_Tailor_2','CSC_TAILORS_Fashion_House_2']
    roots = {n: assembly.asset(resolver.resolve(n, ".ast")) for n in ids}
    assembly.filter_attachments(None)
    assembly.anchors()
    # Resolve Hex independently. Never insert it into the assembly graph.
    ref = args.sdk / "Civ6/pantry/Geometries/Hex.fgx"
    guide = SimpleNamespace(geometries={str(ref): dict(id="Hex", source=str(ref))})
    ae.prepare_geometry(guide, out / "cache", out)
    ae.prepare_geometry(assembly, out / "cache", out)
    (out / "hex.json").write_bytes(
        Path(guide.geometries[str(ref)]["extracted"]).read_bytes()
    )
    payload = dict(
        roots=roots,
        state="Worked",
        assets=assembly.assets,
        geometries=assembly.geometries,
        materials=assembly.materials,
        inputs=resolver.inputs,
        guide_digest=ae.digest(ref),
        warnings=assembly.warnings,
    )
    (out / "bases.json").write_text(json.dumps(payload), encoding="utf-8")
    print(f"Prepared {len(roots)} bases with separate guide in {out}")


if __name__ == "__main__":
    main()
