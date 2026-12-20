"""Resolve the current Ancient base ASTs to read-only density inputs.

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
    0, str(Path(__file__).resolve().parents[1] / "blender/csc_model/references")
)
from native import ReferenceAssembly, ae


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod", type=Path, required=True)
    parser.add_argument("--sdk", type=Path, default=ae.DEFAULT_SDK)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--state", choices=("Worked", "Construction"), default="Worked",
                        help="Use a separate output directory for each state")
    args = parser.parse_args()
    out = args.out.resolve()
    if any(out.is_relative_to(root.resolve()) for root in (args.mod, args.sdk)):
        parser.error("Choose an inspection directory outside the mod and SDK")
    out.mkdir(parents=True, exist_ok=True)
    ae.read_xml = lru_cache(None)(ae.read_xml)
    ae.digest = lru_cache(None)(ae.digest)
    resolver = ae.Resolver(args.mod, args.sdk)
    assembly = ReferenceAssembly(resolver, args.state)
    ids = [
        "DIS_" + q + "_Ancient_Base_0" + i for q in ("CMP", "REL", "ENC") for i in "12"
    ]
    ids += [
        "CSC_" + q + "_Ancient_Base_0" + i
        for q, stages in (("BAKERS", "123"), ("TAILORS", "1"), ("APOTHECARIES", "12"))
        for i in stages
    ]
    if args.state == "Construction":
        # Inspect the placeable, empty base separately from later hero openings.
        ids = ["CSC_APOTHECARIES_Ancient_Base_01"]
    else:
        ids.extend(["CSC_APOTHECARIES_Herbalist", "CSC_APOTHECARIES_Herbalist_2"])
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
        state=args.state,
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
