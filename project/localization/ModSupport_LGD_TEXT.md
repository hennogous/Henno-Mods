# ModSupport_LGD_TEXT
output: Civ Supply Chains/ModSupport/ModSupport_LGD_TEXT.sql
language: en_US

## Bakers Quarter district description patch
mode: raw

```sql
UPDATE LocalizedText
SET Text = REPLACE(REPLACE(
    Text,
    '+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Entertainment Complex and Water Park, and +1 [ICON_Culture] Culture in return.',
    '+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Entertainment Complex, Water Park and Garden (Leugi), and +1 [ICON_Culture] Culture in return.'
),
    '+1 [ICON_Gold] Gold from each adjacent Entertainment Complex and Water Park, and +1 [ICON_Culture] Culture in return.',
    '+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Entertainment Complex, Water Park and Garden (Leugi), and +1 [ICON_Culture] Culture in return.'
)
WHERE Tag = 'LOC_DISTRICT_CSC_BAKERS_QUARTER_DESCRIPTION'
  AND Language = 'en_US'
  AND instr(Text, 'Entertainment Complex and Water Park') > 0;
```

## LOC_CSC_GARDEN_GOLD_TO_BAKERS
+{1_num} [ICON_Gold] from the adjacent {1_num : plural 1?Garden; other?Gardens;}.

## LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION_GARDEN
- +1 [ICON_Food] Food from the local Water Mill or Wind Mill, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Food] Food from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Zoo, Ferris Wheel or Conservatory (Leugi) for every 5 [ICON_Citizen] Citizens in its city, and +1 [ICON_Culture] Culture in return.
- At {LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}:
- a Zoo adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER_NAME} service in the Entertainment Complex: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Entertainment Complex.
- a Ferris Wheel adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER_NAME} service in the Water Park: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Water Park.
- a Conservatory (Leugi) adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service in the Garden: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Garden.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Food] Food and +1 [ICON_Amenities] Amenity to the origin city in return, if the Café is locally supplied and the origin city does not have a Bakers' Quarter.

## LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME
Horticulturist

## LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_DESCRIPTION
At {LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}, a Conservatory (Leugi) adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service in the Garden: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Garden.

## LOC_CSC_BAKERS_STAGE_4_REQUIREMENT
text-prefix: [NEWLINE][NEWLINE]

At {LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}:

## LOC_CSC_BAKERS_STAGE_4_SERVICE_GARDEN
text-prefix: [NEWLINE]

a Conservatory (Leugi) adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service in the Garden: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Garden.

## LOC_CSC_BAKERS_STAGE_4_EFFECT_GARDEN
text-prefix: [NEWLINE][NEWLINE]

+1 [ICON_Culture] Culture from each adjacent Café for every 5 [ICON_Citizen] Citizens in this city, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.

At {LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}, a Conservatory (Leugi) adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service in the Garden: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Garden.

## LOC_CSC_BAKERS_STAGE_4_CIVIC
- A Zoo adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER_NAME} service in the Entertainment Complex: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Entertainment Complex.
- A Ferris Wheel adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER_NAME} service in the Water Park: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Water Park.
- A Conservatory (Leugi) adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service in the Garden: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Garden.

## LOC_CSC_BAKERS_STAGE_4_EFFECT_DESCRIPTION_GARDEN
- {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME}: {1_TotalAmount} [ICON_Tourism] Tourism and {2_TotalStack} [ICON_GreatArtist] Great Artist {3_TotalStackCount : plural 1?point; other?points;}.
- Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Café; other?Cafés;} [ICON_ARROW] adjacent Conservatory.

