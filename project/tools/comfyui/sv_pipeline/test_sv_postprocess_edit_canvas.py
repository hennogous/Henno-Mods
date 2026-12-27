"""Regression checks for an exported, already-composed SV editing canvas."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

from sv_postprocess import (
    PostProcessConfig,
    RevealedPostProcessConfig,
    composite_ground_shadow,
    composite_overlay,
    is_canonical_sv_edit_source,
    process_from_preshadow,
)


class ExportedCanvasTests(unittest.TestCase):
    def test_quarter_pillage_wraps_around_emblem(self):
        for state, dy in (("visible", 8), ("revealed", 3)):
            with self.subTest(state=state):
                path = Path(__file__).parent / "images" / f"sv_{state}_pillaged.png"
                with Image.open(path) as plate:
                    expected = plate.convert("RGBA").crop((64, 64 - dy, 192, 192 - dy))
                clear = Image.new("RGBA", (128, 128))
                options = dict(preserve_native_scale=True, offset_y=dy)
                flames = composite_overlay(clear, path, **options)
                self.assertEqual(flames.tobytes(), expected.tobytes())
                ink = (25, 115, 215, 255)
                emblem = Image.new("RGBA", clear.size, ink)
                result = composite_overlay(emblem, path, **options)
                front = Image.alpha_composite(emblem, flames)
                for point in ((72, 32), (35, 68), (92, 91)):
                    self.assertNotEqual(front.getpixel(point), ink)
                    self.assertEqual(result.getpixel(point),
                                     ink if point == (72, 32) else front.getpixel(point))
                # Buildings still draw the entire plate in front.
                building = Image.new("RGBA", (256, 256), ink)
                with Image.open(path) as plate:
                    self.assertEqual(composite_overlay(building, path).tobytes(),
                                     Image.alpha_composite(building, plate.convert("RGBA")).tobytes())

    def test_building_shadow_cannot_leak_in_front_of_work_table(self):
        sprite = Image.new("RGBA", (18, 12))
        sprite.paste((80, 90, 100, 255), (1, 1, 6, 8))
        sprite.paste((80, 90, 100, 255), (9, 3, 14, 10))
        sprite.putpixel((16, 5), (80, 90, 100, 2))  # resizing fringe
        plate = Image.new("RGBA", sprite.size, (25, 30, 45, 80))
        out = composite_ground_shadow(plate, sprite, quarter=False)
        self.assertEqual(out.getpixel((7, 5))[3], 0)    # gap before table
        self.assertEqual(out.getpixel((8, 9))[3], 0)    # below house
        self.assertEqual(out.getpixel((14, 5))[3], 80)  # behind table
        self.assertEqual(out.getpixel((15, 11))[3], 0)  # below sprite
        self.assertEqual(out.getpixel((12, 4)), sprite.getpixel((12, 4)))

    def test_herbalist_keeps_ground_shadow_behind_table_only(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plate.png"
            Image.new("RGBA", (256, 256), (0, 0, 0, 80)).save(path)
            sprite = Image.new("RGBA", (256, 256))
            for x in (100, 134, 168):
                sprite.paste((90, 90, 90, 255), (x, 130, x + 12, 175))
            config = PostProcessConfig(shadow_path=str(path))
            for name, expected in (("CSC_APOTHECARIES_SV_Herbalist", 80),
                                   ("CSC_TEST_SV_House", 0)):
                source = path.with_name(name + ".png")
                sprite.save(source)
                process_from_preshadow(
                    str(source), base_config=config, preplaced_canvas=True,
                    revealed_config=RevealedPostProcessConfig(shadow_path=str(path)),
                )
                for state in ("Visible", "Revealed"):
                    with Image.open(path.with_name(f"{name}_{state}.png")) as out:
                        self.assertEqual(out.getpixel((160, 150))[3], expected)
                        self.assertEqual(out.getpixel((129, 163))[3], 0)
                        self.assertEqual(out.getpixel((160, 171))[3], 0)
                        self.assertEqual(out.getpixel((190, 164))[3], 80)

    def test_alchemist_shadow_stops_at_stair_corner(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plate.png"
            Image.new("RGBA", (256, 256), (0, 0, 0, 80)).save(path)
            sprite = Image.new("RGBA", (256, 256))
            sprite.paste((90, 90, 90, 255), (90, 100, 129, 172))  # hearth
            sprite.paste((90, 90, 90, 255), (155, 150, 177, 164))  # stair corner
            sprite.paste((90, 90, 90, 255), (155, 164, 168, 168))  # lower tread
            for name, foreground in (("CSC_APOTHECARIES_SV_Alchemist", 0),
                                     ("CSC_TEST_SV_House", 80)):
                source = path.with_name(name + ".png")
                sprite.save(source)
                process_from_preshadow(
                    str(source), preplaced_canvas=True, state_overlays=[],
                    base_config=PostProcessConfig(shadow_path=str(path)),
                    revealed_config=RevealedPostProcessConfig(shadow_path=str(path)),
                )
                for state in ("Visible", "Revealed"):
                    with self.subTest(name=name, state=state), Image.open(
                        path.with_name(f"{name}_{state}.png")
                    ) as out:
                        alpha = out.getchannel("A")
                        self.assertEqual(alpha.getpixel((178, 163)), 80)
                        self.assertEqual(alpha.getpixel((169, 164)), foreground)
                        self.assertEqual(alpha.getpixel((145, 169)), foreground)
                        self.assertEqual(alpha.getpixel((160, 166)), 255)

    def test_both_plates_follow_the_placed_silhouette(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plate.png"
            Image.new("RGBA", (256, 256), (0, 0, 0, 80)).save(path)
            source = path.with_name("CSC_TEST_SV_House.png")
            sprite = Image.new("RGBA", (256, 256))
            sprite.paste((90, 90, 90, 255), (92, 130, 120, 166))
            sprite.paste((90, 90, 90, 255), (126, 158, 158, 171))
            sprite.save(source)
            outputs = process_from_preshadow(
                str(source), base_config=PostProcessConfig(shadow_path=str(path)),
                revealed_config=RevealedPostProcessConfig(shadow_path=str(path)),
                state_overlays=[], preplaced_canvas=True,
            )
            for state in ("Visible", "Revealed"):
                target = path.with_name(f"CSC_TEST_SV_House_{state}.png")
                self.assertIn(str(target), outputs)
                with Image.open(target) as out:
                    self.assertEqual(out.getpixel((123, 165))[3], 0)
                    self.assertEqual(out.getpixel((162, 165))[3], 80)

    def test_quarter_plate_and_legacy_offset(self):
        sprite = Image.new("RGBA", (3, 2), (64, 64, 64, 255))
        plate = Image.new("RGBA", (12, 8), (0, 0, 0, 72))
        out = composite_ground_shadow(plate, sprite, quarter=False, offset=(6, 4))
        self.assertEqual(out.getpixel((5, 4))[3], 0)
        self.assertEqual(out.getpixel((9, 4))[3], 72)
        expected = plate.copy()
        expected.alpha_composite(sprite, dest=(6, 4))
        quarter = composite_ground_shadow(plate, sprite, quarter=True, offset=(6, 4))
        self.assertEqual(quarter.tobytes(), expected.tobytes())

    def test_canonical_export_does_not_need_preshadow_suffix(self):
        self.assertTrue(is_canonical_sv_edit_source("CSC_TAILORS_SV_Tailor"))
        self.assertFalse(is_canonical_sv_edit_source("CSC_TAILORS_SV_Tailor_Input"))
        self.assertFalse(is_canonical_sv_edit_source("CSC_TAILORS_SV_Tailor_Visible"))
        self.assertFalse(is_canonical_sv_edit_source("CSC_TAILORS_SV_Tailor_Visible_PreShadow"))

    def test_full_800_pixel_canvas_keeps_proportional_composition(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "CSC_TAILORS_SV_Tailor.png"
            canvas = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
            canvas.paste((180, 90, 120, 255), (150, 150, 650, 650))
            canvas.save(source)
            outputs = process_from_preshadow(
                str(source),
                base_config=PostProcessConfig(enable_base_shadow=False),
                revealed_config=RevealedPostProcessConfig(shadow_path=None),
                state_overlays=[],
                preplaced_canvas=True,
            )
            visible = Image.open(Path(directory) / "CSC_TAILORS_SV_Tailor_Visible.png")
            self.assertEqual(visible.size, (256, 256))
            # Ignore the faint Lanczos alpha fringe beyond the painted square.
            solid_alpha = visible.getchannel("A").point(lambda value: 255 if value > 16 else 0)
            left, top, right, bottom = solid_alpha.getbbox()
            self.assertLessEqual(abs(left - 48), 2)
            self.assertLessEqual(abs(top - 48), 2)
            self.assertLessEqual(abs((right - left) - 160), 4)
            self.assertLessEqual(abs((bottom - top) - 160), 4)
            self.assertIn(str(Path(directory) / "CSC_TAILORS_SV_Tailor_Revealed.png"), outputs)

    def test_cli_auto_routes_unsuffixed_export(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "CSC_TAILORS_SV_Tailor.png"
            canvas = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
            canvas.paste((180, 90, 120, 255), (150, 150, 650, 650))
            canvas.save(source)
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("sv_postprocess.py")),
                 str(source), "--no-base-shadow", "--revealed-shadow-path", ""],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            visible = Image.open(Path(directory) / "CSC_TAILORS_SV_Tailor_Visible.png")
            solid_alpha = visible.getchannel("A").point(lambda value: 255 if value > 16 else 0)
            left, top, right, bottom = solid_alpha.getbbox()
            self.assertLessEqual(abs(left - 48), 2)
            self.assertLessEqual(abs((right - left) - 160), 4)


if __name__ == "__main__":
    unittest.main()
