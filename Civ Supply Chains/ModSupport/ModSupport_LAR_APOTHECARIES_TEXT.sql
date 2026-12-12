-- ModSupport_LAR_APOTHECARIES_TEXT
-- Generated from project\localization\ModSupport_LAR_APOTHECARIES_TEXT.md by project/tools/localization/loc_md_to_sql.py
-- Edit the Markdown source, then regenerate this file.
--------------------------------------------------------------

-- Apothecaries material relationships
UPDATE LocalizedText
SET Text = Text || '[NEWLINE][ICON_BULLET] [ICON_RESOURCE_LEU_P0K_COCA] Coca'
WHERE Language = 'en_US' AND Tag = 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCBASE_PARA_1' AND instr(Text, '[ICON_RESOURCE_LEU_P0K_COCA]') = 0;

UPDATE LocalizedText
SET Text = Text || '[NEWLINE][ICON_BULLET] [ICON_RESOURCE_LEU_P0K_YERBAMATE] Yerba Mate'
WHERE Language = 'en_US' AND Tag = 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCBASE_PARA_1' AND instr(Text, '[ICON_RESOURCE_LEU_P0K_YERBAMATE]') = 0;

CREATE TEMP TABLE CSC_ApothecaryMaterials (Material TEXT PRIMARY KEY, Role TEXT, Label TEXT);
INSERT INTO CSC_ApothecaryMaterials
        (   Material,                       Role,     Label   )
VALUES  (   'RESOURCE_LEU_P0K_COCA',        'BASE',   'Coca'   ),
        (   'RESOURCE_LEU_P0K_YERBAMATE',   'BASE',   'Yerba Mate'   );

INSERT OR IGNORE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', 'LOC_PEDIA_' || CASE WHEN Material LIKE 'FEATURE_%' THEN 'FEATURES' ELSE 'RESOURCES' END || '_PAGE_' || Material || '_CHAPTER_CSCQUAR_TITLE', 'Supply Chains'
FROM CSC_ApothecaryMaterials;

-- Preserve earlier Quarters and insert this entry under its material class.
CREATE TEMP VIEW CSC_ApothecaryChapters AS
SELECT 'LOC_PEDIA_' || CASE WHEN Material LIKE 'FEATURE_%' THEN 'FEATURES' ELSE 'RESOURCES' END || '_PAGE_' || Material || '_CHAPTER_CSCQUAR_PARA_1' AS Page,
       CASE Role WHEN 'BASE' THEN '[ICON_CSC_BASE] Base Materials:' ELSE '[ICON_CSC_SPEC] Specialty Materials:' END AS Heading,
       '[ICON_BULLET] [ICON_APOTHECARIES] Apothecaries'' Quarter' AS Bullet
FROM CSC_ApothecaryMaterials;
INSERT OR IGNORE INTO LocalizedText
        (   Language,   Tag,   Text   )
SELECT 'en_US', Page, Heading || '[NEWLINE][NEWLINE]' || Bullet FROM CSC_ApothecaryChapters;

UPDATE LocalizedText
SET Text = (SELECT CASE WHEN instr(Text, Heading) > 0
    THEN replace(Text, Heading || '[NEWLINE][NEWLINE]', Heading || '[NEWLINE][NEWLINE]' || Bullet || '[NEWLINE]')
    ELSE Text || '[NEWLINE][NEWLINE]' || Heading || '[NEWLINE][NEWLINE]' || Bullet END
    FROM CSC_ApothecaryChapters WHERE Page = Tag)
WHERE Language = 'en_US' AND Tag IN (SELECT Page FROM CSC_ApothecaryChapters) AND instr(Text, '[ICON_APOTHECARIES]') = 0;
DROP VIEW CSC_ApothecaryChapters;
DROP TABLE CSC_ApothecaryMaterials;
