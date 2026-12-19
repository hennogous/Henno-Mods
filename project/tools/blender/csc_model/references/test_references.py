"""Host-only checks. No SDK, UI or Blender needed."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from browse import add_study, choose, state_for, publish, metadata
from catalog import unpack
from native import ReferenceAssembly


class BrowserTests(unittest.TestCase):
    def test_loft_comparisons_retain_both_builds_and_states(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            check = dict(recipe="herbalist", totals=dict(standard={}, expanded={}))
            (root / "validation.json").write_text(json.dumps(check))
            names = set()
            for trial in (False, True):
                outputs = {}
                for file in ("Herbalist.blend", "Herbalist-Expanded.blend"):
                    data = f"{trial} {file}".encode()
                    (root / file).write_bytes(data)
                    outputs[file] = hashlib.sha256(data).hexdigest()
                meta = dict(recipe="herbalist", outputs=outputs, loft_study=trial)
                (root / "manifest.json").write_text(json.dumps(meta))
                names.update(r["name"] for r in add_study(root))
            self.assertEqual(len(names), 4)
            self.assertIn("Herbalist · Loft study · Expanded", names)
            (root / "Herbalist.blend").write_bytes(b"edited")
            with self.assertRaises(ValueError):
                list(add_study(root))

    def test_sdk_xml(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "asset.ast"
            original = b'<AssetObjects::AssetInstance><m_StateName text="Wo\x1frked"/></AssetObjects::AssetInstance>\x00'
            p.write_bytes(original)
            self.assertEqual(metadata(p).find("m_StateName").get("text"), "Worked")
            self.assertEqual(p.read_bytes(), original)

    def test_select_shared_era_asset_once(self):
        rows = [
            dict(
                name="Water",
                links=[dict(id="BUILDING_MILL", era="A"), dict(id="BUILDING_MILL", era="B")],
            ),
            dict(name="Modern", links=[dict(id="BUILDING_MILL", era="C")]),
        ]
        self.assertEqual(choose(rows, ["building_mill", "Modern"]), rows)
        self.assertEqual(len(rows[0]["links"]), 2)
        with self.assertRaises(ValueError):
            choose(rows, ["../Water"])

    def test_states(self):
        row = dict(states=["Construction", "Worked", "Default"])
        self.assertEqual(state_for(row, None), "Worked")
        self.assertEqual(state_for(row, "Construction"), "Construction")
        with self.assertRaises(ValueError):
            state_for(row, "Pillaged")
        self.assertEqual(state_for(dict(states=[], attachments=3), None), "Worked")

    def test_wrong_archive_rejected_before_unpack(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            archive = root / "other.zip"
            archive.write_bytes(b"other")
            with self.assertRaises(ValueError):
                unpack(archive, root / "unpack")
            self.assertFalse((root / "unpack").exists())

    def test_script_safe(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            publish(root, {"assets": [{"name": "</script><script>unexpected"}]})
            page = (root / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("<script>unexpected", page)
            self.assertIn(r"\u003c/script>", page)

    def test_conditional_repeated_attachments(self):
        def point(tag):
            return f"""<Element><m_Name text="Repeated"/><m_CookParams><m_Values>
            <Element><m_ParamName text="Asset"/><m_EntryName text="Prop"/></Element>
            <Element><m_ParamName text="ResourceType"/><m_ElementName text="{tag}"/></Element>
            </m_Values></m_CookParams></Element>"""

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "parent.ast"
            path.write_text(
                "<root><m_BehaviorData><m_behaviorDataSets><m_attachmentPoints><m_Points>"
                + "".join(
                    point(t)
                    for t in ("DON'T CARE", "RESOURCE_MARBLE", "RESOURCE_STONE", "RESOURCE_STONE")
                )
                + "</m_Points></m_attachmentPoints></m_behaviorDataSets></m_BehaviorData></root>"
            )
            scene = ReferenceAssembly(None)
            scene.assets[str(path)] = dict(
                id="parent", attachments=[dict(id="Repeated", index=i) for i in range(4)]
            )
            scene.filter_attachments("RESOURCE_STONE")
            self.assertEqual(
                [a["index"] for a in scene.assets[str(path)]["attachments"]], [0, 2, 3]
            )


if __name__ == "__main__":
    unittest.main()
