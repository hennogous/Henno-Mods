-- CSC_APOTHECARIES_MC_MODE_TEXT
-- Generated from project\localization\CSC_APOTHECARIES_MC_MODE_TEXT.md by project/tools/localization/loc_md_to_sql.py
-- Edit the Markdown source, then regenerate this file.
--------------------------------------------------------------

-- Herbalist Monopolies & Corporations line
UPDATE LocalizedText
SET Text = REPLACE(
    Text,
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_BASE] Base Materials improvement, in exchange for +1 [ICON_Production] Production and +1 [ICON_Gold] Gold.',
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_BASE] Base Materials improvement, in exchange for +1 [ICON_Production] Production and +1 [ICON_Gold] Gold.[NEWLINE]+2 [ICON_Science] Science, [ICON_Production] Production and [ICON_Gold] Gold from an Industry, and +3 [ICON_Science] Science, [ICON_Production] Production and [ICON_Gold] Gold from a Corporation.'
)
WHERE Tag = 'LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_DESCRIPTION';

-- Alchemist Monopolies & Corporations line
UPDATE LocalizedText
SET Text = REPLACE(
    Text,
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement.',
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement.[NEWLINE][ICON_CSC_ARROW] +2 [ICON_Science] Science from an Industry, and +3 [ICON_Science] Science from a Corporation.'
)
WHERE Tag = 'LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_DESCRIPTION';
