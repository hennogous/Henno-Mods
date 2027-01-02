import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from quarter_checks.source import design_digest


class DesignSourceTests(unittest.TestCase):
    def test_scoped_materials_ignore_building_text_but_keep_eligibility(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "bakers.md"
            def digest(resource, note):
                page.write_text(f"| Category | Materials |\n|---|---|\n| Base | {resource} |\n\n* {note}\n",
                                encoding="utf-8")
                return design_digest(page, materials_only=True)

            original = digest("*Dairy (Cattle)*", "Storekeeper")
            self.assertEqual(original, digest("*Dairy (Cattle)*", "Storekeeper with Liang"))
            self.assertNotEqual(original, digest("Dairy (Cattle)", "Storekeeper"))
            self.assertNotEqual(original, digest("*Wool (Sheep)*", "Storekeeper"))

    def test_presentation_and_gameplay_boundaries(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "tailors.md"
            def digest(text):
                page.write_text(text, encoding="utf-8")
                return design_digest(page)

            text = "Introduction\n\n| Base Materials | *Sheep* |\n* +1 Culture\n   * On Hills\n"
            original = digest(text)
            self.assertEqual(original, digest(text.replace("Introduction", "New opening")))
            self.assertEqual(original, digest("### Overview\n" + text.replace("* +1", "### Benefits\n\n* +1")))
            self.assertEqual(original, digest(text.replace("Sheep", "Wool (Sheep)")))
            self.assertEqual(original, digest(text.replace("* +1", "- +1").replace("* On", "- On")))
            stage = text + "\n## 3. Tailor\n\n* Costs 160 Production\n"
            intro = "### How it works\n\nA new introduction.\n\n> [!TIP]\n> A note.\n\n"
            self.assertEqual(digest(stage), digest(stage.replace("* Costs", intro + "* Costs")))
            self.assertNotEqual(digest(stage), digest(stage.replace("160", "165")))
            self.assertNotEqual(digest(stage), digest(stage + "\n- Extra rule\n"))
            for old, new in [("*Sheep*", "Sheep"), ("Sheep", "Cattle"), ("+1", "+2"),
                             ("Culture", "Food"), ("   *", "*"), ("Hills", "River")]:
                self.assertNotEqual(original, digest(text.replace(old, new)))
            with self.assertRaises(ValueError):
                digest("* New rule\n" + text)