## LOC_CSC_BAKERS_STAGE_4_EFFECT_DESCRIPTION_GARDEN_NEW
a new {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service: {1_NewAmount} [ICON_Tourism] Tourism, {2_NewStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;} and +1 [ICON_Citizen] Citizen slot in the Garden

## LOC_CSC_BAKERS_STAGE_4_EFFECT_DESCRIPTION_GARDEN_INCREASED
{LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service increased: {1_IncreaseAmount} [ICON_Tourism] Tourism and {2_IncreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_BAKERS_STAGE_4_EFFECT_DESCRIPTION_GARDEN_DECREASED
{LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service decreased: {1_DecreaseAmount} [ICON_Tourism] Tourism and {2_DecreasedStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_BAKERS_STAGE_4_EFFECT_DESCRIPTION_GARDEN_REMOVED
{LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} effects deactivated: {1_LostAmount} [ICON_Tourism] Tourism and {2_LostStack} [ICON_GreatArtist] Great Artist {3_StackCount : plural 1?point; other?points;}. The established service and its [ICON_Citizen] Citizen slot remain

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_BAKERS_CAFE_CHAPTER_HISTORY_PARA_3
The sales interaction of a Café with the local Zoo, Ferris Wheel, or Garden is a reflection of the rise of leisure culture and the "day out." As cities grew and the middle class expanded, public entertainment venues became popular destinations. A Café adjacent to these attractions would have been a natural fit, offering a place for people to relax and socialize as part of their visit. This connection demonstrates how the Café was not just a place for intellectual discussion, but a vital part of a burgeoning urban entertainment industry, catering to a public seeking new forms of recreation and social engagement.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_BAKERS_CAFE_CHAPTER_CSCHAIN_PARA_1
The Café procures flour from the Water Mill or Wind Mill in the Quarter, as well as various [ICON_CSC_SPEC] Specialty Materials from adjacent improvements on those specific resources, and transforms them into fine baked goods and drinks for sale to select customers visiting the adjacent Entertainment Complex, Water Park or Garden.

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_LEU_GARDEN_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_LEU_GARDEN_CHAPTER_CSCHAIN_PARA_1
Some visitors to the Garden also enjoy refreshments from the adjacent Café.

At {LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}, an adjacent supplied Café can establish a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service if this district has a Conservatory.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_LEU_CONSERVATORY_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_LEU_CONSERVATORY_CHAPTER_CSCHAIN_PARA_1
The Conservatory completes the Garden side of the Bakers' Quarter service chain, much as the Zoo and Ferris Wheel complete the Entertainment and Water Park sides.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_CHAPTER_CSCHAIN_PARA_1
The Café draws on dependable flour from the local Water Mill or Wind Mill and improved Bakers' [ICON_CSC_SPEC] Specialty Materials nearby, turns them into pastries and drinks, and offers that steady flow of refreshments to the growing numbers of visitors to the adjacent Conservatory.

This gives a Citizen the opportunity to take up employment as a Horticulturist in the Garden, tending rare plants, guiding curious visitors, and keeping the living collection healthy enough to become part of the city's public life.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_CHAPTER_HISTORY_PARA_1
Public gardens became more than pleasant green spaces when growing cities had the wealth and leisure to maintain them as destinations. Conservatories added spectacle: rare plants, glasshouse engineering, careful climates, and a steady stream of curious visitors. Cafés made those visits longer and more social, turning a stroll among plants into an afternoon out. The horticulturist is the quiet professional behind that transformation, keeping the living attraction alive while the city learns to treat leisure as part of urban life.

## Conservatory Civilopedia Services
mode: raw

```sql
-- The Conservatory hosts only the Horticulturist. The shared pass reads the
-- updated civic list above for the three Services on the supplier's page.
INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text)
SELECT 'en_US', D.Tag || '_PEDIA', REPLACE(D.Text, '[NEWLINE][NEWLINE]' || S.Text, '')
FROM LocalizedText D JOIN LocalizedText S ON S.Language = D.Language
WHERE D.Language = 'en_US' AND D.Tag = 'LOC_CSC_BAKERS_STAGE_4_EFFECT_GARDEN'
  AND S.Tag = 'LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_DESCRIPTION';

INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text)
VALUES ('en_US', 'LOC_PEDIA_PAGE_BUILDING_LEU_CONSERVATORY_CHAPTER_CSCSERVICES_TITLE', 'Services');

INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text)
SELECT 'en_US', 'LOC_PEDIA_PAGE_BUILDING_LEU_CONSERVATORY_CHAPTER_CSCSERVICES_PARA_1',
       REPLACE(Text, ', a Conservatory', ':[NEWLINE]A Conservatory')
FROM LocalizedText WHERE Language = 'en_US' AND Tag = 'LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_DESCRIPTION';
```
