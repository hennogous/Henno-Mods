# CSC_MC_MODE_TEXT
output: Civ Supply Chains/Text/CSC_MC_MODE_TEXT.sql
language: en_US

M&C Industry/Corporation wording only. Specialty Products text moved to Taxes And Politics.

## Bakers Stage 2 M&C Override
mode: update
tags: LOC_BUILDING_CSC_BAKERS_WATER_MILL_DESCRIPTION, LOC_BUILDING_CSC_BAKERS_WIND_MILL_DESCRIPTION

- +1 [ICON_Production] Production from every 2 adjacent River segments to the Water Mill, or +1 [ICON_Production] Production from being built on Hills terrain to the Wind Mill.
- +1 [ICON_Food] Food from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- All three yields increase to +2 for an Industry or +3 for a Corporation.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from the local Bakery and Café, providing +1 [ICON_Food] Food to each in return.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from an adjacent Granary, and +1 [ICON_Food] Food in return.
- With Magnus’s Wholesale Trade, a supplied Mill can export flour. Each incoming trade route from a city without a Bakers’ Quarter gives the building +1 [ICON_Production] Production and +1 [ICON_Gold] Gold. The origin receives +1 [ICON_Food] Food.
- At Feudalism, a Granary adjacent to a supplied Water Mill or Wind Mill establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_2_SERVICE_NAME} service in the City Center. The Storekeeper grants +1 [ICON_Food] Food to the Granary for each [ICON_CSC_BASE] Base Materials improvement supplying the Mill, up to +3 [ICON_Food] Food, and +1 [ICON_GreatEngineer] Great Engineer point per turn. Additional suppliers reached through Liang’s Putting-Out System count towards the cap.

## LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION
mode: update

- +1 [ICON_Food] Food from the local Water Mill or Wind Mill, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Food] Food from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- All three yields increase to +2 for an Industry or +3 for a Corporation.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Zoo or Ferris Wheel for every 5 [ICON_Citizen] Citizens in its city, and +1 [ICON_Culture] Culture in return.
- At {LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}:
- a Zoo adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER_NAME} service in the Entertainment Complex: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Entertainment Complex.
- a Ferris Wheel adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER_NAME} service in the Water Park: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Water Park.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Food] Food and +1 [ICON_Amenities] Amenity to the origin city in return, if the Café is locally supplied and the origin city does not have a Bakers' Quarter.

## LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION_GARDEN
mode: update

- +1 [ICON_Food] Food from the local Water Mill or Wind Mill, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Food] Food from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- All three yields increase to +2 for an Industry or +3 for a Corporation.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Zoo, Ferris Wheel or Conservatory (Leugi) for every 5 [ICON_Citizen] Citizens in its city, and +1 [ICON_Culture] Culture in return.
- At {LOC_CSC_BAKERS_STAGE_4_UNLOCK_NAME}:
- a Zoo adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER_NAME} service in the Entertainment Complex: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Entertainment Complex.
- a Ferris Wheel adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER_NAME} service in the Water Park: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatEngineer] Great Engineer point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Water Park.
- a Conservatory (Leugi) adjacent to a supplied Café establishes a {LOC_BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN_NAME} service in the Garden: +2 [ICON_Tourism] Tourism and +1 [ICON_GreatArtist] Great Artist point from each adjacent supplied Café, and +1 [ICON_Citizen] Citizen slot in the Garden.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Food] Food and +1 [ICON_Amenities] Amenity to the origin city in return, if the Café is locally supplied and the origin city does not have a Bakers' Quarter.
