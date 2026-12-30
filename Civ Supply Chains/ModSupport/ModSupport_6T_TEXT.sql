-- ModSupport_6T_TEXT
-- Generated from project\localization\ModSupport_6T_TEXT.md by project/tools/localization/loc_md_to_sql.py
-- Edit the Markdown source, then regenerate this file.
--------------------------------------------------------------

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,                                                                                      Text   )
VALUES  (   'en_US',    'LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME',                                                     'Conservation'   ),
        (   'en_US',    'LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME',                                                    'Patronage'   ),
        (   'en_US',    'LOC_CSC_APOTHECARIES_STAGE_2_UNLOCK_NAME',                                               'Consecration'   ),
        (   'en_US',    'LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME',                                               'Metal Casting'   ),
        (   'en_US',    'LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME',                                               'Medicine'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_HERBALIST_CHAPTER_CSCHAIN_PARA_1',    'The Herbalist supplies the Shrine with dried leaves and fragrant oils. Once the Quarter has a Herbalist, you can build the Apothecary and the Alchemist in either order. Monasticism unlocks the Apothecary and Alchemy unlocks the Alchemist.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_APOTHECARY_CHAPTER_CSCHAIN_PARA_1',   'Monasticism unlocks the Apothecary in a Quarter with a Herbalist. The Market brings a steady stream of customers. Requisitions unlocks the Armory, where a supplied Apothecary in an adjacent Quarter can establish a Surgeon at Metal Casting.'   ),
        (   'en_US',    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_ALCHEMIST_CHAPTER_CSCHAIN_PARA_1',    'Alchemy unlocks the Alchemist in a Quarter with a Herbalist. The Alchemist combines the Herbalist’s stock with minerals from nearby improvements. At Medicine, a supplied Alchemist can establish a Pharmacologist at an adjacent University.'   ),
        (   'en_US',    'LOC_CSC_6T_SPINNING_WHEEL_TRIGGER',                                                      'Build 2 Textile Workshops.'   ),
        (   'en_US',    'LOC_CSC_6T_SPINNING_WHEEL_STORY',                                                        'Your weavers can use more thread than hand spinners can supply. A wheel keeps the spindle turning and speeds up the work.'   ),
        (   'en_US',    'LOC_CSC_6T_ALCHEMY_TRIGGER',                                                             'Have a supplied Herbalist adjacent to an improved [ICON_CSC_SPEC] Specialty Material.'   ),
        (   'en_US',    'LOC_CSC_6T_ALCHEMY_STORY',                                                               'Your herbalists have begun grinding minerals into fine powders to mix with their remedies. What other secrets lie hidden in the earth?'   ),
        (   'en_US',    'LOC_CSC_6T_REFRIGERATION_TRIGGER',                                                       'Supply 2 different cities with food from the same Bakers'' Quarter through Trade Routes.'   ),
        (   'en_US',    'LOC_CSC_6T_REFRIGERATION_STORY',                                                         'Your bakers now send food to markets far from home. Traders are experimenting with ice to keep their cargo fresh on the journey.'   ),
        (   'en_US',    'LOC_CSC_6T_CONSUMERISM_TRIGGER',                                                         'Have a city import goods from 2 different supply chains through Trade Routes.'   ),
        (   'en_US',    'LOC_CSC_6T_CONSUMERISM_STORY',                                                           'New goods fill the shops each time a caravan arrives. For many of your citizens, shopping has become a pastime in its own right.'   );
