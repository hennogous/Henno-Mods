"""Prevent engine-stat duplication in conditional building-description overrides."""
from __future__ import annotations

import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/localization"))
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
import loc_md_to_sql as LOC
import validate_localization_patterns as PATTERNS
from quarter_checks.design_text import (
    BUILDINGS, customer_catalogue, effective_text, resolve_unlocks, text_actions, validate_customer_pages, validate_market,
)


def framework_exchange(line):
    """Compare the two sides of an exchange independently of its introduction."""
    plain = re.sub(r"\[ICON_[^\]]+\]", "", line).replace("*", "").replace("’", "'")
    plain = " ".join(plain.casefold().split()).rstrip(".")
    # Stage 1 names the receiving improvement before the first yield. Other
    # stages often start with an editorial label such as "Purchases inputs as".
    match = re.fullmatch(r"(.*?)([+-]\d.*?) from (.*?)([+-]\d.*)", plain)
    if not match:
        raise ValueError(f"Expected yields on both sides of the exchange: {line}")
    lead, received, source, returned = match.groups()
    if not re.search(r"\b(?:base|specialty|stage|if|unless|with|without|only|per|each|adjacent|local)\b|\d", lead):
        lead = ""
    source = re.sub(r",? (?:and|providing) $", "", source)
    source = re.sub(r"^the (stage \d and stage \d buildings) in the quarter$",
                    r"the local \1", source)
    # Preserve the return recipient, scaling and any conditions after the amounts.
    return lead.strip(" :"), received, source, returned


