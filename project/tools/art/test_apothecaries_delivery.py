"""Regression checks for storage routes and the three Strategic View levels."""
from pathlib import Path
import unittest
from unittest.mock import patch

import audit_quarter_bases as bases
import stopped_deliveries as stopped
from window_calibration import DEFAULT_PANTRY

MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
PREFIX = "CSC_APOTHECARIES_"


def collection(root, key, path="m_RootCollections"):
    group, = (g for g in root.find(path) if bases.text(g, "m_CollectionName") == key)
    return {bases.text(row): row for row in group.findall("Element")}


def ref(row, key):
    return bases.text(bases.field(row, key), "m_ElementName")


class QuarterDeliveryTests(unittest.TestCase):
    def test_tailors_04_keeps_its_separate_stopped_campfire(self):
        name = "CSC_TAILORS_Classical_Base_04"
        source = (MOD / "Assets" / (name + ".ast")).read_bytes()
        previous = bases.xml(MOD / "Assets" / (name + stopped.SUFFIX + ".ast"))
        def campfire(root):
            return next(p for p in bases.points(root) if bases.text(p) == "newAttachmentPoint_81")
        campfire(previous).find("m_position/x").text = "-12.345"
        result = stopped.stopped_base(source, name, stopped.ET.tostring(previous))
        self.assertEqual(campfire(stopped.ET.fromstring(result)).findtext("m_position/x"), "-12.345")

    def test_exact_ae_layout_except_route(self):
        self.assertCountEqual(stopped.QUARTERS, bases.HEROES)
        for quarter in stopped.QUARTERS:
            prefix = f"CSC_{quarter}_"
            self.assertEqual(list(stopped.sync(MOD, quarter)), [])
            for n in ("03", "04", "05"):
                name = prefix + "Classical_Base_" + n
                src = (MOD / "Assets" / (name + ".ast")).read_bytes()
                with self.subTest(name=name), self.assertRaises(ValueError):
                    stopped.stopped_base(src.replace((prefix + "Delivery").encode(), b"Other"), name)

    def test_water_mill_never_selects_wind_mill_damage(self):
        read = bases.xml

        def mutate(path):
            root = read(path)
            if path.name == "CSC_Landmarks.artdef":
                for row in root.iter("Element"):
                    if bases.text(row).startswith("08 Classical: Pillaged Wind Mill"):
                        bases.field(row, "Set_HeroBuildings").find("m_ElementName").set(
                            "text", "WATER MILL, BAKERY"
                        )
            return root

        with patch.object(bases, "xml", mutate):
            _, issues = bases.audit(MOD, "BAKERS", DEFAULT_PANTRY)
        self.assertTrue(any("replaces an animated route" in msg for msg in issues), issues)

    def test_damage_precedes_all_services(self):
        read = bases.xml

        def mutate(path):
            root = read(path)
            if path.name == "CSC_Landmarks.artdef":
                for row in root.iter("Element"):
                    if bases.text(row).startswith("10 Classical: Pillaged "):
                        bases.field(row, "Priority").find("m_nValue").text = "1"
            return root

        with patch.object(bases, "xml", mutate):
            for quarter in stopped.QUARTERS:
                with self.subTest(quarter=quarter):
                    _, issues = bases.audit(MOD, quarter, DEFAULT_PANTRY)
                    self.assertTrue(any("05_No_Delivery damage priority" in msg for msg in issues), issues)


class ApothecariesDeliveryTests(unittest.TestCase):
    def test_strategic_chain_and_state_references(self):
        defs = MOD / "ArtDefs"
        buildings = bases.xml(defs / "CSC_Buildings.artdef")
        districts = bases.xml(defs / "CSC_Districts.artdef")
        strategic = bases.xml(defs / "CSC_StrategicView.artdef")
        name = PREFIX + "BuildingChain"
        chain = collection(buildings, "BuildingChains")[name]
        for level, hero in enumerate(("", "Herbalist", "Apothecary", "Alchemist")):
            group = f"Buildings (Level {level})" if level else "Districts"
            kind = "Building" if level else "District"
            member, = collection(chain, group, "m_ChildCollections").values()
            key = kind.upper() + "_" + PREFIX + (hero.upper() if hero else "QUARTER")
            self.assertEqual(ref(member, kind), key)
            parent = collection(buildings if level else districts, kind)[key]
            states = collection(parent, "StrategicView", "m_ChildCollections")
            links = {ref(row, "State"): ref(row, "XrefName") for row in states.values()}
            for state in ("Completed", "Pillaged", "UnderConstruction"):
                sprite = (PREFIX + hero).rstrip("_") + ("" if state == "Completed" else "_" + state)
                self.assertEqual(links[state], sprite)
                row = collection(strategic, kind + "s")[sprite]
                self.assertEqual(ref(row, "BuildingChain"), name)
                self.assertEqual(bases.text(bases.field(row, "BuildingChain"), "m_ArtDefPath"),
                                 "CSC_Buildings.artdef")
