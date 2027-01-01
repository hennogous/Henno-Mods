# CSC_QUARTERS_TEXT
output: Civ Supply Chains/Text/CSC_QUARTERS_TEXT.sql
language: en_US

<!--
Use design/index.md and design/supply-chain-framework.md for the reading order.
Keep the in-game introduction in third person. Omit web navigation, galleries
and schematic instructions. Register each native chapter in CSC_QUARTERS_PEDIA.md.
Use one Markdown list item per game line. The bullet icon marks a main point;
plain continuation lines and paragraph breaks keep related details together.
-->

## LOC_PEDIA_CONCEPTS_PAGEGROUP_CSC_SUPPLY_CHAINS_NAME
Civ Supply Chains

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_TITLE
Mod Design Overview

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_1
Sid Meier's Civilization VI is great at plotting out the overall arc of an empire's history, from Antiquity to the Information Age. What it lacks though, is a good vocabulary to tell the smaller stories that add all the immersive flavour along the way.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_2
For instance: improving a wheat resource on a tile gives all of the benefits of that decision at once, with the effect only visible as growth in the city. There are very few tools for the player to tell the story of what happens to the crops produced on that wheat farm, the effect on the local economy, until it ultimately leads to growth in the city. This is where games like the Anno series have a more complex economic gameplay.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_3
This mod grows the just-one-more-turn feeling of Civ with a toolbox for telling many more small stories. A local forest turning into ships for exploring the globe, and even string instruments in the Bolshoi Theater. Or a cotton plantation and some gold thread driving a thriving textiles industry supplying the local clergy with vestments.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_4
In a sense, the mod is inspired by the Industry and Corporations concepts in the Monopolies & Corporations (M&C) game mode, which is optional but recommended when playing with this mod. The mod however reworks some concepts and goes to a deeper level of complexity by introducing structured supply chains in Quarter districts for 8 industries:

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_5
- [ICON_Bullet] Baking
- [ICON_Bullet] Textiles
- [ICON_Bullet] Medicine
- [ICON_Bullet] Masonry (upcoming)
- [ICON_Bullet] Woodworking (upcoming)
- [ICON_Bullet] Metalworking (upcoming)
- [ICON_Bullet] Jewelry (upcoming)
- [ICON_Bullet] Brewing (upcoming)

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_TITLE
Supply Chain Framework

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_PARA_1
Each industry supply chain follows a structured progression with 5 distinct stages:

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_PARA_2
- 1. Materials extraction
- 2. Intermediate goods processing
- 3. Consumer goods production
- 4. Specialty goods production
- 5. Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_PARA_3
This structure is the basis for understanding the mechanics of the entire mod. While there are some thematic variations in how this framework is implemented, it's about 80% consistent across the 8 Quarters.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_TITLE
Adjacencies & Transactions

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ADJACENCIES_TITLE
Adjacencies

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ADJACENCIES_PARA_1
In order to simplify gameplay with this mod later on, many strategic decisions have been frontloaded into the placement of Quarters. This is the main reason for the extensive use of adjacencies to guide players to place their Quarters adjacent to resources that feed the supply chain (stage 1), as well as the districts with which each Quarter later interacts.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ADJACENCIES_PARA_2
[ICON_Exclamation] Adjacencies from specific resources employ a custom adjacency system that allows for more granular control of adjacencies than the standard game allows. This system is based on Ruivo's excellent [COLOR:DarkBlue]Modular Adjacency Bonuses[ENDCOLOR] mod, so a big thanks to them for their support and excellent work!

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ADJACENCIES_PARA_3
Policies such as [COLOR:DarkBlue]Town Charters[ENDCOLOR] can double the adjacency bonuses a district receives from Quarters.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ADJACENCIES_PARA_4
This adjacency-driven configuration then sets up the more detailed transactions between supply chain actors that unfold as the player progresses through the build trees of the respective districts, as well as the tech / civic trees. Decisions in the middle part of the gameplay of the mod (stages 2-4) are therefore mostly driven by opportunity cost, prioritisation of further investment in Quarters, along with specialist management, rather than detailed micro-management of transactions for each Quarter in a potentially wide empire.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_TITLE
Transactions

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_PARA_1
The mod introduces the concept of a transaction as an atomic pattern for the yields provided by an interaction between adjacent actors in a supply chain, and is an abstract modelling of the concepts of Supply, Demand and Payment.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_PARA_2
[COLOR:DarkBlue]Seller[ENDCOLOR] — A building or improvement that produces and sells goods or Materials.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_PARA_3
[COLOR:DarkBlue]Customer[ENDCOLOR] (also called the [COLOR:DarkBlue]Buyer[ENDCOLOR]) — A building that purchases goods or Materials, either as an end-consumer or to process them further before acting as a Seller of its output.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_PARA_4
[COLOR:DarkBlue]Demand[ENDCOLOR] is driven by the Customer, and flows backward in the supply chain. Implemented as a [ICON_Production] Production yield bonus to the Seller, representing increased effort to meet demand.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_PARA_5
[COLOR:DarkBlue]Supply[ENDCOLOR] is the output of the Seller's response to demand, i.e. the goods produced through that increased production, flowing forward in the supply chain. Implemented as a yield bonus to the Customer — mostly the Quarter's main yield, representing the value created by the supplied goods, but sometimes a more appropriate thematic yield.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_PARA_6
[COLOR:DarkBlue]Payment[ENDCOLOR] for provided Supply is implemented as a [ICON_Gold] Gold yield bonus to the Seller.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_TITLE
Stage 1: Materials extraction

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_CONTENT_TITLE
Resources & Improvements

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_CONTENT_PARA_1
- [ICON_Bullet] Stage 1 of supply chains consists of standard game improvements (e.g. Wheat Farms, Cotton Plantations and Lumber Mills) that extract Materials from resources or features on the map, and sell them as inputs to stage 2 and 4 buildings.
- [ICON_Bullet] Materials mapped to supply chains are classified as either [ICON_CSC_BASE] Base Materials or [ICON_CSC_SPEC] Specialty Materials.

