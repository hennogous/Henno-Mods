# CSC_APOTHECARIES_MC_MODE_TEXT
output: Civ Supply Chains/Text/CSC_APOTHECARIES_MC_MODE_TEXT.sql
language: en_US

## Herbalist Monopolies & Corporations line
mode: raw

```sql
UPDATE LocalizedText
SET Text = REPLACE(
    Text,
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.',
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]All three yields increase to +2 for an Industry or +3 for a Corporation.'
)
WHERE Tag = 'LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_DESCRIPTION';
```

## Alchemist Monopolies & Corporations line
mode: raw

```sql
UPDATE LocalizedText
SET Text = REPLACE(
    Text,
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.',
    '+1 [ICON_Science] Science from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]All three yields increase to +2 for an Industry or +3 for a Corporation.'
)
WHERE Tag = 'LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_DESCRIPTION';
```
