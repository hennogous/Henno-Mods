-- Infixo's popup and Civilopedia both request ICON_ + individual type
-- at 160. Only load with Real Great People. No replacement popup is needed.
INSERT INTO IconTextureAtlases
        (   Name,                   IconSize,   IconsPerRow,   IconsPerColumn,   Filename   )
VALUES  (   'ICON_ATLAS_CSC_RGP',   160,        3,             4,                'CSC_RGP160.dds'   );

INSERT INTO IconDefinitions
        (   Name,                                                 Atlas,                  "Index"   )
VALUES  (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_LYDIA',             'ICON_ATLAS_CSC_RGP',   0   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_JIANZHEN',          'ICON_ATLAS_CSC_RGP',   1   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_WANG_ZHEN',         'ICON_ATLAS_CSC_RGP',   2   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY',      'ICON_ATLAS_CSC_RGP',   3   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI',         'ICON_ATLAS_CSC_RGP',   4   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_CATERINA_SFORZA',   'ICON_ATLAS_CSC_RGP',   5   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_LI_SHIZHEN',        'ICON_ATLAS_CSC_RGP',   6   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_ARCIMBOLDO',        'ICON_ATLAS_CSC_RGP',   7   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_SHARAKU',           'ICON_ATLAS_CSC_RGP',   8   ),
        -- Row four uses Quarter emblems pending the separate portrait review.
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_FRANCESCO_DATINI',  'ICON_ATLAS_CSC_RGP',   9   ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_YAEZAKIYA_GENROKU','ICON_ATLAS_CSC_RGP',   10  ),
        (   'ICON_GREAT_PERSON_INDIVIDUAL_CSC_OLIVER_EVANS',      'ICON_ATLAS_CSC_RGP',   11  );
