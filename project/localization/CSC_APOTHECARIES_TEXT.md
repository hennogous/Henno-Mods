# CSC_APOTHECARIES_TEXT
output: Civ Supply Chains/Text/CSC_APOTHECARIES_TEXT.sql
language: en_US

## LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME
Chemistry

## LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME
Gunpowder

## LOC_CSC_APOTHECARIES_STAGE_2_UNLOCK_NAME
Mysticism

### Apothecaries' Quarter

## LOC_DISTRICT_CSC_APOTHECARIES_QUARTER_NAME
Apothecaries' Quarter

## LOC_DISTRICT_CSC_APOTHECARIES_QUARTER_DESCRIPTION
A district in your city specializing in the preparation and sale of medicines.[NEWLINE]{LOC_CSC_QUARTER_COST_PROGRESS}

- +1 [ICON_Production] Production from every 2 adjacent River segments.
- +1 [ICON_Production] Production from each adjacent [ICON_CSC_BASE] Base or [ICON_CSC_SPEC] Specialty Materials resource from this supply chain.
- +1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Holy Site, and +1 [ICON_Faith] Faith in return.
- +1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Commercial Hub, Encampment and Campus, and +1 [ICON_Science] Science in return.

### Historic Moments

## LOC_MOMENT_CSC_SPLENDID_APOTHECARIES
Splendid Apothecaries' Quarter Completed

## LOC_MOMENT_CSC_SPLENDID_APOTHECARIES_DESCRIPTION
Complete your civilization's first Apothecaries' Quarter with a starting adjacency bonus of at least +4 from [ICON_Production] Production and [ICON_Gold] Gold combined.

## LOC_MOMENT_CSC_SPLENDID_APOTHECARIES_INSTANCE_DESCRIPTION
At first light, the herb sellers of {1_CityName} lay out their bundles. By noon, the scent of crushed leaves fills every lane in the quarter.

## LOC_NOTIFICATION_CSC_SPLENDID_APOTHECARIES_SUMMARY
The Apothecaries' Quarter in {1_CityName} earned +{2_Score} [ICON_GLORY_GOLDEN_AGE] Era Score. Select to view this Historic Moment.

## LOC_MOMENT_CSC_THRIVING_APOTHECARIES
Thriving Apothecaries' Quarter

## LOC_MOMENT_CSC_THRIVING_APOTHECARIES_DESCRIPTION
For the first time, have Stage 2, 3 and 4 Services active at the same time in a single Apothecaries' Quarter.

## LOC_MOMENT_CSC_THRIVING_APOTHECARIES_INSTANCE_DESCRIPTION
Three bundles leave the herb garden in {1_CityName}. One is burned as incense, one goes to the surgeon for poultices, and the university takes the last for study.

## LOC_NOTIFICATION_CSC_THRIVING_APOTHECARIES_SUMMARY
All three stages of the Apothecaries' Quarter in {1_CityName} are providing Services. +{2_Score} [ICON_GLORY_GOLDEN_AGE] Era Score. Select to view this Historic Moment.

## LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_NAME
Herbalist

## LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_DESCRIPTION
- +1 [ICON_Science] Science from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from the local Apothecary and Alchemist, providing +1 [ICON_Science] Science to each in return.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Shrine, and +1 [ICON_Faith] Faith in return.
- With Magnus’s Wholesale Trade, a supplied Herbalist can export herbs. Each incoming trade route from a city without a Apothecaries’ Quarter gives the building +1 [ICON_Production] Production and +1 [ICON_Gold] Gold. The origin receives +1 [ICON_Science] Science.
- At {LOC_CSC_APOTHECARIES_STAGE_2_UNLOCK_NAME}, a Shrine adjacent to a supplied Herbalist establishes an {LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Herbalist, and +1 [ICON_Citizen] Citizen slot in the Holy Site.

## LOC_BUILDING_CSC_APOTHECARIES_APOTHECARY_NAME
Apothecary

## LOC_BUILDING_CSC_APOTHECARIES_APOTHECARY_DESCRIPTION
- +1 [ICON_Science] Science from the local Herbalist, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold from each adjacent Armory or Market per [ICON_Citizen] Citizen in its city, and +0.1 [ICON_Science] Science per [ICON_Citizen] Citizen to that city in return.
- With Reyna’s Regional Markets, customers in her city can buy these goods from up to 2 tiles away at the same rates. A supplied Apothecary 2 tiles away also adds its bonuses to an existing Surgeon.
- At {LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME}, an Armory adjacent to a supplied Apothecary establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service in the Encampment: +10 HP healing per turn for friendly units in the city's territory and +1 [ICON_GreatGeneral] Great General point from each adjacent supplied Apothecary, and +1 [ICON_Citizen] Citizen slot in the Encampment.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Science] Science and +1 [ICON_Amenities] Amenity to the origin city in return, if the Apothecary is locally supplied and the origin city does not have an Apothecaries' Quarter.

## LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_NAME
Alchemist

## LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_DESCRIPTION
- +1 [ICON_Science] Science from the local Herbalist, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Science] Science from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent University for every 5 [ICON_Citizen] Citizens in its city, and +1 [ICON_Science] Science in return.
- At {LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME}, a University adjacent to a supplied Alchemist establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service in the Campus: +10% [ICON_Science] Science and +1 [ICON_GreatScientist] Great Scientist point from each adjacent supplied Alchemist, and +1 [ICON_Citizen] Citizen slot in the Campus.
- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Science] Science and +1 [ICON_Amenities] Amenity to the origin city in return, if the Alchemist is locally supplied and the origin city does not have an Apothecaries' Quarter.

## LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME
Incense Bearer

## LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_DESCRIPTION
At {LOC_CSC_APOTHECARIES_STAGE_2_UNLOCK_NAME}, a Shrine adjacent to a supplied Herbalist establishes an {LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Herbalist, and +1 [ICON_Citizen] Citizen slot in the Holy Site.

## LOC_CSC_APOTHECARIES_STAGE_2_CIVIC
- A Shrine adjacent to a supplied Herbalist establishes an {LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Herbalist, and +1 [ICON_Citizen] Citizen slot in the Holy Site.

## LOC_CSC_APOTHECARIES_STAGE_2_CIVIC_APPEND
text-prefix: [NEWLINE][NEWLINE]

- A Shrine adjacent to a supplied Herbalist establishes an {LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Herbalist, and +1 [ICON_Citizen] Citizen slot in the Holy Site.

## LOC_CSC_APOTHECARIES_STAGE_2_EFFECT
+1 [ICON_Faith] Faith from each adjacent Herbalist, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.

At {LOC_CSC_APOTHECARIES_STAGE_2_UNLOCK_NAME}, a Shrine adjacent to a supplied Herbalist establishes an {LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Herbalist, and +1 [ICON_Citizen] Citizen slot in the Holy Site.

## LOC_CSC_APOTHECARIES_STAGE_2_EFFECT_DESCRIPTION
- {LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME}: {1_TotalAmount}% [ICON_Faith] Faith and {2_TotalStack} [ICON_GreatProphet] Great Prophet {3_TotalStackCount : plural 1?point; other?points;}.
- Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Herbalist; other?Herbalists;} [ICON_ARROW] adjacent Shrine.

## LOC_CSC_APOTHECARIES_STAGE_2_EFFECT_DESCRIPTION_NEW
a new {LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service: {1_NewAmount}% [ICON_Faith] Faith, {2_NewStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;} and +1 [ICON_Citizen] Citizen slot in the Holy Site

## LOC_CSC_APOTHECARIES_STAGE_2_EFFECT_DESCRIPTION_INCREASED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service increased: {1_IncreaseAmount}% [ICON_Faith] Faith and {2_IncreasedStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_APOTHECARIES_STAGE_2_EFFECT_DESCRIPTION_DECREASED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} service decreased: {1_DecreaseAmount}% [ICON_Faith] Faith and {2_DecreasedStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_APOTHECARIES_STAGE_2_EFFECT_DESCRIPTION_REMOVED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_NAME} effects deactivated: {1_LostAmount}% [ICON_Faith] Faith and {2_LostStack} [ICON_GreatProphet] Great Prophet {3_StackCount : plural 1?point; other?points;}. The established service and its [ICON_Citizen] Citizen slot remain

## LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME
Surgeon

## LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_DESCRIPTION
At {LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME}, an Armory adjacent to a supplied Apothecary establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service in the Encampment: +10 HP healing per turn for friendly units in the city's territory and +1 [ICON_GreatGeneral] Great General point from each adjacent supplied Apothecary, and +1 [ICON_Citizen] Citizen slot in the Encampment.

## LOC_CSC_APOTHECARIES_STAGE_3_TECH
- An Armory adjacent to a supplied Apothecary establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service in the Encampment: +10 HP healing per turn for friendly units in the city's territory and +1 [ICON_GreatGeneral] Great General point from each adjacent supplied Apothecary, and +1 [ICON_Citizen] Citizen slot in the Encampment.

## LOC_CSC_APOTHECARIES_STAGE_3_TECH_APPEND
text-prefix: [NEWLINE][NEWLINE]

- An Armory adjacent to a supplied Apothecary establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service in the Encampment: +10 HP healing per turn for friendly units in the city's territory and +1 [ICON_GreatGeneral] Great General point from each adjacent supplied Apothecary, and +1 [ICON_Citizen] Citizen slot in the Encampment.

## LOC_CSC_APOTHECARIES_STAGE_3_MARKET_EFFECT
+0.1 [ICON_Science] Science from each adjacent Apothecary per [ICON_Citizen] Citizen in this city, and +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold per [ICON_Citizen] Citizen in return.

## LOC_CSC_APOTHECARIES_STAGE_3_MARKET_EFFECT_APPEND
text-prefix: [NEWLINE][NEWLINE]

{LOC_CSC_APOTHECARIES_STAGE_3_MARKET_EFFECT}

## LOC_CSC_APOTHECARIES_STAGE_3_ARMORY_EFFECT
+0.1 [ICON_Science] Science from each adjacent Apothecary per [ICON_Citizen] Citizen in this city, and +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold per [ICON_Citizen] Citizen in return.

At {LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME}, an Armory adjacent to a supplied Apothecary establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service in the Encampment: +10 HP healing per turn for friendly units in the city's territory and +1 [ICON_GreatGeneral] Great General point from each adjacent supplied Apothecary, and +1 [ICON_Citizen] Citizen slot in the Encampment.

## LOC_CSC_APOTHECARIES_STAGE_3_ARMORY_EFFECT_APPEND
text-prefix: [NEWLINE][NEWLINE]

{LOC_CSC_APOTHECARIES_STAGE_3_ARMORY_EFFECT}

## LOC_CSC_APOTHECARIES_STAGE_3_EFFECT_DESCRIPTION
- {LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME}: {1_TotalAmount} HP healing per turn for friendly units in this city’s territory and {2_TotalStack} [ICON_GreatGeneral] Great General {3_TotalStackCount : plural 1?point; other?points;}.
- Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Apothecary; other?Apothecaries;} [ICON_ARROW] Armory.

## LOC_CSC_APOTHECARIES_STAGE_3_EFFECT_DESCRIPTION_NEW
a new {LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service: {1_NewAmount} HP healing per turn for friendly units in this city’s territory, {2_NewStack} [ICON_GreatGeneral] Great General {3_StackCount : plural 1?point; other?points;} and +1 [ICON_Citizen] Citizen slot in the Encampment

## LOC_CSC_APOTHECARIES_STAGE_3_EFFECT_DESCRIPTION_INCREASED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service increased: {1_IncreaseAmount} HP healing per turn for friendly units in this city’s territory and {2_IncreasedStack} [ICON_GreatGeneral] Great General {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_APOTHECARIES_STAGE_3_EFFECT_DESCRIPTION_DECREASED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} service decreased: {1_DecreaseAmount} HP healing per turn for friendly units in this city’s territory and {2_DecreasedStack} [ICON_GreatGeneral] Great General {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_APOTHECARIES_STAGE_3_EFFECT_DESCRIPTION_REMOVED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_NAME} effects deactivated: {1_LostAmount} HP healing per turn for friendly units in this city’s territory and {2_LostStack} [ICON_GreatGeneral] Great General {3_StackCount : plural 1?point; other?points;}. The established service and its [ICON_Citizen] Citizen slot remain

## LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME
Pharmacologist

## LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_DESCRIPTION
At {LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME}, a University adjacent to a supplied Alchemist establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service in the Campus: +10% [ICON_Science] Science and +1 [ICON_GreatScientist] Great Scientist point from each adjacent supplied Alchemist, and +1 [ICON_Citizen] Citizen slot in the Campus.

## LOC_CSC_APOTHECARIES_STAGE_4_TECH
- A University adjacent to a supplied Alchemist establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service in the Campus: +10% [ICON_Science] Science and +1 [ICON_GreatScientist] Great Scientist point from each adjacent supplied Alchemist, and +1 [ICON_Citizen] Citizen slot in the Campus.

## LOC_CSC_APOTHECARIES_STAGE_4_TECH_APPEND
text-prefix: [NEWLINE][NEWLINE]

- A University adjacent to a supplied Alchemist establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service in the Campus: +10% [ICON_Science] Science and +1 [ICON_GreatScientist] Great Scientist point from each adjacent supplied Alchemist, and +1 [ICON_Citizen] Citizen slot in the Campus.

## LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT
+1 [ICON_Science] Science from each adjacent Alchemist for every 5 [ICON_Citizen] Citizens in this city, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.

At {LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME}, a University adjacent to a supplied Alchemist establishes a {LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service in the Campus: +10% [ICON_Science] Science and +1 [ICON_GreatScientist] Great Scientist point from each adjacent supplied Alchemist, and +1 [ICON_Citizen] Citizen slot in the Campus.

## LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT_APPEND
text-prefix: [NEWLINE][NEWLINE]

{LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT}

## LOC_CSC_APOTHECARIES_STAGE_4_EFFECT_DESCRIPTION
- {LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME}: {1_TotalAmount}% [ICON_Science] Science and {2_TotalStack} [ICON_GreatScientist] Great Scientist {3_TotalStackCount : plural 1?point; other?points;}.
- Supply Chain: {3_TotalStackCount} supplied {3_TotalStackCount : plural 1?Alchemist; other?Alchemists;} [ICON_ARROW] adjacent University.

## LOC_CSC_APOTHECARIES_STAGE_4_EFFECT_DESCRIPTION_NEW
a new {LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service: {1_NewAmount}% [ICON_Science] Science, {2_NewStack} [ICON_GreatScientist] Great Scientist {3_StackCount : plural 1?point; other?points;} and +1 [ICON_Citizen] Citizen slot in the Campus

## LOC_CSC_APOTHECARIES_STAGE_4_EFFECT_DESCRIPTION_INCREASED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service increased: {1_IncreaseAmount}% [ICON_Science] Science and {2_IncreasedStack} [ICON_GreatScientist] Great Scientist {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_APOTHECARIES_STAGE_4_EFFECT_DESCRIPTION_DECREASED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} service decreased: {1_DecreaseAmount}% [ICON_Science] Science and {2_DecreasedStack} [ICON_GreatScientist] Great Scientist {3_StackCount : plural 1?point; other?points;}

## LOC_CSC_APOTHECARIES_STAGE_4_EFFECT_DESCRIPTION_REMOVED
{LOC_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_NAME} effects deactivated: {1_LostAmount}% [ICON_Science] Science and {2_LostStack} [ICON_GreatScientist] Great Scientist {3_StackCount : plural 1?point; other?points;}. The established service and its [ICON_Citizen] Citizen slot remain

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCBASE_TITLE
Base Materials

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCBASE_PARA_1
- [ICON_BULLET] [ICON_RESOURCE_COCOA] Cocoa
- [ICON_BULLET] [ICON_RESOURCE_COFFEE] Coffee
- [ICON_BULLET] [ICON_RESOURCE_INCENSE] Incense
- [ICON_BULLET] [ICON_RESOURCE_OLIVES] Olives
- [ICON_BULLET] [ICON_RESOURCE_SPICES] Spices
- [ICON_BULLET] [ICON_RESOURCE_TEA] Tea
- [ICON_BULLET] [ICON_RESOURCE_TOBACCO] Tobacco

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCSPEC_TITLE
Specialty Materials

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCSPEC_PARA_1
- [ICON_BULLET] [ICON_RESOURCE_COPPER] Copper
- [ICON_BULLET] [ICON_RESOURCE_IRON] Iron
- [ICON_BULLET] [ICON_RESOURCE_MERCURY] Mercury
- [ICON_BULLET] [ICON_RESOURCE_SILVER] Silver

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCGOODS_TITLE
Goods Providers

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_CSCSALES_TITLE
Sales Districts

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_HISTORY_PARA_1
A street of apothecaries could be recognized by its smells. A visitor might pass baskets of bark and roots drying in the sun, then catch the scent of rose water from a still in a back room. Fresh flowers came in from gardens just outside the walls. A few streets away, a merchant might be opening a chest of frankincense that had spent months on the road from southern Arabia. Both deliveries had customers waiting for them.

## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_APOTHECARIES_QUARTER_CHAPTER_HISTORY_PARA_2
In the Apothecaries' Quarter, the shops that dealt in fragrant woods and resins supplied the city's shrines as well as its sickrooms. An apothecary might spend the morning blending incense for a procession and the afternoon filling a surgeon's chest for a long voyage. A scholar might take an interest in the very plant whose dried leaves the shop sold by the ounce. In cities with a university, a short walk could take a curious apprentice from the shop counter to a garden where the plant grew, with its flowers, fruit and roots all intact.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_HERBALIST_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_HERBALIST_CHAPTER_CSCHAIN_PARA_1
The Herbalist sorts the plants brought in from nearby improvements. Dried leaves and fragrant oils go to the Shrine, while the Apothecary and Alchemist buy prepared ingredients close to home.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_HERBALIST_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_HERBALIST_CHAPTER_HISTORY_PARA_1
A flowering plant is a good deal easier to recognize than a handful of its dried roots. For an herbalist who bought from gatherers at the town gate, the difference mattered. A familiar name might refer to two different plants in neighboring valleys, while a single plant could acquire several names on its way to market. Knowing where a specimen grew and when it had been gathered helped a buyer judge what lay in the basket.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_HERBALIST_CHAPTER_HISTORY_PARA_2
One way to settle a dispute over names was to grow the plants side by side. In 1545 the Venetian Senate authorized a garden at the University of Padua where students could examine medicinal plants from across the republic's territories. Such gardens gave teachers and students a living counterpart to the illustrated herbals they consulted. They also made a fine place to learn just how much of a plant's identity could disappear between the hillside and the herbalist's shelf.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_APOTHECARY_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_APOTHECARY_CHAPTER_CSCHAIN_PARA_1
The Apothecary buys prepared ingredients from the Herbalist. The Market brings a steady stream of customers, while an adjacent Armory connects the shop to the people who care for the garrison.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_APOTHECARY_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_APOTHECARY_CHAPTER_HISTORY_PARA_1
In an Arabic manuscript dated 1224, a man stirs a cauldron of honey and water, a golden cup poised in his other hand. His customer sits close enough to watch. The illustration accompanies a much older Greek work on medicinal substances by Dioscorides. For all the distance the text had traveled, the scene would have been familiar to anyone who had watched an apothecary at work in a market stall.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_APOTHECARY_CHAPTER_HISTORY_PARA_2
An order for a fleet presented quite a different problem. In London, apothecaries secured a charter separating them from the grocers in 1617. Their society opened a laboratory at its hall in 1672, and in 1705 a company formed there to supply the Royal Navy. Medicines from the hall even sailed with Captain Cook. Few customers at a neighborhood shop had quite so long to wait before they could come back for a refill.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_ALCHEMIST_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_ALCHEMIST_CHAPTER_CSCHAIN_PARA_1
The Alchemist combines the Herbalist’s stock with minerals from nearby improvements. A neighboring University provides scholars and students eager to compare the results of each experiment.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_ALCHEMIST_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_ALCHEMIST_CHAPTER_HISTORY_PARA_1
An alchemist's workshop could occupy a room in a prince's palace or a corner of a family kitchen. A furnace, a supply of fuel and a collection of glass vessels put some experiments beyond the means of most households. A small still was another matter. The same apparatus that produced scented waters from a garden's flowers could earn its owner a living making perfumes and medicines.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_ALCHEMIST_CHAPTER_HISTORY_PARA_2
Metals posed a different set of puzzles. A coppersmith knew how the surface of a vessel changed in the fire. An assayer could tell a merchant how much silver a piece of ore contained. Alchemists drew on the experience of both trades, sometimes in the hope of making gold, sometimes in pursuit of a medicine. Even a patron skeptical of the first ambition might be willing to pay for a reliable judgment on the value of a mine.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_ALCHEMIST_CHAPTER_HISTORY_PARA_3
When the Ashmolean Museum opened at Oxford in 1683, visitors could admire the collection upstairs while a chemical laboratory occupied part of the basement. The building also had space for lectures. It was an arrangement that would have pleased many an alchemist. A scholar could describe a remarkable change of color to an audience and then go downstairs to see if the substance would oblige a second time.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_CHAPTER_CSCHAIN_PARA_1
An adjacent Herbalist supplies the Shrine with aromatic resins and leaves.

The Incense Bearer tends the burner during worship, contributing to Faith and the emergence of Great Prophets.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE_CHAPTER_HISTORY_PARA_1
In ancient Egypt, an incense bearer could offer a god a gift in the palm of a metal hand. Some temple censers took the shape of an outstretched arm, with a little cup for the incense and a falcon's head at the other end. The gesture echoed the hieroglyph for giving. A few grains of resin from a merchant's stores were enough to fill a sanctuary with the scent of the offering.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_CHAPTER_CSCHAIN_PARA_1
The Apothecary prepares supplies for the adjacent Armory.

The Surgeon cares for friendly units in the city’s territory and supports the work of Great Generals.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE_CHAPTER_HISTORY_PARA_1
When the Mary Rose sank in 1545, she took her surgeon's medicine chest with her. Centuries later, the wreck yielded nine wooden containers that still held ointments, along with spatulas and a supply of peppercorns. The contents give some idea of the everyday work of a military surgeon. A ship's company needed someone to tend to its ordinary ailments throughout a voyage, even if the ship never fired a shot.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_CHAPTER_CSCHAIN_PARA_1
The Alchemist supplies the adjacent University with preparations for study.

The Pharmacologist compares their effects, advancing Science and helping Great Scientists emerge.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_CHAPTER_HISTORY_TITLE
Historical Context

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE_CHAPTER_HISTORY_PARA_1
An apothecary could tell a student which plant a medicine came from. What happened to the medicine once it entered the body was a question for the pharmacologist. In 1847 Rudolf Buchheim established a laboratory at the University of Tartu to investigate questions of this kind. There, students trained in chemistry and medicine could compare the effects of different substances and put the claims of a well-thumbed handbook to the test.

## Material Civilopedia entries
mode: raw

```sql
CREATE TEMP TABLE CSC_ApothecaryMaterials (Material TEXT PRIMARY KEY, Role TEXT, Label TEXT);
INSERT INTO CSC_ApothecaryMaterials (Material, Role, Label) VALUES
    ('RESOURCE_COCOA', 'BASE', 'Cocoa'),
    ('RESOURCE_COFFEE', 'BASE', 'Coffee'),
    ('RESOURCE_INCENSE', 'BASE', 'Incense'),
    ('RESOURCE_OLIVES', 'BASE', 'Olives'),
    ('RESOURCE_SPICES', 'BASE', 'Spices'),
    ('RESOURCE_TEA', 'BASE', 'Tea'),
    ('RESOURCE_TOBACCO', 'BASE', 'Tobacco'),
    ('RESOURCE_COPPER', 'SPEC', 'Copper'),
    ('RESOURCE_IRON', 'SPEC', 'Iron'),
    ('RESOURCE_MERCURY', 'SPEC', 'Mercury'),
    ('RESOURCE_SILVER', 'SPEC', 'Silver');

INSERT OR IGNORE INTO LocalizedText (Language, Tag, Text)
SELECT 'en_US', 'LOC_PEDIA_' || CASE WHEN Material LIKE 'FEATURE_%' THEN 'FEATURES' ELSE 'RESOURCES' END || '_PAGE_' || Material || '_CHAPTER_CSCQUAR_TITLE', 'Supply Chains'
FROM CSC_ApothecaryMaterials;

-- Preserve earlier Quarters and insert this entry under its material class.
CREATE TEMP VIEW CSC_ApothecaryChapters AS
SELECT 'LOC_PEDIA_' || CASE WHEN Material LIKE 'FEATURE_%' THEN 'FEATURES' ELSE 'RESOURCES' END || '_PAGE_' || Material || '_CHAPTER_CSCQUAR_PARA_1' AS Page,
       CASE Role WHEN 'BASE' THEN '[ICON_CSC_BASE] Base Materials:' ELSE '[ICON_CSC_SPEC] Specialty Materials:' END AS Heading,
       '[ICON_BULLET] [ICON_APOTHECARIES] Apothecaries'' Quarter' AS Bullet
FROM CSC_ApothecaryMaterials;
INSERT OR IGNORE INTO LocalizedText (Language, Tag, Text)
SELECT 'en_US', Page, Heading || '[NEWLINE][NEWLINE]' || Bullet FROM CSC_ApothecaryChapters;

UPDATE LocalizedText
SET Text = (SELECT CASE WHEN instr(Text, Heading) > 0
    THEN replace(Text, Heading || '[NEWLINE][NEWLINE]', Heading || '[NEWLINE][NEWLINE]' || Bullet || '[NEWLINE]')
    ELSE Text || '[NEWLINE][NEWLINE]' || Heading || '[NEWLINE][NEWLINE]' || Bullet END
    FROM CSC_ApothecaryChapters WHERE Page = Tag)
WHERE Language = 'en_US' AND Tag IN (SELECT Page FROM CSC_ApothecaryChapters) AND instr(Text, '[ICON_APOTHECARIES]') = 0;
DROP VIEW CSC_ApothecaryChapters;
DROP TABLE CSC_ApothecaryMaterials;
```

## Customer buildings and districts
mode: raw

```sql
CREATE TEMP TABLE CSC_ApothecaryPartners (Prefix TEXT PRIMARY KEY, Overview TEXT);
INSERT INTO CSC_ApothecaryPartners (Prefix, Overview) VALUES
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_HOLY_SITE_CHAPTER_CSCHAIN_', '+1 [ICON_Faith] Faith from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. A Shrine can establish an Incense Bearer at {LOC_CSC_APOTHECARIES_STAGE_2_UNLOCK_NAME}.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_LAVRA_CHAPTER_CSCHAIN_', '+1 [ICON_Faith] Faith from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. A Shrine can establish an Incense Bearer at {LOC_CSC_APOTHECARIES_STAGE_2_UNLOCK_NAME}.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_COMMERCIAL_HUB_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. The Market buys medicines from the Apothecary.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_SUGUBA_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. The Market buys medicines from the Apothecary.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_ENCAMPMENT_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. An Armory can establish a Surgeon at {LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME}.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_IKANDA_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. An Armory can establish a Surgeon at {LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME}.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_THANH_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. An Armory can establish a Surgeon at {LOC_CSC_APOTHECARIES_STAGE_3_UNLOCK_NAME}.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CAMPUS_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. A University can establish a Pharmacologist at {LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME}.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_SEOWON_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. A University can establish a Pharmacologist at {LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME}.'),
    ('LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_OBSERVATORY_CHAPTER_CSCHAIN_', '+1 [ICON_Science] Science from each adjacent Apothecaries'' Quarter, and +1 [ICON_Gold] Gold in return. A University can establish a Pharmacologist at {LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME}.'),
    ('LOC_PEDIA_BUILDINGS_PAGE_BUILDING_ARMORY_CHAPTER_CSCHAIN_', 'The garrison relies on supplies from local shops.'),
    ('LOC_PEDIA_BUILDINGS_PAGE_BUILDING_SHRINE_CHAPTER_CSCHAIN_', 'The Herbalist prepares incense for worship.'),
    ('LOC_PEDIA_BUILDINGS_PAGE_BUILDING_UNIVERSITY_CHAPTER_CSCHAIN_', 'Students compare preparations supplied by the Alchemist.'),
    ('LOC_PEDIA_BUILDINGS_PAGE_BUILDING_MADRASA_CHAPTER_CSCHAIN_', 'Students compare preparations supplied by the Alchemist.'),
    ('LOC_PEDIA_BUILDINGS_PAGE_BUILDING_ALCHEMICAL_SOCIETY_CHAPTER_CSCHAIN_', 'Students compare preparations supplied by the Alchemist.'),
    ('LOC_PEDIA_BUILDINGS_PAGE_BUILDING_NAVIGATION_SCHOOL_CHAPTER_CSCHAIN_', 'Students compare preparations supplied by the Alchemist.');
INSERT OR IGNORE INTO LocalizedText (Language, Tag, Text)
SELECT 'en_US', Prefix || 'TITLE', 'Supply Chains' FROM CSC_ApothecaryPartners;

INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text)
SELECT 'en_US', Prefix || 'PARA_1', COALESCE(L.Text || '[NEWLINE][NEWLINE]', '') || Overview
FROM CSC_ApothecaryPartners P LEFT JOIN LocalizedText L ON L.Tag = P.Prefix || 'PARA_1' AND L.Language = 'en_US'
WHERE L.Text IS NULL OR instr(L.Text, P.Overview) = 0;
DROP TABLE CSC_ApothecaryPartners;
```