class BuildingDescriptionVariantTests(unittest.TestCase):
    duplicate = (
        "+1 [ICON_Citizen] Citizen slot, +1 [ICON_Food] Food and "
        "+1 [ICON_Culture] Culture to [ICON_Citizen] Citizens in the Quarter."
    )
    tag = "LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION_GARDEN"

    def entry(self, text=None, **changes):
        values = dict(heading="Override", line=1, mode="update", language="en_US",
                      tag=self.tag, tags=[], where=None, text=text or self.duplicate)
        values.update(changes)
        return LOC.Entry(**values)

    def test_all_entry_target_forms_reject_redundant_stats(self):
        entries = [
            self.entry(mode="upsert"),
            self.entry(),
            self.entry(tag=None, tags=[self.tag, self.tag.replace("_GARDEN", "")]),
            self.entry(tag=None, where=f"Tag = '{self.tag}'"),
            self.entry(tag=None, mode="raw", text=(
                f"UPDATE LocalizedText SET Text = {LOC.sql_quote(self.duplicate)} "
                f"WHERE Tag = '{self.tag}';"
            )),
            self.entry(tag=None, mode="raw", text=(
                "INSERT INTO LocalizedText (Language, Tag, Text) VALUES "
                f"('en_US', '{self.tag}', {LOC.sql_quote(self.duplicate)});"
            )),
        ]
        for entry in entries:
            with self.subTest(mode=entry.mode, tags=entry.tags, where=entry.where):
                failures = LOC.validate_editorial_entry(entry)
                self.assertTrue(any("Citizen slot" in item for item in failures))
                self.assertTrue(any("specialist yields" in item for item in failures))

    def test_plain_rendered_and_markdown_intrinsic_amenities_are_rejected(self):
        for prefix in ("", "- ", "* ", "[ICON_Bullet] ", "[NEWLINE]"):
            for suffix in ("to the city.", "within 6 tiles."):
                with self.subTest(prefix=prefix, suffix=suffix):
                    failures = LOC.validate_editorial_entry(self.entry(
                        text=prefix + "+1 [ICON_Amenities] Amenity " + suffix
                    ))
                    self.assertTrue(any("intrinsic Amenity" in item for item in failures))

    def test_service_disclosures_pedia_notifications_and_population_remain_valid(self):
        service = "+1 [ICON_Citizen] Citizen slot in the Harbor."
        entries = [
            self.entry(text=service),
            self.entry(text="A service grants +1 [ICON_Citizen] Citizen slot in the district."),
            self.entry(text=self.duplicate, tag="LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_DESCRIPTION"),
            self.entry(text=self.duplicate, tag="LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_NEW"),
            self.entry(text=self.duplicate, tag="LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_PROCESSING_PARA_1"),
            self.entry(text="+1 [ICON_Culture] Culture for every 5 [ICON_Citizen] Citizens in its city."),
            self.entry(text="+1 [ICON_Culture] Culture for every 5 [ICON_Citizen] Citizens in the Quarter."),
            self.entry(text="+1 [ICON_Amenities] Amenity to the origin city."),
        ]
        for entry in entries:
            with self.subTest(tag=entry.tag, text=entry.text):
                self.assertEqual(LOC.validate_editorial_entry(entry), [])

    def test_raw_replacement_checks_output_and_ignores_search_needles(self):
        # Removing an obsolete stat is valid; adding it through REPLACE is not.
        for old, new, rejected in ((self.duplicate, "", False), ("old", self.duplicate, True)):
            entry = self.entry(tag=None, mode="raw", text=(
                "-- +1 [ICON_Citizen] Citizen slot\n"
                f"UPDATE LocalizedText SET Text=REPLACE(Text,{LOC.sql_quote(old)},{LOC.sql_quote(new)}) "
                f"WHERE Tag='{self.tag}' AND INSTR(Text,{LOC.sql_quote(self.duplicate)})>0;"
            ))
            with self.subTest(rejected=rejected):
                self.assertEqual(bool(LOC.building_stat_errors(entry)), rejected)

    def test_real_combined_override_cannot_reintroduce_the_screenshot_line(self):
        source = LOC.parse_source(ROOT / "project/localization/ModSupport_LGD_MC_MODE_TEXT.md")
        source.entries[0].text += "[NEWLINE]" + self.duplicate
        with self.assertRaisesRegex(LOC.LocError, "engine-rendered Citizen slot"):
            LOC.render_sql(source)

    def test_catalog_source_audit_includes_nested_examples(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "examples" / "bad.md"
            path.parent.mkdir()
            path.write_text(
                "# Example\noutput: example.sql\n\n"
                f"## {self.tag}\nmode: update\n\n- {self.duplicate}\n",
                encoding="utf-8",
            )
            failures = PATTERNS.validate_localization_sources(Path(temporary))
            self.assertTrue(any("bad.md" in item and "Citizen slot" in item for item in failures))

    def test_every_producer_and_district_matches_public_mechanics_in_load_order(self):
        self.assertEqual(PATTERNS.validate_design_text(ROOT), [])

    def test_trade_bullets_match_both_the_template_and_the_documented_recipients(self):
        catalog = PATTERNS.load_catalog(PATTERNS.DEFAULT_CATALOG)
        cases = (
            ("BAKERS", "BAKERY", "Bakery", "Food"),
            ("BAKERS", "CAFE", "Café", "Food"),
            ("TAILORS", "TAILOR", "Tailor", "Culture"),
            ("TAILORS", "FASHION_HOUSE", "Fashion House", "Culture"),
            ("APOTHECARIES", "APOTHECARY", "Apothecary", "Science"),
            ("APOTHECARIES", "ALCHEMIST", "Alchemist", "Science"),
        )
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE LocalizedText (Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language, Tag))")
            for quarter in ("BAKERS", "TAILORS", "APOTHECARIES"):
                path = ROOT / "Civ Supply Chains/Text" / f"CSC_{quarter}_TEXT.sql"
                db.executescript(path.read_text(encoding="utf-8-sig"))
            texts = dict(db.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
            for quarter, key, seller, goods in cases:
                with self.subTest(seller=seller):
                    desc = texts[f"LOC_BUILDING_CSC_{quarter}_{key}_DESCRIPTION"]
                    article = "an" if quarter == "APOTHECARIES" else "a"
                    expected = PATTERNS.render_pattern(catalog, "LP.TRADE.ROUTE", {
                        "bonus": f"1 [ICON_{goods}] {goods}", "amenity": "1 [ICON_Amenities] Amenity",
                        "payment": "1 [ICON_Production] Production and +1 [ICON_Gold] Gold",
                        "building": seller,
                        "origin_quarter": f"{article} {quarter.title()}' Quarter",
                    }).removeprefix("* ")
                    self.assertNotIn("Trade Routes and Services require", desc)
                    self.assertEqual(desc.split("[NEWLINE]")[-1], expected)
                    self.assertEqual(desc.count("from each incoming trade route"), 1)

    def test_material_and_local_exchanges_start_with_the_subjects_receipts(self):
        catalog = PATTERNS.load_catalog(PATTERNS.DEFAULT_CATALOG)
        payment = "1 [ICON_Production] Production and +1 [ICON_Gold] Gold"
        actions = text_actions(ROOT)
        for enabled in (set(), {"Monopolies_Mode", "ModSupport_LGD"}):
            texts = effective_text(actions, enabled)
            for quarter, goods in (("BAKERS", "Food"), ("TAILORS", "Culture"),
                                   ("APOTHECARIES", "Science")):
                benefit = f"1 [ICON_{goods}] {goods}"
                suppliers, customers, specialists = BUILDINGS[quarter]
                prefix = f"LOC_BUILDING_CSC_{quarter}_"
                source = " or ".join(texts[prefix + key + "_NAME"] for key in suppliers)
                buyers = " and ".join(texts[prefix + key + "_NAME"] for key in customers + specialists)
                for key in suppliers + customers + specialists:
                    suffix = "_GARDEN" if key == "CAFE" and "ModSupport_LGD" in enabled else ""
                    tag = prefix + key + "_DESCRIPTION" + suffix
                    with self.subTest(tag=tag, enabled=enabled):
                        lines = texts[tag].split("[NEWLINE]")
                        if key in suppliers:
                            local = PATTERNS.render_pattern(catalog, "LP.LOCAL.DOWNSTREAM_EXCHANGE_BULLET", {
                                "received": payment, "target": buyers, "provided": benefit,
                            })
                        else:
                            local = PATTERNS.render_pattern(catalog, "LP.LOCAL.EXCHANGE_BULLET", {
                                "received": benefit, "target": source, "provided": payment,
                            })
                        self.assertIn(local.removeprefix("* "), lines)
                        if key in suppliers + specialists:
                            material = "[ICON_CSC_BASE] Base" if key in suppliers else "[ICON_CSC_SPEC] Specialty"
                            purchase = PATTERNS.render_pattern(catalog, "LP.MATERIAL.BULLET", {
                                "received": benefit, "material_class": material, "provided": payment,
                            })
                            self.assertIn(purchase.removeprefix("* "), lines)

    def test_transactions_start_with_receipts_on_both_pages(self):
        texts = effective_text(text_actions(ROOT), {"Monopolies_Mode", "ModSupport_LGD"})
        catalog = PATTERNS.load_catalog(PATTERNS.DEFAULT_CATALOG)
        # Each pair has a producer page and customer text appended to the host.
        pairs = (
            ("BAKERS", "WATER_MILL", "Water Mill or Wind Mill", "2_EFFECT", "Food"),
            ("BAKERS", "WIND_MILL", "Water Mill or Wind Mill", "2_EFFECT", "Food"),
            ("BAKERS", "BAKERY", "Bakery", "3_EFFECT", "Food"),
            ("BAKERS", "CAFE", "Café", "4_EFFECT_ENTER", "Culture"),
            ("BAKERS", "CAFE", "Café", "4_EFFECT_WATER", "Culture"),
            ("BAKERS", "CAFE", "Café", "4_EFFECT_GARDEN", "Culture"),
            ("TAILORS", "TEXTILE_WORKSHOP", "Textile Workshop", "2_EFFECT", "Production"),
            ("TAILORS", "TAILOR", "Tailor", "3_MARKET_EFFECT", "Culture"),
            ("TAILORS", "TAILOR", "Tailor", "3_TEMPLE_EFFECT", "Culture"),
            ("TAILORS", "FASHION_HOUSE", "Fashion House", "4_AMPHITHEATER_EFFECT", "Culture"),
            ("TAILORS", "FASHION_HOUSE", "Fashion House", "4_BOLSHOI_EFFECT", "Culture"),
            ("TAILORS", "FASHION_HOUSE", "Fashion House", "4_BROADWAY_EFFECT", "Culture"),
            ("TAILORS", "FASHION_HOUSE", "Fashion House", "4_SYDNEY_EFFECT", "Culture"),
            ("APOTHECARIES", "HERBALIST", "Herbalist", "2_EFFECT", "Faith"),
            ("APOTHECARIES", "APOTHECARY", "Apothecary", "3_ARMORY_EFFECT", "Science"),
            ("APOTHECARIES", "APOTHECARY", "Apothecary", "3_MARKET_EFFECT", "Science"),
            ("APOTHECARIES", "ALCHEMIST", "Alchemist", "4_UNIVERSITY_EFFECT", "Science"),
        )
        for quarter, key, producer, effect, goods in pairs:
            with self.subTest(quarter=quarter, effect=effect):
                stage = int(effect[0])
                amount = "0.1" if stage == 3 else "1"
                payment = f"{amount} [ICON_Production] Production and +{amount} [ICON_Gold] Gold"
                benefit = f"{amount} [ICON_{goods}] {goods}"
                suffix = "_GARDEN" if effect.endswith("_GARDEN") else ""
                desc = texts[f"LOC_BUILDING_CSC_{quarter}_{key}_DESCRIPTION{suffix}"]
                sale = next(line for line in desc.split("[NEWLINE]")
                            if line.startswith(f"+{payment} from ") and " adjacent " in line)
                host = texts[f"LOC_CSC_{quarter}_STAGE_{effect}"].removeprefix("[NEWLINE][NEWLINE]")
                host = host.split("[NEWLINE]")[0]
                self.assertTrue(host.startswith(f"+{benefit} from "))
                self.assertIn(f"adjacent {producer}", host)
                self.assertIn(f", and +{payment}", host)
                self.assertTrue(host.endswith(" in return."))
                self.assertIn(f", and +{benefit}", sale)
                if stage == 2:
                    customer = {"BAKERS": "Granary", "TAILORS": "Lighthouse", "APOTHECARIES": "Shrine"}[quarter]
                    expected = PATTERNS.render_pattern(catalog, "LP.STAGE2.CUSTOMER.NO_CITY_SUFFIX", {
                        "received": payment, "quantity": "an" if customer == "Granary" else "each",
                        "customer": customer, "provided": benefit,
                    })
                    self.assertEqual(sale, expected.removeprefix("* "))
                else:
                    rate = "per [ICON_Citizen] Citizen" if stage == 3 else "for every 5 [ICON_Citizen] Citizens"
                    self.assertIn(rate + " in this city", host)
                    customer = sale.split("from each adjacent ")[1].split(" " + rate)[0]
                    if stage == 3:
                        benefit += " per [ICON_Citizen] Citizen to that city"
                    rendered = PATTERNS.render_pattern(catalog, "LP.CUSTOMER.BILATERAL_BULLET", {
                        "received": payment, "customer": customer, "rate": rate, "provided": benefit,
                    })
                    self.assertEqual(sale, rendered.removeprefix("* "))

    def test_sheep_require_opt_in_on_both_pedia_pages(self):
        import xml.etree.ElementTree as ET

        settings = ET.parse(ROOT / "Civ Supply Chains/Settings/Settings.xml")
        option = settings.find(".//Row[@ConfigurationId='CSC_INCLUDE_ANIMAL_RESOURCES']")
        self.assertEqual(option.get("DefaultValue"), "0")
        actions = [(set(), "INSERT INTO LocalizedText VALUES ('en_US','LOC_RESOURCE_SHEEP_NAME','Sheep');"),
                   *text_actions(ROOT)]
        for enabled in (False, True):
            with self.subTest(enabled=enabled):
                texts = effective_text(actions, {"CSC_A_RESOURCES"} if enabled else set())
                self.assertEqual(texts["LOC_RESOURCE_SHEEP_NAME"], "Wool" if enabled else "Sheep")
                base = texts["LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCBASE_PARA_1"]
                self.assertEqual(base.count("[ICON_RESOURCE_SHEEP]"), int(enabled))
                if enabled:
                    self.assertIn("[ICON_RESOURCE_SHEEP] Wool", base)
                chapter = "LOC_PEDIA_RESOURCES_PAGE_RESOURCE_SHEEP_CHAPTER_CSCQUAR_"
                self.assertEqual(chapter + "TITLE" in texts, enabled)
                self.assertEqual("[ICON_TAILORS]" in texts.get(chapter + "PARA_1", ""), enabled)

    def test_temple_and_replacements_keep_their_own_exchange(self):
        texts = effective_text(text_actions(ROOT), set())
        exchange = texts["LOC_CSC_TAILORS_STAGE_3_TEMPLE_EFFECT_PEDIA"]
        self.assertIn("Culture from each adjacent Tailor", exchange)
        self.assertNotIn("Market", exchange)
        for building in ("TEMPLE", "STAVE_CHURCH", "PRASAT"):
            with self.subTest(building=building):
                page = texts[f"LOC_PEDIA_BUILDINGS_PAGE_BUILDING_{building}_CHAPTER_CSCHAIN_PARA_1"]
                self.assertIn("vestments", page)
                self.assertNotIn("TEMPLE_EFFECT", page)
                self.assertNotIn("MARKET_EFFECT", page)
                service = texts[f"LOC_PEDIA_PAGE_BUILDING_{building}_CHAPTER_CSCSERVICES_PARA_1"]
                self.assertIn("LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME", service)

    def test_lighthouse_and_thermal_bath_explain_their_own_sales_and_services(self):
        texts = effective_text(text_actions(ROOT), set())
        for building, sale, unlock, service in (
            ("LIGHTHOUSE", "Production from each adjacent Textile Workshop", "Naval Tradition", "Dockmaster"),
            ("THERMAL_BATH", "Culture from each adjacent Café for every 5 [ICON_Citizen] Citizens in this city", "Urbanization", "Groundskeeper"),
        ):
            with self.subTest(building=building):
                page = texts[f"LOC_PEDIA_BUILDINGS_PAGE_BUILDING_{building}_CHAPTER_CSCHAIN_PARA_1"]
                self.assertNotIn("_EFFECT", page)
                self.assertNotIn(" establishes ", page)
                effect = "TAILORS_STAGE_2_EFFECT" if building == "LIGHTHOUSE" else "BAKERS_STAGE_4_EFFECT_ENTER"
                page = (texts[f"LOC_CSC_{effect}_PEDIA"] + "[NEWLINE]"
                        + texts[f"LOC_PEDIA_PAGE_BUILDING_{building}_CHAPTER_CSCSERVICES_PARA_1"])
                for tag, name in texts.items():
                    if tag.endswith("_NAME") and "_SERVICE" in tag:
                        page = page.replace("{" + tag + "}", name)
                self.assertIn(sale + ", and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.", page)
                self.assertIn("At " + unlock, page)
                self.assertIn(service + " service", page)
                self.assertNotIn("Zoo", page)

    def test_customer_pages_require_the_native_section_and_both_chapter_keys(self):
        texts = effective_text(text_actions(ROOT), set())
        _, customers = customer_catalogue(ROOT)
        self.assertEqual(validate_customer_pages(texts, customers), [])
        for key in ("LIGHTHOUSE", "THERMAL_BATH", "BOLSHOI_THEATRE", "BROADWAY", "SYDNEY_OPERA_HOUSE"):
            section = "BUILDINGS" if key in ("LIGHTHOUSE", "THERMAL_BATH") else "WONDERS"
            self.assertEqual(customers["BUILDING_" + key], section)
            for suffix in ("TITLE", "PARA_1"):
                with self.subTest(key=key, suffix=suffix):
                    tag = f"LOC_PEDIA_{section}_PAGE_BUILDING_{key}_CHAPTER_CSCHAIN_{suffix}"
                    broken = texts.copy()
                    del broken[tag]
                    self.assertTrue(validate_customer_pages(broken, customers))
                    if section == "WONDERS":
                        broken[tag.replace("_WONDERS_", "_BUILDINGS_")] = texts[tag]
                        self.assertTrue(validate_customer_pages(broken, customers))

    def test_market_chapter_is_shared_and_rejects_extra_quarter_paragraphs(self):
        texts = effective_text(text_actions(ROOT), set())
        sales, _ = customer_catalogue(ROOT)
        self.assertEqual(validate_market(texts, sales), [])
        prefix = "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_"
        chapter = "_CHAPTER_CSCHAIN_PARA_1"
        page = texts[prefix + "MARKET" + chapter]
        self.assertNotEqual(texts.get(prefix + "GRAND_BAZAAR" + chapter), page)
        self.assertEqual(texts["LOC_BUILDING_CSC_BAKERS_STAGE_3_SERVICE_NAME"], "Innkeeper")
        for building in ("MARKET", "SUKIENNICE"):
            tag = prefix + building + chapter
            rule = f"LOC_PEDIA_PAGE_BUILDING_{building}_CHAPTER_CSCSERVICES_PARA_1"
            self.assertTrue(validate_market({**texts, rule: ""}, sales))
            for key, value in ((tag, page + "[NEWLINE][NEWLINE]Extra sale"), (tag[:-1] + "2", "Extra sale")):
                with self.subTest(key=key):
                    self.assertTrue(validate_market({**texts, key: value}, sales))

    def test_new_market_seller_must_join_the_same_transaction_sentence(self):
        texts = effective_text(text_actions(ROOT), set())
        sales, _ = customer_catalogue(ROOT)
        sales.append(("BUILDING_CSC_TEST_SELLER", "YIELD_FAITH"))
        texts["LOC_BUILDING_CSC_TEST_SELLER_NAME"] = "Test Seller"
        self.assertTrue(validate_market(texts, sales))
        tag = "LOC_CSC_MARKET_EXCHANGES_PEDIA"
        sale = texts[tag].replace(" and +0.1", ", +0.1", 1)
        texts[tag] = sale.replace(", providing", " and +0.1 [ICON_Faith] Faith from each adjacent Test Seller, providing")
        self.assertEqual(validate_market(texts, sales), [])

    def test_customer_district_pages_lead_with_the_local_yield(self):
        texts = effective_text(text_actions(ROOT), {"ModSupport_CL"})
        pairs = (
            ("BAKERS", "Food", ("COMMERCIAL_HUB",)),
            ("TAILORS", "Production", ("HARBOR",)),
            ("TAILORS", "Culture", ("COMMERCIAL_HUB", "HOLY_SITE", "THEATER", "ACROPOLIS")),
            ("APOTHECARIES", "Faith", ("HOLY_SITE", "LAVRA")),
            ("APOTHECARIES", "Science", ("COMMERCIAL_HUB", "SUGUBA", "ENCAMPMENT", "IKANDA",
                                         "THANH", "CAMPUS", "SEOWON", "OBSERVATORY")),
        )
        for quarter, goods, districts in pairs:
            for district in districts:
                with self.subTest(district=district, quarter=quarter):
                    page = texts[f"LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_{district}_CHAPTER_CSCHAIN_PARA_1"]
                    self.assertIn(f"+1 [ICON_{goods}] {goods} from each adjacent {quarter.title()}' Quarter, "
                                  "and +1 [ICON_Gold] Gold in return.", page)
        for district, payment in (("COREEXPANSIONA", "Gold"), ("RURALCOMMUNITYA", "Production")):
            page = texts[f"LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_{district}_CHAPTER_CSCHAIN_PARA_1"]
            self.assertIn("receives the main yield bonus from each adjacent Quarter and provides "
                          f"+1 [ICON_{payment}] {payment} in return.", page)

    def test_customer_and_unlock_appends_match_the_bare_description(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE LocalizedText (Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language, Tag))")
            for quarter in ("BAKERS", "TAILORS", "APOTHECARIES"):
                path = ROOT / "Civ Supply Chains/Text" / f"CSC_{quarter}_TEXT.sql"
                db.executescript(path.read_text(encoding="utf-8-sig"))
            texts = dict(db.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
            pairs = [k for k in texts if k.startswith("LOC_CSC_") and "_STAGE_" in k
                     and k.endswith(("_EFFECT_APPEND", "_TECH_APPEND", "_CIVIC_APPEND"))]
            self.assertTrue(pairs)
            for tag in pairs:
                with self.subTest(tag=tag):
                    bare = tag.removesuffix("_APPEND")
                    self.assertIn(texts[tag], ("[NEWLINE][NEWLINE]" + texts[bare],
                                               "[NEWLINE][NEWLINE]{" + bare + "}"))

    def test_service_descriptions_match_producer_and_host_effects(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE LocalizedText (Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language, Tag))")
            for name in ("Text/CSC_BAKERS", "Text/CSC_TAILORS", "Text/CSC_APOTHECARIES", "ModSupport/ModSupport_LGD"):
                db.executescript((ROOT / "Civ Supply Chains" / f"{name}_TEXT.sql").read_text(encoding="utf-8-sig"))
            texts = dict(db.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
            services = {tag: t for tag, t in texts.items() if tag.startswith("LOC_BUILDING_CSC_")
                        and "_SERVICE" in tag and tag.endswith("_DESCRIPTION")}
            self.assertEqual(len(services), 14)
            for tag, text in services.items():
                with self.subTest(service=tag):
                    wonder = any(f"_SERVICE_{v}_" in tag for v in ("BOLSHOI", "BROADWAY", "SYDNEY"))
                    center = tag == "LOC_BUILDING_CSC_BAKERS_STAGE_2_SERVICE_DESCRIPTION"
                    self.assertEqual(text.count("+1 [ICON_Citizen] Citizen slot in the "), int(not (wonder or center)))
                    self.assertTrue(text.startswith("At "))
                    clause = text.split(", ", 1)[1]
                    if center:
                        self.assertIn("+1 [ICON_GreatEngineer] Great Engineer point per turn", clause)
                        self.assertIn("to the Granary for each [ICON_CSC_BASE] Base Materials improvement", clause)
                        self.assertIn("up to +3 [ICON_Food] Food", clause)
                        self.assertNotIn("export", clause)
                    elif not wonder:
                        district = clause.split(" service in the ")[-1].split(":")[0]
                        self.assertIn(" service in the ", clause)
                        self.assertIn("from each adjacent supplied ", clause)
                        self.assertTrue(clause.endswith(", and +1 [ICON_Citizen] Citizen slot in the "
                                                       + district + "."))
                    self.assertIn("{" + tag.removesuffix("_DESCRIPTION") + "_NAME}", clause)
                    self.assertTrue(any(clause in t for k, t in texts.items()
                                        if k.startswith("LOC_BUILDING_CSC_") and "_SERVICE" not in k))
                    self.assertTrue(any(text in t for k, t in texts.items()
                                        if k.startswith("LOC_CSC_") and "_EFFECT" in k))
                    self.assertTrue(any(clause.casefold() in t.casefold() for k, t in texts.items()
                                        if k.endswith(("_CIVIC", "_TECH"))))

    def test_generated_sql_matches_both_checkout_path_styles(self):
        from unittest.mock import patch
        source = LOC.parse_source(ROOT / "project/localization/CSC_TAILORS_TEXT.md")
        for path in ("project/localization/CSC_TAILORS_TEXT.md", r"project\localization\CSC_TAILORS_TEXT.md"):
            with patch.object(LOC, "rel", return_value=path):
                self.assertEqual(LOC.render_sql(source), source.output.read_text(encoding="utf-8"))

    def test_quarter_metadata_and_mill_terminology(self):
        for quarter in BUILDINGS:
            page = (ROOT / "design/quarters" / (quarter.lower() + ".md")).read_text(encoding="utf-8")
            district, _, *buildings = re.split(r"(?m)^## [1-4]\. ", page)
            with self.subTest(quarter=quarter):
                self.assertRegex(district, r"(?m)^[-*+] Base cost: ")
                self.assertIn("adjacent River segments", district)
                for section in [district, *buildings]:
                    self.assertRegex(section, r"(?m)^[-*+] Maintenance cost: \d+ Gold")
                for building in buildings:
                    self.assertRegex(building, r"(?m)^[-*+] Costs \d+ Production")

    def test_framework_exchange_bullets_match_the_civilopedia(self):
        page = (ROOT / "design/supply-chain-framework.md").read_text(encoding="utf-8")
        texts = effective_text(text_actions(ROOT), set())
        chapters = ["MATERIALS_CHAPTER_DEMAND", "QUARTERS_CHAPTER_ADJACENCIES"]
        for stage in ("INTERMEDIARY", "CONSUMER", "SPECIALTY"):
            chapters.extend((stage + "_CHAPTER_INPUTS", stage + "_CHAPTER_SALES"))
        # Match exchanges within each stage. The website can order the same
        # rules differently from the Civilopedia and emphasize individual words.
        actual = {chapter.split("_CHAPTER_")[0]: [] for chapter in chapters}
        for chapter in chapters:
            # Civ VI reads sequential paragraphs. A sale can now have a
            # separate paragraph for the stage's incoming Trade Routes.
            stem = "LOC_PEDIA_CONCEPTS_PAGE_CSC_" + chapter + "_PARA_"
            self.assertIn(stem + "1", texts)
            i = 1
            while stem + str(i) in texts:
                body = re.sub(r"\[(?:COLOR:[^\]]+|ENDCOLOR)\]", "", texts[stem + str(i)])
                for line in re.split(r"\[NEWLINE\]|\[ICON_Bullet\]", body):
                    if "in return" not in line:
                        continue
                    exchange = line.strip().replace("[ICON_TradeRoute] Trade Route", "trade route")
                    self.assertIn(" from ", exchange, chapter)
                    actual[chapter.split("_CHAPTER_")[0]].append(framework_exchange(exchange))
                i += 1
        stages = {"1": "MATERIALS", "2-4": "QUARTERS", "2": "INTERMEDIARY",
                  "3": "CONSUMER", "4": "SPECIALTY"}
        expected = {key: [] for key in actual}
        section = None
        for line in page.splitlines():
            heading = re.match(r"^## Stage (\d(?:-\d)?)\b", line)
            if heading:
                section = stages.get(heading[1])
            if line.strip().startswith(("* ", "- ", "+ ")) and "in return" in line.casefold():
                self.assertIn(section, expected, line)
                expected[section].append(framework_exchange(line.strip()[2:]))
        for section in expected:
            self.assertCountEqual(actual[section], expected[section], section)

    def test_framework_exchange_preserves_amounts_direction_and_eligibility(self):
        rule = "+1 Production from each incoming trade route, and +1 Amenity to the origin city in return, if supplied."
        original = framework_exchange(rule)
        for intro in ("**Purchases** inputs as ", "Purchases raw materials as ", "Sales: "):
            self.assertEqual(original, framework_exchange(intro + rule))
        for before, after in (("+1", "+2"), ("origin", "destination"), ("incoming", "outgoing"),
                              ("Production", "Gold"), ("if supplied", "if unsupplied")):
            self.assertNotEqual(original, framework_exchange(rule.replace(before, after)))

    def test_material_buyers_show_both_sides_and_mode_totals(self):
        catalog = PATTERNS.load_catalog(PATTERNS.DEFAULT_CATALOG)
        buyers = {
            "BAKERS": ("Food", ("WATER_MILL", "WIND_MILL"), "CAFE"),
            "TAILORS": ("Culture", ("TEXTILE_WORKSHOP",), "FASHION_HOUSE"),
            "APOTHECARIES": ("Science", ("HERBALIST",), "ALCHEMIST"),
        }
        folder = ROOT / "Civ Supply Chains/Text"
        for quarter, (yield_name, processors, specialty) in buyers.items():
            with sqlite3.connect(":memory:") as db:
                db.execute("CREATE TABLE LocalizedText (Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language, Tag))")
                mode = "CSC_MC_MODE_TEXT" if quarter == "BAKERS" else f"CSC_{quarter}_MC_MODE_TEXT"
                for source in (f"CSC_{quarter}_TEXT", mode):
                    db.executescript((folder / f"{source}.sql").read_text(encoding="utf-8-sig"))
                    texts = dict(db.execute("SELECT Tag, Text FROM LocalizedText WHERE Language='en_US'"))
                    for building in (*processors, specialty):
                        with self.subTest(source=source, building=building):
                            role = "[ICON_CSC_SPEC] Specialty" if building == specialty else "[ICON_CSC_BASE] Base"
                            text = texts[f"LOC_BUILDING_CSC_{quarter}_{building}_DESCRIPTION"]
                            exchange = PATTERNS.render_pattern(catalog, "LP.MATERIAL.BULLET", {
                                "material_class": role,
                                "received": f"1 [ICON_{yield_name}] {yield_name}",
                                "provided": "1 [ICON_Production] Production and +1 [ICON_Gold] Gold",
                            }).removeprefix("* ")
                            totals = PATTERNS.render_pattern(catalog, "LP.MC.SUB_BULLET", {
                                "industry_total": 2, "corporation_total": 3,
                            }).removeprefix("* ")
                            lines = text.split("[NEWLINE]")
                            self.assertEqual(lines.count(exchange), 1)
                            self.assertEqual(lines.count(totals), int(source == mode))
                            if source == mode:
                                self.assertEqual(lines[lines.index(exchange) + 1], totals)
                            if building in processors:
                                self.assertIn("Wholesale Trade", text)
                                self.assertIn("incoming trade route", text)
                                self.assertIn("origin receives +1 [ICON_" + yield_name + "]", text)

    def test_cafe_effective_text_in_all_mode_and_garden_combinations(self):
        manifest = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8"))
        # File membership survives combining actions with identical criteria.
        family = {"Text/CSC_BAKERS_TEXT.sql", "Text/CSC_MC_MODE_TEXT.sql",
                  "ModSupport/ModSupport_LGD_TEXT.sql", "ModSupport/ModSupport_LGD_MC_MODE_TEXT.sql"}
        actions = sorted(
            (action for action in manifest["blocks"]["inGameActions"] if family.intersection(action.get("files", []))),
            key=lambda action: int(action["properties"]["LoadOrder"]),
        )
        self.assertEqual(len(actions), 4)
        for monopolies in (False, True):
            for garden in (False, True):
                enabled = {name for name, active in (("Monopolies_Mode", monopolies), ("ModSupport_LGD", garden)) if active}
                with self.subTest(monopolies=monopolies, garden=garden), sqlite3.connect(":memory:") as db:
                    db.execute("CREATE TABLE LocalizedText (Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language,Tag))")
                    loaded = []
                    for action in actions:
                        if set(action.get("criteria", [])) <= enabled:
                            loaded.append(action["id"])
                            for file in action["files"]:
                                if file in family:
                                    db.executescript((ROOT / "Civ Supply Chains" / file).read_text(encoding="utf-8"))
                    self.assertEqual("ModSupport_LGD_MC_MODE_TEXT" in loaded, monopolies and garden)
                    tag = self.tag if garden else self.tag.removesuffix("_GARDEN")
                    row = db.execute("SELECT Text FROM LocalizedText WHERE Language='en_US' AND Tag=?", (tag,)).fetchone()
                    self.assertIsNotNone(row)
                    parts = dict(db.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
                    description = resolve_unlocks(row[0], parts)
                    self.assertEqual(LOC.validate_engine_rendered_building_stats_omitted(description), [])
                    self.assertEqual("Industry" in description, monopolies)
                    self.assertEqual("Conservator" in description, garden)
                    self.assertIn("Food from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, "
                                  "and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.", description)
                    if garden:
                        self.assertIn("Ferris Wheel or Conservatory (Leugi) for every 5", description)
                        effect = db.execute(
                            "SELECT Text FROM LocalizedText WHERE Tag='LOC_CSC_BAKERS_STAGE_4_EFFECT_GARDEN'"
                        ).fetchone()[0]
                        self.assertIn("{LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME}", effect)
                    self.assertIn("for every 5 [ICON_Citizen] Citizens in its city", description)
                    self.assertEqual(description.count("[ICON_Amenities] Amenity"), 1)
                    self.assertNotIn("Trade Routes and Services require", description)
                    self.assertIn("At Urbanization", description)
                    if garden:
                        intro = resolve_unlocks(parts["LOC_CSC_BAKERS_STAGE_4_REQUIREMENT"], parts)
                        clause = parts["LOC_CSC_BAKERS_STAGE_4_SERVICE_GARDEN"]
                        self.assertEqual(intro, "[NEWLINE][NEWLINE]At Urbanization:")
                        self.assertIn(clause, description)


if __name__ == "__main__":
    unittest.main()
