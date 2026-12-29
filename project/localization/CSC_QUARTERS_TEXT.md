# CSC_QUARTERS_TEXT
output: Civ Supply Chains/Text/CSC_QUARTERS_TEXT.sql
language: en_US

<!--
First Pedia draft, 14 October 2026.
Sources: docs/content/index.md, docs/content/design/supply-chain-framework.md,
and docs/content/design/transactions.md. The fuller framework transaction definitions
are retained; Customer (Buyer) reconciles the two source terms.

Editorial changes: removed images, image-dependent prose, web navigation,
Taxes & Politics and the closing social-classes/image reference. Moved trade-route
sales and the shared population rule to Stage 5; retained stage-specific adjacent
sales and Service unlocks with their producing building. Added native Pedia
chapter headings, bullets and existing text icons. Other wording is kept faithful.

Review before release: this is a design-source draft, not a fresh gameplay audit.
The source contains two historical cross-city Gold notes, reproduced here for
review rather than presented as current gameplay limitations:
* *At the moment, both the main yield (supply) and the {{gold}} Gold yield (payment) will be given to the customer city, but in the future I want to change this to use the customer's city population to give {{gold}} Gold back to the seller's city so that it follows the standard transaction pattern of payment belonging to the seller.*
* *At the moment, both the main yield and the {{gold}} Gold yield will be given to the customer city, but in the future I want to change this to use the customer's city population to give {{gold}} Gold back to the seller's city.*
Current customer-population return logic already implements seller-city returns.
Trade-route material gates, Production/Gold returns, Amenity promises, generic
river bonuses and upkeep values also need reconciliation with each Quarter.
-->

## LOC_PEDIA_CONCEPTS_PAGEGROUP_CSC_SUPPLY_CHAINS_NAME
Civ Supply Chains

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_TITLE
Introduction

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_1
Sid Meier's Civilization VI has always been good at plotting out the overall arc of an empire's history, from Antiquity to the Information Age. But, to me, it's sometimes fallen short in telling the smaller stories that add all the immersive flavour along the way. For instance: improving a wheat resource on a tile gives all of the benefits of that decision at once, with the effect only visible as growth in the city. There are very few tools for the player to tell the story of what happens to the crops produced on that wheat farm, the effect on the local economy, until it ultimately leads to growth in the city. This is where games like the Anno series have a more complex, and in my opinion stronger, economic gameplay.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_2
In this mod, I'm trying to create the version of Civ that I've always wanted to play: all of the just-one-more-turn feeling of Civ, expanded with a toolbox for telling many more small stories. A local forest turning into ships for exploring the globe, and even string instruments in the Bolshoi Theater. Or a cotton plantation and some gold thread driving a thriving textiles industry leading to some very well-dressed and influential diplomats!

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTRODUCTION_CHAPTER_CONTENT_PARA_3
In a sense, the mod is inspired by the Industry and Corporations concept in the Monopolies & Corporations (M&C) game mode, which is optional but recommended when playing with this mod. The mod however reworks some concepts and goes to a deeper level of complexity by introducing structured supply chains in Quarter districts for 8 industries:
- [ICON_Bullet] Baking
- [ICON_Bullet] Textiles
- [ICON_Bullet] Medicine
- [ICON_Bullet] Masonry
- [ICON_Bullet] Woodworking
- [ICON_Bullet] Metalworking
- [ICON_Bullet] Jewelry
- [ICON_Bullet] Brewing

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_TITLE
Supply Chain Framework

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_PARA_1
Each industry supply chain follows a structured progression with 5 distinct stages:

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_PARA_2
- 1. Materials extraction
- 2. Intermediate goods processing
- 3. Consumer goods production
- 4. Specialty goods production
- 5. Goods sales

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_PARA_3
Don't panic.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_CONTENT_PARA_4
This structure is the basis for understanding the mechanics of the entire mod. While there are some thematic variations in how this framework is implemented, it's about 80% consistent across the 8 Quarters.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_STRATEGY_TITLE
High-level gameplay design

