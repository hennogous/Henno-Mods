# ModSupport_R2_SR_TEXT
output: Civ Supply Chains/ModSupport/ModSupport_R2_SR_TEXT.sql
language: en_US

## Quarter Gold listings when both resource mods are active
mode: raw

```sql
-- Match the surviving resource after both packs append their materials.
-- Tailors uses adjacent icons. Apothecaries puts a space after the bullet.
UPDATE LocalizedText
SET Text = REPLACE(
    REPLACE(Text, '[NEWLINE][ICON_BULLET][ICON_RESOURCE_GOLD2] Gold', ''),
    '[NEWLINE][ICON_BULLET] [ICON_RESOURCE_GOLD2] Gold', '')
WHERE Language = 'en_US'
  AND Tag GLOB 'LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_*_QUARTER_CHAPTER_CSCSPEC_PARA_1'
  AND instr(Text, '[ICON_RESOURCE_GOLD]') > 0;
```
