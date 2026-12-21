-- Apothecaries Quarter, building and Service icons.
INSERT OR IGNORE INTO IconTextureAtlases
        (   Name,                       IconSize,   IconsPerRow,   IconsPerColumn,   Filename   )
VALUES  (   'ICON_ATLAS_CSC_APOTHECARIES',   256,        4,             4,                'CSC_APOTHECARIES_256'   ),
        (   'ICON_ATLAS_CSC_APOTHECARIES',   128,        4,             4,                'CSC_APOTHECARIES_128'   ),
        (   'ICON_ATLAS_CSC_APOTHECARIES',   80,         4,             4,                'CSC_APOTHECARIES_80'   ),
        (   'ICON_ATLAS_CSC_APOTHECARIES',   70,         4,             4,                'CSC_APOTHECARIES_70'   ),
        (   'ICON_ATLAS_CSC_APOTHECARIES',   50,         4,             4,                'CSC_APOTHECARIES_50'   ),
        (   'ICON_ATLAS_CSC_APOTHECARIES',   38,         4,             4,                'CSC_APOTHECARIES_38'   ),
        (   'ICON_ATLAS_CSC_APOTHECARIES',   32,         4,             4,                'CSC_APOTHECARIES_32'   );

INSERT OR IGNORE INTO IconTextureAtlases
        (   Name,                       IconSize,   IconsPerRow,   IconsPerColumn,   Filename,           Baseline   )
VALUES  (   'ICON_ATLAS_CSC_APOTHECARIES',   22,         4,             4,                'CSC_APOTHECARIES_22',   6   );

-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
--	IconDefinitions
-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

INSERT OR IGNORE INTO IconDefinitions
        (   Name,                                                   Atlas,                      'Index'   )
VALUES  (   'ICON_DISTRICT_CSC_APOTHECARIES_QUARTER',                    'ICON_ATLAS_CSC_APOTHECARIES',   0   ),
        (   'DISTRICT_CSC_APOTHECARIES_QUARTER',                         'ICON_ATLAS_CSC_APOTHECARIES',   0   ),
        (   'APOTHECARIES',                                              'ICON_ATLAS_CSC_APOTHECARIES',   0   ),
        (   'ICON_DISTRICT_CSC_APOTHECARIES_QUARTER_FOW',                'ICON_ATLAS_CSC_APOTHECARIES',   1   ),
        (   'ICON_DISTRICT_CSC_APOTHECARIES_QUARTER_GRAY',               'ICON_ATLAS_CSC_APOTHECARIES',   2   ),
        (   'ICON_BUILDING_CSC_APOTHECARIES_HERBALIST',                  'ICON_ATLAS_CSC_APOTHECARIES',   4   ),
        (   'ICON_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE',            'ICON_ATLAS_CSC_APOTHECARIES',   8   ),
        (   'ICON_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE',            'ICON_ATLAS_CSC_APOTHECARIES',   9   ),
        (   'ICON_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE',            'ICON_ATLAS_CSC_APOTHECARIES',   10   );

-- Reserve 5 and 6 for the Apothecary and Alchemist. Until then use native art.
INSERT OR IGNORE INTO IconDefinitions
        (   Name, Atlas, "Index"   )
SELECT  A.Name, D.Atlas, D."Index"
FROM (
    SELECT 'ICON_BUILDING_CSC_APOTHECARIES_APOTHECARY' AS Name, 'ICON_BUILDING_LIBRARY' AS Source
    UNION ALL
    SELECT 'ICON_BUILDING_CSC_APOTHECARIES_ALCHEMIST', 'ICON_BUILDING_RESEARCH_LAB'
) A JOIN IconDefinitions D ON D.Name = A.Source;
