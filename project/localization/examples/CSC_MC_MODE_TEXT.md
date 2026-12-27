# CSC_MC_MODE_TEXT Example
output: project/localization/examples/generated/CSC_MC_MODE_TEXT.sql
language: en_US

This example is intentionally not loaded by ModBuddy. It demonstrates the
Markdown source format for long `LocalizedText` rows and `UPDATE` overrides.

## LOC_CSC_EXAMPLE_MARKDOWN_ONLY
mode: upsert

This short row demonstrates INSERT OR REPLACE generation. It is only written to the example output file.

## Bakers Stage 2 M&C Override
mode: update
tags: LOC_BUILDING_CSC_BAKERS_WATER_MILL_DESCRIPTION, LOC_BUILDING_CSC_BAKERS_WIND_MILL_DESCRIPTION

- +1 [ICON_Production] Production from every 2 adjacent river edges to the Water Mill, or +1 [ICON_Production] Production from being built on Hills terrain to the Wind Mill.
- +1 [ICON_Food] Food from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- All three yields increase to +2 for an Industry or +3 for a Corporation.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from the local Bakery and Café, providing +1 [ICON_Food] Food to each in return.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from an adjacent Granary, and +1 [ICON_Food] Food in return.
- At Feudalism, a Granary adjacent to a supplied Water Mill or Wind Mill establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_2_SERVICE_NAME} service in the City Center: +10% growth in the city and +1 [ICON_GreatEngineer] Great Engineer point per turn.

## LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION
mode: update

- +1 [ICON_Food] Food from the local Water Mill or Wind Mill, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Food] Food from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- All three yields increase to +2 for an Industry or +3 for a Corporation.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Zoo or Ferris Wheel for every 5 [ICON_Citizen] Citizens in its city, and +1 [ICON_Culture] Culture in return.
- At Urbanization:
- a Zoo adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER_NAME} service in the Entertainment Complex: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Entertainment Complex.
- a Ferris Wheel adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER_NAME} service in the Water Park: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Water Park.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Food] Food and +1 [ICON_Amenities] Amenity to the origin city in return, if the Café is locally supplied and the origin city does not have a Bakers' Quarter.

## LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION_GARDEN
mode: update

- +1 [ICON_Food] Food from the local Water Mill or Wind Mill, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Food] Food from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- All three yields increase to +2 for an Industry or +3 for a Corporation.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Zoo, Ferris Wheel or Conservatory (Leugi's Garden District) for every 5 [ICON_Citizen] Citizens in its city, and +1 [ICON_Culture] Culture in return.
- At Urbanization:
- a Zoo adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER_NAME} service in the Entertainment Complex: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Entertainment Complex.
- a Ferris Wheel adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER_NAME} service in the Water Park: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Water Park.
- a Conservatory adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service in the Garden: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Garden (Leugi).
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Food] Food and +1 [ICON_Amenities] Amenity to the origin city in return, if the Café is locally supplied and the origin city does not have a Bakers' Quarter.
