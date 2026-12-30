import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from quarter_checks.source import design_digest


class DesignSourceTests(unittest.TestCase):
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
            for old, new in [("*Sheep*", "Sheep"), ("Sheep", "Cattle"), ("+1", "+2"),
                             ("Culture", "Food"), ("   *", "*"), ("Hills", "River")]:
                self.assertNotEqual(original, digest(text.replace(old, new)))
            with self.assertRaises(ValueError):
                digest("* New rule\n" + text)
