# CSC_TAILORS_MC_MODE_TEXT
output: Civ Supply Chains/Text/CSC_TAILORS_MC_MODE_TEXT.sql
language: en_US

## Textile Workshop Monopolies & Corporations line
mode: raw

```sql
UPDATE LocalizedText
SET Text = REPLACE(
    Text,
    '+1 [ICON_Culture] Culture from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.',
    '+1 [ICON_Culture] Culture from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]All three yields increase to +2 for an Industry or +3 for a Corporation.'
)
WHERE Tag IN ('LOC_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_DESCRIPTION', 'LOC_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_DESCRIPTION_PEDIA');
```

## Fashion House Monopolies & Corporations line
mode: raw

```sql
UPDATE LocalizedText
SET Text = REPLACE(
    Text,
    '+1 [ICON_Culture] Culture from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.',
    '+1 [ICON_Culture] Culture from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.[NEWLINE]All three yields increase to +2 for an Industry or +3 for a Corporation.'
)
WHERE Tag IN ('LOC_BUILDING_CSC_TAILORS_FASHION_HOUSE_DESCRIPTION', 'LOC_BUILDING_CSC_TAILORS_FASHION_HOUSE_DESCRIPTION_PEDIA');
```
