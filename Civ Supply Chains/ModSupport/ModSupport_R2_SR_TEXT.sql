-- ModSupport_R2_SR_TEXT
-- Generated from project\localization\ModSupport_R2_SR_TEXT.md by project/tools/localization/loc_md_to_sql.py
-- Edit the Markdown source, then regenerate this file.
--------------------------------------------------------------

-- Quarter Gold listings when both resource mods are active
-- Match the surviving resource after both packs append their materials.
-- Tailors uses adjacent icons. Apothecaries puts a space after the bullet.
UPDATE LocalizedText
SET Text = REPLACE(
    REPLACE(Text, '[NEWLINE][ICON_BULLET][ICON_RESOURCE_GOLD2] Gold', ''),
    '[NEWLINE][ICON_BULLET] [ICON_RESOURCE_GOLD2] Gold', '')
WHERE Language = 'en_US'
  AND Tag GLOB 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_*_QUARTER_CHAPTER_CSCSPEC_PARA_1'
  AND instr(Text, '[ICON_RESOURCE_GOLD]') > 0;
