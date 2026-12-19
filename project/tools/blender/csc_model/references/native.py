"""Adapt the saved-AST reader for isolated Pantry reference studies."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import render_ae_asset as ae


class ReferenceAssembly(ae.Assembly):
    def is_decal(self, ident, near):
        # The publication renderer omits decals. Retain them in their own
        # review collection and keep them out of comparable geometry totals.
        return False

    def filter_attachments(self, resource):
        """Resolve conditional placements without collapsing duplicate instance names."""
        for path, asset in self.assets.items():
            if not asset["attachments"]:
                continue
            root = ae.read_xml(Path(path))
            points = root.findall(
                "m_BehaviorData/m_behaviorDataSets/m_attachmentPoints/m_Points/Element"
            )
            tags = []
            for point in points:
                params = {
                    ae.txt(v, "m_ParamName"): v
                    for v in point.findall("m_CookParams/m_Values/Element")
                }
                if ae.txt(params.get("Asset"), "m_EntryName"):
                    tags.append(
                        (
                            ae.txt(point, "m_Name"),
                            ae.txt(params.get("ResourceType"), "m_ElementName"),
                        )
                    )
            keep = []
            for (name, tag), item in zip(tags, asset["attachments"], strict=True):
                if name != item["id"]:
                    raise ValueError("Attachment order mismatch")
                if tag in ("", "DON'T CARE", resource):
                    keep.append(item)
            removed = len(tags) - len(keep)
            if removed:
                self.warnings.append(
                    f"{asset['id']}: excluded {removed} placements for other resources"
                )
            asset["attachments"] = keep

    def anchors(self):
        # Placement-only skeletons have no visible triangles. Their child
        # transforms are still defined relative to named bind bones.
        for path, asset in self.assets.items():
            anchors = {a["owner"] for a in asset["attachments"] if a["owner"] != a["bone"]}
            for model in asset["models"]:
                if model["geometry"] or model["id"] not in anchors:
                    continue
                root = ae.read_xml(Path(path))
                (spec,) = [
                    m
                    for m in root.findall("m_GeometrySet/m_ModelInstances/Element")
                    if ae.txt(m, "m_Name") == model["id"]
                ]
                name = ae.txt(spec, "m_GeoName")
                geo = self.r.resolve(name, ".geo", Path(path))
                filename = next(
                    (
                        ae.txt(e, "m_RelativePath")
                        for e in ae.read_xml(geo).findall("m_DataFiles/Element")
                        if ae.txt(e, "m_ID").lower() in ("fgx", "gr2")
                    ),
                    name,
                )
                key = str(self.r.resolve(filename, ".fgx", geo))
                model["geometry"] = key
                self.geometries[key] = dict(id=name, source=key)


def job(resolver, path, state, root, cache, resource=None):
    resolver.inputs.clear()
    scene = ReferenceAssembly(resolver, state)
    key = scene.asset(path)
    if resource is None and path.stem.lower().startswith("imp_quarryredo_"):
        resource = "RESOURCE_STONE"
    scene.filter_attachments(resource)
    scene.anchors()
    if not any(model["groups"] for a in scene.assets.values() for model in a["models"]):
        raise ValueError(f"No visible mesh groups for {state}")
    ae.prepare_geometry(scene, cache, root)
    return dict(
        root=key,
        state=state,
        resource=resource,
        output=str(root),
        assets=scene.assets,
        geometries=scene.geometries,
        materials=scene.materials,
        warnings=scene.warnings,
        inputs=dict(resolver.inputs),
    )