- [ICON_Bullet] Standard game bonus resources in scope have mostly been classified as [ICON_CSC_BASE] Base Materials, while standard game luxury resources can be either a [ICON_CSC_BASE] Base Material or a [ICON_CSC_SPEC] Specialty Material, depending on their role in the specific supply chain.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Some resources may be a [ICON_CSC_BASE] Base Material in one supply chain, and a [ICON_CSC_SPEC] Specialty Material in another.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Standard game luxuries retain their standard [ICON_Amenities] Amenity effects, with Quarters offering supplementary local / regional amenities to provide further happiness management options.

- [COLOR:DarkBlue]Local supply[ENDCOLOR]
- Some supply chain effects require that the buildings have their own local supply of Materials in order to act as reliable goods producers. Stages 2 and 3 need an adjacent improved [ICON_CSC_BASE] Base Material to count as supplied, while a Stage 4 also needs an adjacent improved [ICON_CSC_SPEC] Specialty Material.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_CONTENT_PARA_2
[ICON_Exclamation] A "[COLOR:DarkBlue]supplied Bakery[ENDCOLOR]" is therefore a Bakery that has an improved Wheat Farm adjacent to it. Since the Water Mill / Wind Mill is a prerequisite for constructing the Bakery, this will result in a fully functioning chain from Wheat Farm, to Mill, to Bakery.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_DEMAND_TITLE
Transactions

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_DEMAND_PARA_1
- [ICON_Bullet] [ICON_CSC_BASE] Base Materials improvements: +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent stage 2 building, and +1 of the Quarter's main yield in return.
- [ICON_Bullet] [ICON_CSC_SPEC] Specialty Materials improvements: +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent stage 4 building, and +1 of the Quarter's main yield in return.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_MONOPOLIES_TITLE
Monopolies & Corporations

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_MONOPOLIES_PARA_1
- [ICON_Bullet] When the Monopolies & Corporations game mode is enabled, a mod setting becomes available (on by default) that removes city-wide bonuses from Industry and Corporations improvements, as these bonuses are replaced by the effects of the Quarters.
- [ICON_Bullet] With this setting enabled, Industries and Corporations now serve as highly productive and profitable sources of [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials to Quarters instead: all three yields from transactions with Materials improvements increase to +2 for an Industry or +3 for a Corporation.
- [ICON_Bullet] [ICON_Tourism] Tourism from resource Monopolies remains unchanged by this mod, regardless of whether the resource is used by a Quarter or not.

## LOC_CSC_QUARTER_FIRST_CONSTRUCTION
No [ICON_Production] Production penalty from other Quarters in this city.

## LOC_CSC_QUARTER_CONSTRUCTION_PENALTY
{1_rate}% [ICON_Production] Production towards construction because this city has {2_count} other {2_count : plural 1?Quarter; other?Quarters;}. The listed cost stays the same.

## LOC_CSC_QUARTER_CONSTRUCTION_TITLE
Quarter construction

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONTENT_TITLE
Stages 2–4: Quarters

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONTENT_PARA_1
- [ICON_Bullet] Stages 2, 3 and 4 of supply chains are implemented as buildings inside of 8 new districts called Quarters, each dedicated to the goods supply chain of a specific industry, e.g. Baking or Textiles.
- [ICON_Bullet] All Quarters unlock at Craftsmanship and have a maintenance cost of 1 [ICON_Gold] Gold.
- [ICON_Bullet] Each city can build one Quarter of each type, and each Quarter consumes a district slot.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONSTRUCTION_TITLE
Construction cost

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONSTRUCTION_PARA_1
- [ICON_Bullet] On Standard speed, the first Quarter in each city costs 60 [ICON_Production] Production. Each additional Quarter in that city takes 30 more [ICON_Production] Production to build than the previous one, before other bonuses.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Only the number of Quarters in that city matters. The game era, build order and Quarters in other cities have no effect.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The city builds each additional Quarter more slowly. The listed cost stays the same, as do purchase prices in [ICON_Gold] Gold or [ICON_Faith] Faith.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_YIELDS_TITLE
Yields & Specialists

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_YIELDS_PARA_1
- [ICON_Bullet] While all Quarters gain [ICON_Production] Production and [ICON_Gold] Gold yields from their activities, each Quarter has a main yield focus, e.g. [ICON_Food] Food for the Bakers' Quarter.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Buildings in the Quarter will provide this yield type as their main value proposition, although there is some thematic variance representing a part of the industry's evolution through the ages.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Specialists provide the base yield of the Quarter, as well as a thematic yield.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_PLACEMENT_TITLE
Planning a Quarter

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_PLACEMENT_PARA_1
Quarters interact with upstream and downstream links in their supply chain in two steps:

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_ADJACENCIES_TITLE
1. Adjacencies

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_ADJACENCIES_PARA_1
Adjacency bonuses are initially used to abstractly represent the interaction between the Quarter and other game elements that are adjacent to it.
- [ICON_Bullet] These flat yields help small cities and reflect the Quarter's potential for production and trade.
- [ICON_Bullet] District adjacencies are bi-directional in order to guide the placement of both the Quarter and other districts, as adjacent districts are key to productive Quarters once the later stages of the supply chain are constructed.

- [ICON_Bullet] +1 [ICON_Production] Production from every 2 adjacent River segments. The Bakers' Quarter requires a Water Mill for this bonus, while a Wind Mill grants +1 [ICON_Production] Production on Hills instead.
- [ICON_Bullet] +1 [ICON_Production] Production from each adjacent [ICON_CSC_BASE] Base or [ICON_CSC_SPEC] Specialty Materials resource in this supply chain.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Both improved and unimproved resources count.

- [ICON_Bullet] +1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Sales District, and +1 of the Quarter's main yield in return.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The [ICON_Gold] Gold represents a guild's charter fee. The return yield can vary with the goods sold. For example, a Harbor receives +1 [ICON_Production] Production from the Tailors' Quarter.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The Commercial Hub is a [ICON_CSC_SALES] Sales District for every Quarter because the Market buys all consumer goods. Unique districts count as the districts they replace.

- [COLOR:DarkBlue]With City Lights[ENDCOLOR]:
- [ICON_Bullet] +1 [ICON_Production] Production from each adjacent [ICON_CSC_GOODS] Rural Community, and +1 of the Quarter's main yield in return.
- [ICON_Bullet] +1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Urban Borough, and +1 of the Quarter's main yield in return.

- [ICON_Bullet] +1 [ICON_Production] Production from each adjacent Quarter that supplies goods this Quarter needs, and +1 [ICON_Gold] Gold in return.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_RELATIONSHIPS_TITLE
2. Transactions

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_RELATIONSHIPS_PARA_1
Transactions between actors (suppliers, processors and customers) in the supply chain are then used as the basis for more detailed relationships, and are generally implemented as yields on adjacent buildings that are part of the transaction.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_RELATIONSHIPS_PARA_2
Adjacent buildings can trade without improved materials. Stage 2 buildings buy from adjacent [ICON_CSC_BASE] Base Materials improvements. Stage 4 buildings buy from adjacent [ICON_CSC_SPEC] Specialty Materials improvements. [COLOR:DarkBlue]Liang’s Putting-Out System[ENDCOLOR] extends both purchases to two tiles. The requirements for local supply stay the same. Services and [ICON_TradeRoute] Trade Route bonuses require supply.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_TAB_NAME
Stage 2 · Intermediary goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_CONTENT_TITLE
Stage 2 – Intermediary goods building

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_CONTENT_PARA_1
Procures various [ICON_CSC_BASE] Base Materials from stage 1 suppliers and processes those into intermediary goods (e.g. flour, textiles) to sell to customers. These customers could be both downstream actors in its supply chain for further processing (stages 3 and 4), as well as consumers for direct use.
- [ICON_Bullet] Stage 2 buildings unlock with appropriate technologies or civics.
- [ICON_Bullet] Low construction and maintenance cost.
- [ICON_Bullet] Provide flat yields from transactions with other supply chain actors, and are designed to support smaller cities by exploiting resources on the map, benefiting wide play.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_INPUTS_TITLE
Material inputs

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_INPUTS_PARA_1
- [ICON_Bullet] +1 of the Quarter's main yield from each adjacent [ICON_CSC_BASE] Base Materials improvement in this supply chain, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] In [COLOR:DarkBlue]Monopolies & Corporations[ENDCOLOR], all three yields increase to +2 for an Industry or +3 for a Corporation.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_PROCESSING_TITLE
Processing and yields

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_PROCESSING_PARA_1
The stage 2 building processes these materials into intermediary goods. Maintenance costs 2 [ICON_Gold] Gold per turn.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_SALES_TITLE
Customers and Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_SALES_PARA_1
Stage 2 buildings sell intermediary goods to local producers and adjacent customers. A Water Mill or Wind Mill can supply only one Granary.

- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from the local stage 3 and stage 4 buildings, providing +1 of the Quarter's main yield to each in return.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] [COLOR:DarkBlue]Magnus’s Division of Labour[ENDCOLOR] adds 2 [ICON_Production] Production to the stage 2 building for each of these sales.

- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent customer building, and +1 of the customer's designated yield in return.

- [ICON_Bullet] At the required technology or civic, a customer adjacent to a supplied stage 2 building establishes a [COLOR:DarkBlue]Service[ENDCOLOR].
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The Service grants its benefit and adds one [ICON_Citizen] Citizen slot unless the host is the City Center.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The Service also provides +1 Great Person point per turn of the relevant type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_SALES_PARA_2
A [COLOR:DarkBlue]Storekeeper[ENDCOLOR] also lets the Mill sell flour to incoming domestic and international Traders from cities without a Bakers’ Quarter. Each sale gives the Mill +1 [ICON_Production] Production and +1 [ICON_Gold] Gold and the origin city +1 [ICON_Food] Food. Flour is an intermediary good. It provides no [ICON_Amenities] Amenity and does not count towards policies or research objectives for finished goods.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_TAB_NAME
Stage 3 · Consumer goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_CONTENT_TITLE
Stage 3 – Consumer goods building

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_CONTENT_PARA_1
Procures intermediary goods from a stage 2 supplier in the Quarter, and processes those into consumer goods (e.g. Bakery, Tailor, Carpenter) ready for sale to the general city population.
- [ICON_Bullet] Most stage 3 buildings unlock at Guilds, with some thematic variation.
- [ICON_Bullet] Requires a stage 2 (intermediary goods) building in the Quarter.
- [ICON_Bullet] Medium construction and maintenance cost.
- [ICON_Bullet] These buildings provide the dual benefit of a minor flat yield, as well as a yield that scales with each [ICON_Citizen] Citizen in the city, good for growing cities.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_INPUTS_TITLE
Intermediary goods inputs

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_INPUTS_PARA_1
- [ICON_Bullet] +1 of the Quarter's main yield from the local stage 2 building, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_PROCESSING_TITLE
Processing and specialists

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_PROCESSING_PARA_1
Processes intermediary goods into consumer goods in two ways:
- [ICON_Bullet] Processing the intermediary goods supplied by the stage 2 building at a cost of 2 [ICON_Gold] Gold per turn in maintenance.
- [ICON_Bullet] Adding +1 [ICON_Citizen] Citizen slot, and granting +2 of the main yield of the Quarter (supply) to [ICON_Citizen] Citizens in the Quarter.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_SALES_TITLE
Customers and Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_SALES_PARA_1
Every stage 3 building sells consumer goods to the Market. Some also supply other customers, such as the Temple or Armory.

- [ICON_Bullet] +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold from each adjacent Market or other eligible customer building per [ICON_Citizen] Citizen in its city, and +0.1 of the Quarter's main yield per [ICON_Citizen] Citizen to that city in return.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Unique buildings count as the buildings they replace at every stage.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Both sides of the sale use the [COLOR:DarkBlue]customer city's population[ENDCOLOR]. Count each customer separately. With [COLOR:DarkBlue]Reyna’s Consumer Credit[ENDCOLOR] in the customer city, the customer receives +100% of the Quarter’s main yield and the supplier receives +100% [ICON_Production] Production. [ICON_Gold] Gold stays the same.

- [ICON_Bullet] At the required technology or civic, the designated customer establishes a [COLOR:DarkBlue]Service[ENDCOLOR] if the stage 3 building is supplied.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The Service grants its benefit and adds one [ICON_Citizen] Citizen slot to the customer district.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The Service also provides +1 Great Person point per turn of the relevant type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_SALES_PARA_2
- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming [ICON_TradeRoute] Trade Route, and +1 of the Quarter's main yield and +1 [ICON_Amenities] Amenity to the origin city in return, if the stage 3 building is locally supplied and the origin city does not have a Quarter of this type.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Trade routes allow sales even without an adjacent customer building.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_TAB_NAME
Stage 4 · Specialty goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_CONTENT_TITLE
Stage 4 – Specialty goods building

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_CONTENT_PARA_1
Procures intermediary goods from a stage 2 supplier in the Quarter and various [ICON_CSC_SPEC] Specialty Materials from stage 1 suppliers, and transforms them into specialty goods (e.g. Café, Fashion House, Luthier) for sale to select customers.
- [ICON_Bullet] Most stage 4 buildings unlock at Humanism, with some unlocking at more appropriate Renaissance techs or civics.
- [ICON_Bullet] Requires a stage 2 (intermediary goods) building in the Quarter.
- [ICON_Bullet] This means that there is a fork in the progression tree for supply chain stages, with a stage 3 building not being required for a stage 4 building.
- [ICON_Bullet] Scaling yields that support tall play and large cities.
- [ICON_Bullet] High construction and maintenance cost.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_INPUTS_TITLE
Intermediary goods and Specialty Materials

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_INPUTS_PARA_1
Purchases inputs from two sources:
- [ICON_Bullet] +1 of the Quarter's main yield from the local stage 2 building, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- [ICON_Bullet] +1 of the Quarter's main yield from each adjacent [ICON_CSC_SPEC] Specialty Materials improvement in this supply chain, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] In [COLOR:DarkBlue]Monopolies & Corporations[ENDCOLOR], all three yields increase to +2 for an Industry or +3 for a Corporation.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_PROCESSING_TITLE
Processing and specialists

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_PROCESSING_PARA_1
Processes intermediary goods and [ICON_CSC_SPEC] Specialty Materials into Specialty goods by:
- [ICON_Bullet] Combining inputs from the stage 2 building and nearby [ICON_CSC_SPEC] Specialty Materials improvements at a cost of 3 [ICON_Gold] Gold per turn in maintenance.
- [ICON_Bullet] Adding +1 [ICON_Citizen] Citizen slot, and granting +1 of the main yield of the Quarter and +1 of another thematic yield (supply) to [ICON_Citizen] Citizens in the Quarter.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_SALES_TITLE
Customers and Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_SALES_PARA_1
Stage 4 buildings sell specialty goods to select customers, including certain Wonders. Each customer receives the Quarter's main yield or a yield specific to its use of the goods.

- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent customer building or Wonder for every 5 [ICON_Citizen] Citizens in its city, and +1 of the customer's designated yield in return.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Both sides of the sale use the [COLOR:DarkBlue]customer city's population[ENDCOLOR]. Count each customer separately.

- [ICON_Bullet] At the required technology or civic, the designated customer establishes a [COLOR:DarkBlue]Service[ENDCOLOR] if the stage 4 building is supplied with both [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The Service grants its benefit and adds one [ICON_Citizen] Citizen slot unless the host is a Wonder.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] The Service also provides +1 Great Person point per turn of the relevant type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_SALES_PARA_2
- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming [ICON_TradeRoute] Trade Route, and +1 of the Quarter's main yield and +1 [ICON_Amenities] Amenity to the origin city in return, if the stage 4 building is locally supplied and the origin city does not have a Quarter of this type. [COLOR:DarkBlue]National Market[ENDCOLOR] lifts the origin restriction for domestic specialty goods imports.
- [COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Trade routes allow sales even without an adjacent customer building.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_CONTENT_TITLE
Stage 5: Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_CONTENT_PARA_1
Services are the capstones of well-planned supply chains and represent how a stable goods economy enables a service economy. Services are implemented as invisible buildings granted in the adjacent customer district or Wonder once the appropriate supplier, customer, era unlock, and material-supply requirements are all met.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_CONTENT_PARA_2
[COLOR:DarkBlue]Pingala’s Great Exhibitions[ENDCOLOR] grants +5 [ICON_Tourism] Tourism for each distinct specialty good produced locally or imported by an outgoing [ICON_TradeRoute] Trade Route. Multiple sources of the same good count once. See the collection in City Details under City Breakdown.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EXAMPLES_TITLE
Customers and occupations

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EXAMPLES_PARA_1
The customer building defines the destination and theme of the Service, while the supplied Quarter defines the industry that makes it viable. For example, a supplied Café can support:
- [ICON_Bullet] a [COLOR:DarkBlue]Groundskeeper[ENDCOLOR] in an adjacent Entertainment Complex with a Zoo.
- [ICON_Bullet] a [COLOR:DarkBlue]Ride Technician[ENDCOLOR] in an adjacent Water Park with a Ferris Wheel.
- [ICON_Bullet] a [COLOR:DarkBlue]Horticulturist[ENDCOLOR] in an adjacent Garden (Leugi) with a Conservatory.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EFFECTS_TITLE
Service effects

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EFFECTS_PARA_1
Each Service adds one [ICON_Citizen] Citizen slot to its host, except in City Centers and Wonders. Additional suppliers can increase the benefits without adding slots.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EFFECTS_PARA_2
You can earn Eurekas and Inspirations from supplied buildings before their Services unlock.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_ART_TITLE
The visible impact of Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_ART_PARA_1
Alternate Quarter-building art follows the same activation conditions as the related Service: the appropriate era unlock, the required adjacent improved Material supply, and an eligible adjacent customer. It illustrates the visible impact of the industry that enabled the Service, or the changed activity around the Quarter once that Service relationship is in place; it is not a visual indicator for every ordinary adjacent-building transaction.

## LOC_CSC_PEDIA_MATERIAL_IMPROVEMENT_TITLE
Supply Chains

## LOC_CSC_PEDIA_MATERIAL_IMPROVEMENT_PARA_1
A supply chain begins with the raw material produced here. Whatever the improvement, the resource on the tile determines which Quarters can use it. Craftspeople add value at each step as they turn raw materials into finished goods.

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_MARKET_CHAPTER_CSCHAIN_TITLE
Supply Chains

## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_MARKET_CHAPTER_CSCHAIN_PARA_1
The Bakery's supply chain ends at the Market, where the people of the city gather to buy their daily bread. As the city's meeting place, the Market also offers every other producer of Consumer Goods an opportunity to sell its wares, from the Tailor's garments to the Apothecary's remedies.

For each [ICON_Citizen] Citizen in this city, the Market receives +0.1 [ICON_Food] Food from each adjacent Bakery, +0.1 [ICON_Culture] Culture from each adjacent Tailor and +0.1 [ICON_Science] Science from each adjacent Apothecary, providing +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold to each in return.

At Medieval Faires, a Market adjacent to a supplied Bakery establishes an {LOC_BUILDING_CSC_BAKERS_STAGE_3_SERVICE_NAME} service in the Commercial Hub.

## Shared Market chapter for the Sukiennice
mode: raw

```sql
INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text)
SELECT Language, REPLACE(Tag, 'BUILDING_MARKET_', 'BUILDING_SUKIENNICE_'), Text
FROM LocalizedText
WHERE Language = 'en_US' AND Tag IN (
    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_MARKET_CHAPTER_CSCHAIN_TITLE',
    'LOC_PEDIA_BUILDINGS_PAGE_BUILDING_MARKET_CHAPTER_CSCHAIN_PARA_1'
);
```