## LOC_PEDIA_CONCEPTS_PAGE_CSC_FRAMEWORK_CHAPTER_STRATEGY_PARA_1
- [ICON_Bullet] In order to simplify gameplay with this mod later on, especially for the AI, a lot of strategic decisions have been frontloaded into the placement of Quarters. This is the main reason for the extensive use of adjacencies to guide players to place their Quarters adjacent to resources that feed the supply chain (stage 1), as well as the districts with which each Quarter later interacts.
- [ICON_Bullet] Adjacencies from specific resources employ a custom adjacency system that allows for more granular control of adjacencies.
- [ICON_Bullet] This adjacency-driven configuration then sets up the more detailed transactions between supply chain actors that unfold as the player progresses through the build trees of the respective districts, as well as the tech / civic trees. Decisions in the middle part of the gameplay of the mod (stages 2-5) are therefore mostly driven by opportunity cost, prioritisation of further investment in Quarters, along with specialist management, rather than detailed micro-management of transactions for each Quarter in a potentially wide empire.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_TITLE
Transactions

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_CONTENT_PARA_1
The mod introduces the concept of a transaction as an atomic pattern for the yields provided by an interaction between adjacent actors in a supply chain, and is an abstract modelling of the concepts of Supply, Demand and Payment.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ACTORS_TITLE
Sellers and customers

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ACTORS_PARA_1
Seller — A building or improvement that produces and sells goods or Materials.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_ACTORS_PARA_2
Customer (Buyer) — A building that purchases goods or Materials, either as an end-consumer or to process them further before acting as a Seller of its output.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_YIELDS_TITLE
Demand, Supply and Payment

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_YIELDS_PARA_1
Demand is driven by the Customer, and flows backward in the supply chain. Implemented as a [ICON_Production] Production yield bonus to the Seller, representing increased effort to meet demand.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_YIELDS_PARA_2
Supply is the output of the Seller's response to demand, i.e. the goods produced through that increased production, flowing forward in the supply chain. Implemented as a yield bonus to the Customer — mostly the Quarter's main yield, representing the value created by the supplied goods, but sometimes a more appropriate thematic yield.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_YIELDS_PARA_3
Payment for provided Supply is implemented as a [ICON_Gold] Gold yield bonus to the Seller.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_BALANCE_TITLE
The value of a transaction

## LOC_PEDIA_CONCEPTS_PAGE_CSC_TRANSACTIONS_CHAPTER_BALANCE_PARA_1
The ratio between Demand, Supply and Payment is used to represent some economic principles, e.g. the relative value of consumer goods vs specialty goods.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_CONTENT_TITLE
Stage 1: Materials extraction

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_CONTENT_PARA_1
- [ICON_Bullet] Stage 1 of supply chains consist of standard game improvements (e.g. Wheat Farms, Cotton Plantations and Lumber Mills) that extract Materials from resources or features on the map, and sell them as inputs to stage 2 and 4 buildings.
- [ICON_Bullet] Materials mapped to supply chains are classified as either [ICON_CSC_BASE] Base Materials or [ICON_CSC_SPEC] Specialty Materials.
- [ICON_Bullet] Standard game bonus resources in scope have mostly been classified as [ICON_CSC_BASE] Base Materials, while standard game luxury resources can be either a [ICON_CSC_BASE] Base Material or a [ICON_CSC_SPEC] Specialty Material, depending on their role in the specific supply chain.
- [ICON_Bullet] Some resources may be a [ICON_CSC_BASE] Base Material in one supply chain, and a [ICON_CSC_SPEC] Specialty Material in another.
- [ICON_Bullet] Standard game luxuries retain their standard [ICON_Amenities] Amenity effects, with Quarters offering supplementary local / regional amenities to provide further happiness management options.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_SUPPLIED_TITLE
What does supplied mean?

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_SUPPLIED_PARA_1
- [ICON_Bullet] Stages 2 and 3 need an adjacent improved [ICON_CSC_BASE] Base Material for supply. Stage 4 also needs an adjacent improved [ICON_CSC_SPEC] Specialty Material.
- [ICON_Bullet] A Wheat Farm beside the Quarter supplies a Bakery. Add an improved Coffee resource to supply a Café too.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_DEMAND_TITLE
Demand for Materials

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_DEMAND_PARA_1
- [ICON_Bullet] [ICON_CSC_BASE] Base Materials improvements: +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent stage 2 building, and +1 of the Quarter's main yield in return.
- [ICON_Bullet] In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.
- [ICON_Bullet] [ICON_CSC_SPEC] Specialty Materials improvements: +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent stage 4 building, and +1 of the Quarter's main yield in return.
- [ICON_Bullet] In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_MONOPOLIES_TITLE
Monopolies & Corporations

