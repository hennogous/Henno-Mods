-- CSC_ServicePedia_TEXT
-- Generated from project\localization\CSC_ServicePedia_TEXT.md by project/tools/localization/loc_md_to_sql.py
-- Edit the Markdown source, then regenerate this file.
--------------------------------------------------------------

-- Building Civilopedia Services
-- Run after all description variants. Only the Civilopedia requests _PEDIA
-- keys, so production, purchase, map tooltips and standalone Services keep
-- their full rules. Each host gets just its own Service, including Wonders.
CREATE TEMP TABLE CSC_PediaServices (
    PageId TEXT PRIMARY KEY, DescriptionTag TEXT, ServiceTag TEXT
);

INSERT INTO CSC_PediaServices
        (   PageId,                           DescriptionTag,                                            ServiceTag   )
VALUES  (   'CSC_BAKERS_WATER_MILL',          'LOC_BUILDING_CSC_BAKERS_WATER_MILL_DESCRIPTION',          'LOC_BUILDING_CSC_BAKERS_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'CSC_BAKERS_WIND_MILL',           'LOC_BUILDING_CSC_BAKERS_WIND_MILL_DESCRIPTION',           'LOC_BUILDING_CSC_BAKERS_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'CSC_BAKERS_BAKERY',              'LOC_BUILDING_CSC_BAKERS_BAKERY_DESCRIPTION',              'LOC_BUILDING_CSC_BAKERS_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'GRANARY',                        'LOC_CSC_BAKERS_STAGE_2_EFFECT',                           'LOC_BUILDING_CSC_BAKERS_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'MARKET',                         'LOC_CSC_BAKERS_STAGE_3_EFFECT',                           'LOC_BUILDING_CSC_BAKERS_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'ZOO',                            'LOC_CSC_BAKERS_STAGE_4_EFFECT_ENTER',                     'LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER_DESCRIPTION'   ),
        (   'FERRIS_WHEEL',                   'LOC_CSC_BAKERS_STAGE_4_EFFECT_WATER',                     'LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER_DESCRIPTION'   ),
        (   'CSC_TAILORS_TEXTILE_WORKSHOP',   'LOC_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_DESCRIPTION',   'LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'CSC_TAILORS_TAILOR',             'LOC_BUILDING_CSC_TAILORS_TAILOR_DESCRIPTION',             'LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'LIGHTHOUSE',                     'LOC_CSC_TAILORS_STAGE_2_EFFECT',                          'LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'TEMPLE',                         'LOC_CSC_TAILORS_STAGE_3_TEMPLE_EFFECT',                   'LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'AMPHITHEATER',                   'LOC_CSC_TAILORS_STAGE_4_AMPHITHEATER_EFFECT',             'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_DESCRIPTION'   ),
        (   'BOLSHOI_THEATRE',                'LOC_CSC_TAILORS_STAGE_4_BOLSHOI_EFFECT',                  'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI_DESCRIPTION'   ),
        (   'BROADWAY',                       'LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT',                 'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_DESCRIPTION'   ),
        (   'SYDNEY_OPERA_HOUSE',             'LOC_CSC_TAILORS_STAGE_4_SYDNEY_EFFECT',                   'LOC_BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY_DESCRIPTION'   ),
        (   'CSC_APOTHECARIES_HERBALIST',     'LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_DESCRIPTION',     'LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'CSC_APOTHECARIES_APOTHECARY',    'LOC_BUILDING_CSC_APOTHECARIES_APOTHECARY_DESCRIPTION',    'LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'CSC_APOTHECARIES_ALCHEMIST',     'LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_DESCRIPTION',     'LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_DESCRIPTION'   ),
        (   'SHRINE',                         'LOC_CSC_APOTHECARIES_STAGE_2_EFFECT',                     'LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_DESCRIPTION'   ),
        (   'ARMORY',                         'LOC_CSC_APOTHECARIES_STAGE_3_ARMORY_EFFECT',              'LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_DESCRIPTION'   ),
        (   'UNIVERSITY',                     'LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT',          'LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_DESCRIPTION'   );

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', D.Tag || '_PEDIA',
    REPLACE(D.Text, CASE WHEN D.Tag GLOB 'LOC_BUILDING_*' THEN '[NEWLINE]' ELSE '[NEWLINE][NEWLINE]' END || S.Text, '')
FROM CSC_PediaServices P
JOIN LocalizedText D ON D.Language = 'en_US' AND D.Tag = P.DescriptionTag
JOIN LocalizedText S ON S.Language = 'en_US' AND S.Tag = P.ServiceTag;

-- The English Service descriptions begin with "At <unlock>, ". Keep the
-- unlock token intact so Grand Eras and the standard tree use the same text.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_PAGE_BUILDING_' || PageId || '_CHAPTER_CSCSERVICES_PARA_1',
       Heading || ':[NEWLINE]' || UPPER(SUBSTR(Rule, 1, 1)) || SUBSTR(Rule, 2)
FROM (
    SELECT P.PageId, SUBSTR(S.Text, 1, INSTR(S.Text, ', ') - 1) AS Heading,
           SUBSTR(S.Text, INSTR(S.Text, ', ') + 2) AS Rule
    FROM CSC_PediaServices P JOIN LocalizedText S ON S.Language = 'en_US' AND S.Tag = P.ServiceTag
);

-- Several effects are appended to a pre-existing description via a separate key.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', P.DescriptionTag || '_APPEND_PEDIA', '[NEWLINE][NEWLINE]' || T.Text
FROM CSC_PediaServices P JOIN LocalizedText T ON T.Tag = P.DescriptionTag || '_PEDIA'
WHERE T.Language = 'en_US' AND EXISTS (
    SELECT 1 FROM LocalizedText A WHERE A.Language = T.Language AND A.Tag = P.DescriptionTag || '_APPEND'
);

-- The Cafe and Fashion House each share a single unlock across their venues.
-- Match the active civic list to its tooltip, including optional variants.
CREATE TEMP TABLE CSC_PediaServiceGroups (PageId TEXT PRIMARY KEY, Unlock TEXT, CivicTag TEXT);
INSERT INTO CSC_PediaServiceGroups VALUES
    ('CSC_BAKERS_CAFE', '{LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}', 'LOC_CSC_BAKERS_STAGE_4_CIVIC'),
    ('CSC_TAILORS_FASHION_HOUSE', 'Opera and Ballet', 'LOC_CSC_TAILORS_STAGE_4_CIVIC');

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_PAGE_BUILDING_' || G.PageId || '_CHAPTER_CSCSERVICES_PARA_1',
       'At ' || G.Unlock || ':[NEWLINE]' || REPLACE(C.Text, '[NEWLINE]', '[NEWLINE][NEWLINE]')
FROM CSC_PediaServiceGroups G JOIN LocalizedText C ON C.Language = 'en_US' AND C.Tag = G.CivicTag;

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', Tag || '_PEDIA', REPLACE(Text, Block, '')
FROM (
    SELECT D.Tag, D.Text, '[NEWLINE]At ' || G.Unlock || ':[NEWLINE]' ||
           LOWER(SUBSTR(C.Text, 1, 1)) || REPLACE(SUBSTR(C.Text, 2), '[NEWLINE]A ', '[NEWLINE]a ') AS Block
    FROM CSC_PediaServiceGroups G
    JOIN LocalizedText C ON C.Language = 'en_US' AND C.Tag = G.CivicTag
    JOIN LocalizedText D ON D.Language = C.Language AND D.Tag GLOB 'LOC_BUILDING_' || G.PageId || '_DESCRIPTION*'
) WHERE INSTR(Text, Block) > 0;

-- Unique customers share their base building's exchange and benefit.
INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_PAGE_BUILDING_' || R.Replacement || '_CHAPTER_CSCSERVICES_PARA_1',
       REPLACE(T.Text, R.BaseName, R.Name)
FROM LocalizedText T JOIN (
    SELECT 'MARKET' AS BasePage, 'SUKIENNICE' AS Replacement, 'A Market adjacent' AS BaseName, 'A Sukiennice adjacent' AS Name
    UNION ALL SELECT 'ZOO', 'THERMAL_BATH', 'A Zoo adjacent', 'A Thermal Bath adjacent'
    UNION ALL SELECT 'UNIVERSITY', 'MADRASA', 'A University adjacent', 'A Madrasa adjacent'
    UNION ALL SELECT 'UNIVERSITY', 'ALCHEMICAL_SOCIETY', 'A University adjacent', 'An Alchemical Society adjacent'
    UNION ALL SELECT 'UNIVERSITY', 'NAVIGATION_SCHOOL', 'A University adjacent', 'A Navigation School adjacent'
    UNION ALL SELECT 'TEMPLE', 'PRASAT', 'A Temple adjacent', 'A Prasat adjacent'
    UNION ALL SELECT 'TEMPLE', 'STAVE_CHURCH', 'A Temple adjacent', 'A Stave Church adjacent'
    UNION ALL SELECT 'AMPHITHEATER', 'MARAE', 'An Amphitheater adjacent', 'A Marae adjacent'
) R ON T.Tag = 'LOC_PEDIA_PAGE_BUILDING_' || R.BasePage || '_CHAPTER_CSCSERVICES_PARA_1'
WHERE T.Language = 'en_US';

INSERT OR REPLACE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT Language, REPLACE(Tag, '_PARA_1', '_TITLE'), 'Services'
FROM LocalizedText WHERE Language = 'en_US' AND Tag GLOB 'LOC_PEDIA_PAGE_BUILDING_*_CHAPTER_CSCSERVICES_PARA_1';

DROP TABLE CSC_PediaServiceGroups;
DROP TABLE CSC_PediaServices;
