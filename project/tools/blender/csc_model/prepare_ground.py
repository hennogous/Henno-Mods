"""Decode CSC ground cards once for Blender previews. Run in host Python."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/blender"))
from render_ae_asset import digest, helper, read_xml, txt

DECALS = "CSC_Level_1_Decals"
ASSETS = ["CSC_ALL_Organic_Patch_" + size for size in "SML"] + ["CSC_ALL_Curved_Path"]


def prepare(target):
    """Use installed CSC model space and UVs, without rebaking or recentering."""
    mod = ROOT / "Civ Supply Chains"
    if target.exists() or target.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a fresh fixture path outside the repo")
    target.parent.mkdir(parents=True, exist_ok=True)
    exe, reader = helper(target.parent / "_cache")
    xlp = mod / "XLPs/CSC_Tilebases.xlp"
    entries = read_xml(xlp).find("m_Entries")
    result = {}
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        for ident in [DECALS, *ASSETS]:
            files = [mod / "Geometries" / (ident + ext) for ext in (".fgx", ".geo")]
            if ident in ASSETS:
                ast = mod / "Assets" / (ident + ".ast")
                files.extend([ast, xlp])
                if not any(txt(e, "m_EntryID") == txt(e, "m_ObjectName") == ident for e in entries):
                    raise ValueError("Missing CSC TileBase entry " + ident)
                if [m.get("text") for m in read_xml(ast).iter("m_GeoName")] != [ident]:
                    raise ValueError("Inspect composite asset " + ident)
            geo = read_xml(files[1])
            if txt(geo, "m_ClassName") != "DecalGeometry":
                raise ValueError(ident)
            output = Path(tmp) / (ident + ".json")
            subprocess.run(
                [exe, exe.parent, files[0], output], cwd=exe.parent, check=True, timeout=60
            )
            data = json.loads(output.read_text(encoding="utf-8-sig"))
            cards = []
            for mesh, spec in zip(data["meshes"], geo.find("m_Meshes"), strict=True):
                groups = spec.find("m_Groups")
                if (
                    mesh["name"] != txt(spec, "m_Name")
                    or len(groups) != 1
                    or txt(groups[0], "m_Name") != "Decal_Parts_Ancient_01"
                ):
                    raise ValueError("Unsupported decal material or mesh " + ident)
                cards.append(
                    dict(
                        name=mesh["name"],
                        xy=[v["position"][:2] for v in mesh["vertices"]],
                        uv=[(v["uv"][0], 1 - v["uv"][1]) for v in mesh["vertices"]],
                        faces=[t[:3] for t in mesh["triangles"]],
                    )
                )
            result[ident] = dict(
                cards=cards, inputs={p.relative_to(mod).as_posix(): digest(p) for p in files}
            )
    target.write_text(json.dumps(dict(reader=reader, assets=result), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    prepare(parser.parse_args().target.resolve())