## LOC_PEDIA_CONCEPTS_PAGE_CSC_MATERIALS_CHAPTER_MONOPOLIES_PARA_1
- [ICON_Bullet] When the Monopolies & Corporations game mode is enabled, a mod setting becomes available that removes city-wide bonuses from Industry and Corporations improvements, as these bonuses are replaced by the effects of the Quarters.
- [ICON_Bullet] With this setting enabled, Industries and Corporations now serve as highly productive and profitable sources of [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials to Quarters instead.
- [ICON_Bullet] [ICON_Tourism] Tourism from resource Monopolies remains unchanged by this mod, regardless of whether the resource is used by a Quarter or not.

## LOC_CSC_QUARTER_FIRST_CONSTRUCTION
No [ICON_Production] Production penalty from other Quarters in this city.

## LOC_CSC_QUARTER_CONSTRUCTION_PENALTY
{1_rate}% [ICON_Production] Production towards construction because this city has {2_count} other {2_count : plural 1?Quarter; other?Quarters;}. The listed cost stays the same.

## LOC_CSC_QUARTER_CONSTRUCTION_TITLE
Quarter construction

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONTENT_TITLE
Quarters

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONTENT_PARA_1
- [ICON_Bullet] Stages 2, 3 and 4 of supply chains are implemented as buildings inside of 8 new districts called Quarters, each dedicated to the goods supply chain of a specific industry, e.g. Baking or Textiles.
- [ICON_Bullet] All Quarters unlock at Craftsmanship and have a maintenance cost of 1 [ICON_Gold] Gold.
- [ICON_Bullet] Each Quarter takes up a district slot. A city can build each type only once.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONTENT_PARA_2
- [ICON_Bullet] The first Quarter in each city builds at normal speed. The second receives -33% [ICON_Production] Production and the third receives -50%, in any order. Neither the game era nor Quarters in other cities affect construction.
- [ICON_Bullet] The listed cost stays the same. On Standard speed, the first three Quarters take about 60, 90 and 120 [ICON_Production] Production before other bonuses. The penalty does not affect [ICON_Gold] Gold or [ICON_Faith] Faith purchases.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_YIELDS_TITLE
Quarter yields and specialists

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_YIELDS_PARA_1
- [ICON_Bullet] While all Quarters gain [ICON_Production] Production and [ICON_Gold] Gold yields from their activities, each Quarter has a main yield focus, e.g. [ICON_Food] Food for the Bakers' Quarter.
- [ICON_Bullet] Buildings in the Quarter will provide this yield type as their main value proposition, although there is some thematic variance representing a part of the industry's evolution through the ages.
- [ICON_Bullet] Specialists provide the base yield of the Quarter, as well as a thematic yield.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_PLACEMENT_TITLE
Planning a Quarter

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_PLACEMENT_PARA_1
Quarters interact with upstream and downstream links in their supply chain in two steps:


## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_PLACEMENT_PARA_2
Adjacency bonuses are initially used to abstractly represent the interaction between the Quarter and other game elements that are adjacent to it.
- [ICON_Bullet] These flat yields help small cities and reflect the Quarter's potential for production and trade.
- [ICON_Bullet] District adjacencies are bi-directional in order to guide the placement of both the Quarter and other districts, as adjacent districts are key to productive Quarters once the later stages of the supply chain are constructed.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_ADJACENCIES_TITLE
Adjacency bonuses

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_ADJACENCIES_PARA_1
- [ICON_Bullet] +1 [ICON_Production] Production from each adjacent [ICON_CSC_BASE] Base or [ICON_CSC_SPEC] Specialty Materials resource in this supply chain.
- [ICON_Bullet] Both improved and unimproved resources count.
- [ICON_Bullet] +1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Sales District, and +1 of the Quarter's main yield in return.
- [ICON_Bullet] The [ICON_Gold] Gold represents a guild's charter fee. The return yield can vary with the goods sold. For example, a Harbor receives +1 [ICON_Production] Production from the Tailors' Quarter.
- [ICON_Bullet] The Commercial Hub is a [ICON_CSC_SALES] Sales District for every Quarter because the Market buys all consumer goods. Unique districts count as the districts they replace.
- [ICON_Bullet] With City Lights:
- [ICON_Bullet] +1 [ICON_Production] Production from each adjacent [ICON_CSC_GOODS] Rural Community, and +1 of the Quarter's main yield in return.
- [ICON_Bullet] +1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Urban Borough, and +1 of the Quarter's main yield in return.
- [ICON_Bullet] +1 [ICON_Production] Production from each adjacent Quarter that supplies goods this Quarter needs, and +1 [ICON_Gold] Gold in return.
- [ICON_Bullet] +1 [ICON_Production] Production from every 2 adjacent River segments. The Bakers' Quarter requires a Water Mill for this bonus. A Wind Mill grants +1 [ICON_Production] Production on Hills instead.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_RELATIONSHIPS_TITLE
Building transactions

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_RELATIONSHIPS_PARA_1
Transactions between actors (suppliers, processors and customers) in the supply chain are then used as the basis for more detailed relationships, and are generally implemented as yields on adjacent buildings that are part of the transaction.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_RELATIONSHIPS_PARA_2
Adjacent buildings can trade without improved materials. Services and Trade Route bonuses require supply.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_CONTENT_TITLE
Stage 2: Intermediary goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_CONTENT_PARA_1
Procures various [ICON_CSC_BASE] Base Materials from stage 1 suppliers and processes those into intermediary goods (e.g. flour, textiles) to sell to customers. These customers could be both downstream actors in its supply chain for further processing (stages 3 and 4), as well as consumers for direct use.
- [ICON_Bullet] Stage 2 buildings unlock with appropriate technologies or civics
- [ICON_Bullet] Low construction and maintenance cost
- [ICON_Bullet] Provide flat yields from transactions with other supply chain actors, and are designed to support smaller cities by exploiting resources on the map, benefiting wide play.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_INPUTS_TITLE
Material inputs

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_INPUTS_PARA_1
- [ICON_Bullet] +1 of the Quarter's main yield from each adjacent [ICON_CSC_BASE] Base Materials improvement in this supply chain, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.
- [ICON_Bullet] In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_PROCESSING_TITLE
Processing and yields

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_PROCESSING_PARA_1
- [ICON_Bullet] The stage 2 building processes these materials into intermediary goods. Maintenance costs 2 [ICON_Gold] Gold per turn.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_SALES_TITLE
Customers and Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_INTERMEDIARY_CHAPTER_SALES_PARA_1
Stage 2 buildings sell intermediary goods to local producers and adjacent customers. A Water Mill or Wind Mill can supply only one Granary.

- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from the local stage 3 and stage 4 buildings, providing +1 of the Quarter's main yield to each in return.
- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent customer building, and +1 of the customer's designated yield in return.
- [ICON_Bullet] At the required technology or civic, a customer adjacent to a supplied stage 2 building establishes a Service.
- [ICON_Bullet] The Service grants its benefit and adds one [ICON_Citizen] Citizen slot unless the host is the City Center.
- [ICON_Bullet] The Service also provides +1 Great Person point per turn of the relevant type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_CONTENT_TITLE
Stage 3: Consumer goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_CONSUMER_CHAPTER_CONTENT_PARA_1
Procures intermediary goods from a stage 2 supplier in the Quarter, and processes those into consumer goods (e.g. Bakery, Tailor, Carpenter) ready for sale to the general city population.
- [ICON_Bullet] Stage 3 buildings unlock during the Medieval Era.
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
- [ICON_Bullet] Unique buildings count as the buildings they replace at every stage.
- [ICON_Bullet] Both sides of the sale use the customer city's population. Count each customer separately.
- [ICON_Bullet] At the required technology or civic, the designated customer establishes a Service if the stage 3 building is supplied.
- [ICON_Bullet] The Service grants its benefit and adds one [ICON_Citizen] Citizen slot to the customer district.
- [ICON_Bullet] The Service also provides +1 Great Person point per turn of the relevant type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_CONTENT_TITLE
Stage 4: Specialty goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_CONTENT_PARA_1
Procures intermediary goods from a stage 2 supplier in the Quarter and various [ICON_CSC_SPEC] Specialty Materials from stage 1 suppliers, and transforms them into specialty goods (e.g. Café, Fashion House, Luthier) for sale to select customers.
- [ICON_Bullet] Stage 4 buildings unlock during the Renaissance Era.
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
- [ICON_Bullet] In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_PROCESSING_TITLE
Processing and specialists

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_PROCESSING_PARA_1
Processes intermediary goods and [ICON_CSC_SPEC] Specialty Materials into Specialty goods by:

- [ICON_Bullet] Combining inputs from the stage 2 building and nearby [ICON_CSC_SPEC] Specialty Materials improvements at a cost of 3 [ICON_Gold] Gold per turn in maintenance.
- [ICON_Bullet] Adds +1 [ICON_Citizen] Citizen slot in the Quarter. Specialists gain +1 of its main yield and a secondary yield that varies by building.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_SALES_TITLE
Customers and Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SPECIALTY_CHAPTER_SALES_PARA_1
Stage 4 buildings sell specialty goods to select customers, including certain Wonders. Each customer receives the Quarter's main yield or a yield specific to its use of the goods.

- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent customer building or Wonder for every 5 [ICON_Citizen] Citizens in its city, and +1 of the customer's designated yield in return.
- [ICON_Bullet] At the required technology or civic, the designated customer establishes a Service if the stage 4 building is supplied with both [ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials.
- [ICON_Bullet] The Service grants its benefit and adds one [ICON_Citizen] Citizen slot unless the host is a Wonder.
- [ICON_Bullet] The Service also provides +1 Great Person point per turn of the relevant type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_CONTENT_TITLE
Stage 5: Goods sales

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_CONTENT_PARA_1
Goods sales are stage 5 of the supply chain: intermediary goods, consumer goods and specialty goods reach their customers. A customer may use the goods directly or process them further before acting as a Seller of its own output.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_CONTENT_PARA_2
The Commercial Hub provides an adjacency to all Quarters, as the Market is a valid customer for all stage 3 buildings, regardless of the Quarter's industry. Each Quarter also has its own set of customer districts and buildings with a thematic relationship to its goods.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_CONTENT_PARA_3
Adjacent buildings can trade without improved materials. Services and Trade Route bonuses require supply.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_POPULATION_TITLE
Population and market size

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_POPULATION_PARA_1
Both sides of a sale use the customer city’s population. Count each customer separately.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_CONSUMERTRADE_TITLE
Trade routes: Consumer goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_CONSUMERTRADE_PARA_1
- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming [ICON_TradeRoute] Trade Route, and +1 of the Quarter's main yield and +1 [ICON_Amenities] Amenity to the origin city in return, if the consumer goods building is locally supplied and the origin city does not have a Quarter of this type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_SPECIALTYTRADE_TITLE
Trade routes: Specialty goods

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SALES_CHAPTER_SPECIALTYTRADE_PARA_1
- [ICON_Bullet] +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming [ICON_TradeRoute] Trade Route, and +1 of the Quarter's main yield and +1 [ICON_Amenities] Amenity to the origin city in return, if the specialty goods building is locally supplied and the origin city does not have a Quarter of this type.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_CONTENT_TITLE
Services

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_CONTENT_PARA_1
A Service appears automatically in the customer district or Wonder when the adjacent supplier has the required materials and you unlock the relevant technology or civic.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EXAMPLES_TITLE
Customers and occupations

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EXAMPLES_PARA_1
The customer building defines the destination and theme of the Service, while the supplied Quarter defines the industry that makes it viable. For example, a supplied Café can support:
- [ICON_Bullet] a Groundskeeper in an adjacent Entertainment Complex with a Zoo.
- [ICON_Bullet] a Ride Technician in an adjacent Water Park with a Ferris Wheel.
- [ICON_Bullet] a Horticulturist in an adjacent Garden (Leugi) with a Conservatory.

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EFFECTS_TITLE
Service effects

## LOC_PEDIA_CONCEPTS_PAGE_CSC_SERVICES_CHAPTER_EFFECTS_PARA_1
Each Service adds one [ICON_Citizen] Citizen slot to its host, except in City Centers and Wonders. Additional suppliers can increase the benefits without adding slots.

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
