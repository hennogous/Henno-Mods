"""Read the supplied Civ Asset Tool's catalogue in a disposable host process.

Only the audited resolver modules are exposed. The Blender add-on itself is
never registered. The bridge between this process and the viewer is JSON.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile

ARCHIVE = "5773a52e51dc911da3e1d50c0e1bc2fa8213879b07e2a3827f410c41cd07559a"
MODULES = ("extract_asset.py", "asset_mcp/artdef_resolver.py", "asset_mcp/map_object_resolver.py")


def unpack(archive, target, modules=MODULES):
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != ARCHIVE:
        raise ValueError(
            "Unrecognised Civ Asset Tool ZIP. Review the adapter before updating its pin."
        )
    from io import BytesIO

    with zipfile.ZipFile(BytesIO(data)) as z:
        for name in modules:
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(z.read("civ_asset_tool/" + name))


def catalogue(pantry, modules):
    art = pantry / "ArtDefs"
    if not (art / "Landmarks.artdef").is_file():
        raise ValueError("Expected the SDK Civ6/pantry folder")
    os.environ.update(
        ARTDEFS_DIR=str(art),
        FALLBACK_ARTDEFS=str(art),
        PANTRY_ASSETS=str(pantry / "Assets"),
        CIV_EXTRA_PANTRIES="",
    )
    sys.path.insert(0, str(modules / "asset_mcp"))
    import map_object_resolver as cat

    # Its default lookup recursively walks all DLC directories on every
    # asset query. Keep this catalogue scoped to the base ArtDefs and XLPs.
    cat.extract_asset._pantries_from = lambda *_: [pantry]

    class CatalogueResolver(cat.MapObjectResolver):
        def _finalize(self, object_id, raw, refs):
            # The add-on merges models with a common AST for scene import.
            # A browser must retain all their era and culture bindings.
            return {"models": raw}

        def _models_from_entry(self, artdef, entry_el, source, include_decals):
            rows = super()._models_from_entry(artdef, entry_el, source, include_decals)
            # Recover explicit tags omitted by the generic Landmark resolver.
            # Match both the named variant and the BLP entry, in source order.
            pending = iter(rows)
            current = next(pending, None)
            for el in entry_el.iter("Element"):
                if current is None:
                    break
                label = el.find("m_Name")
                if label is None or label.get("text") != current["name"]:
                    continue
                fields = artdef.field_map(el)
                if not any(f.get("entry") == current["entry"] for f in fields.values()):
                    continue
                for tag in ("Era", "Culture", "HeroBuilding"):
                    current[tag.lower()] = fields.get("Tag_" + tag, {}).get("element")
                current = next(pending, None)
            if current is not None:
                raise ValueError("Unmatched variant " + str(current))
            return rows

    resolver = CatalogueResolver(art, str(pantry / "Assets"))
    rows = []
    for group, names in cat.list_objects(art).items():
        for key in names:
            if not key.startswith(group + "_"):
                continue
            result = resolver.resolve(key, include_decals=True)
            variants = result["models"]
            for model in variants:
                entry = model["entry"]
                path = cat.extract_asset.find_asset_ast(entry, str(pantry / "Assets"))
                if path and not Path(path).resolve().is_relative_to(pantry):
                    raise ValueError(path)
                rows.append(
                    dict(
                        id=key,
                        group=group,
                        asset=Path(path).stem if path else None,
                        **{k: v for k, v in model.items() if k != "ast"},
                    )
                )
            if not variants:
                rows.append(
                    dict(
                        id=key,
                        group=group,
                        asset=None,
                        entry=None,
                        error=result.get("error") or "No direct model in base ArtDefs",
                    )
                )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("pantry", type=Path)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory() as work:
        unpack(args.archive, Path(work))
        data = catalogue(args.pantry.resolve(), Path(work))
    print(json.dumps(data, ensure_ascii=True))
