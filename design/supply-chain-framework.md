---
title: Supply Chain Framework
---

Each industry supply chain follows a structured progression with 5 distinct stages:

1. [[materials-extraction|Materials extraction]]
2. [[stage-2|Intermediate goods processing]]
3. [[stage-3|Consumer goods production]]
4. [[stage-4|Specialty goods production]]
5. [[services|Services]]

<!-- gallery: framework -->

*Don't panic.*

Everything you see in the schematic below will make sense in a while, and this structure is the basis for understanding the mechanics of the entire mod. While there are some thematic variations in how this framework is implemented, it's about 80% consistent across the 8 Quarters.

<!-- schematic: framework -->

## Adjacencies & Transactions

### Adjacencies

In order to simplify gameplay with this mod later on, many strategic decisions have been frontloaded into the placement of Quarters. This is the main reason for the extensive use of adjacencies to guide players to place their Quarters adjacent to resources that feed the supply chain (stage 1), as well as the districts with which each Quarter later interacts.

> [!TIP]
> Adjacencies from specific resources employ a custom adjacency system that allows for more granular control of adjacencies than what the standard game allows. This system is based on Ruivo's excellent [[https://steamcommunity.com/workshop/filedetails/?id=3429735059|Modular Adjacency Bonuses]] mod, so a big thanks to them for their support and excellent work!

Policies such as Town Charters can double the adjacency bonuses a district receives from Quarters. See [[design/gameplay-integrations#economic-policies|economic policies]] and [[design/gameplay-integrations#governor-promotions|Governor promotions]] for ways to change production, purchases and trade.

This adjacency-driven configuration then sets up the more detailed transactions between supply chain actors that unfold as the player progresses through the build trees of the respective districts, as well as the tech / civic trees. Decisions in the middle part of the gameplay of the mod (stages 2-4) are therefore mostly driven by opportunity cost, prioritisation of further investment in Quarters, along with specialist management, rather than detailed micro-management of transactions for each Quarter in a potentially wide empire.

<!-- gallery: adjacency -->

### Transactions

The mod introduces the concept of a transaction as an atomic pattern for the yields provided by an interaction between adjacent actors in a supply chain, and is an abstract modelling of the concepts of Supply, Demand and Payment.

<span id="core-concepts"></span>**Seller** — A building or improvement that produces and sells goods or Materials.

**Customer** (also called the **Buyer**) — A building that purchases goods or Materials, either as an end-consumer or to process them further before acting as a Seller of its output.

**Demand** is driven by the Customer, and flows backward in the supply chain. Implemented as a Production yield bonus to the Seller, representing increased effort to meet demand.

**Supply** is the output of the Seller's response to demand, i.e. the goods produced through that increased production, flowing forward in the supply chain. Implemented as a yield bonus to the Customer — mostly the Quarter's main yield, representing the value created by the supplied goods, but sometimes a more appropriate thematic yield.

**Payment** for provided Supply is implemented as a Gold yield bonus to the Seller.

> [!TIP]
> In my upcoming **Taxes & Politics mod**, this automatic payment element will be replaced by player-driven Taxation policies.

## Stage 1: Materials extraction

### Resources & Improvements

* Stage 1 of supply chains consist of standard game improvements (e.g. Wheat Farms, Cotton Plantations and Lumber Mills) that extract Materials from resources or features on the map, and sell them as inputs to stage 2 and 4 buildings.
* Materials mapped to supply chains are classified as either Base Materials or Specialty Materials.
* Standard game bonus resources in scope have mostly been classified as Base Materials, while standard game luxury resources can be either a Base Material or a Specialty Material, depending on their role in the specific supply chain (see [[design/materials|Materials]] for the resources each Quarter uses).
   * Some resources may be a Base Material in one supply chain, and a Specialty Material in another.
   * Standard game luxuries retain their standard Amenity effects, with Quarters offering supplementary local / regional amenities to provide further happiness management options.
* Some supply chain effects require that the buildings have their own local supply of Materials in order to act as reliable goods producer. Stages 2 and 3 need an adjacent improved Base Material to count as supplied, while a Stage 4 also needs an adjacent improved Specialty Material.

> [!TIP]
> A "supplied Bakery" is therefore a Bakery that has an improved Wheat Farm adjacent to it. Since the Water Mill / Wind Mill is a prerequisite for constructing the Bakery, this will result in a fully functioning chain from Wheat Farm, to Mill, to Bakery.

<!-- gallery: extraction -->

#### Transactions

* Base Materials improvements: +1 Production and +1 Gold from each adjacent stage 2 building, and +1 of the Quarter's main yield in return.
* Specialty Materials improvements: +1 Production and +1 Gold from each adjacent stage 4 building, and +1 of the Quarter's main yield in return.

<!-- schematic: extraction -->

### Monopolies & Corporations

* When the Monopolies & Corporations game mode is enabled, a mod setting becomes available (on by default) that removes city-wide bonuses from Industry and Corporations improvements, as these bonuses are replaced by the effects of the Quarters.
* With this setting enabled, Industries and Corporations now serve as highly productive and profitable sources of Base and Specialty Materials to Quarters instead: all three yields from transactions with Materials improvements increase to +2 for an Industry or +3 for a Corporation.
* Tourism from resource Monopolies remains unchanged by this mod, regardless of whether the resource is used by a Quarter or not.



## Stage 2-4: Quarters

* Stages 2, 3 and 4 of supply chains are implemented as buildings inside of 8 new districts called Quarters, each dedicated to the goods supply chain of a specific industry, e.g. Baking or Textiles.
* All Quarters unlock at Craftsmanship and have a maintenance cost of 1 Gold.
* Each city can build one Quarter of each type, and each Quarter consumes a district slot.

#### Construction cost

* On Standard speed, a Quarter costs 60 Production at 0% research progress, 105 at 50% and 150 at 100%.
   * Compare the percentages of the Technology Tree and Civics Tree you’ve completed. The higher percentage sets the cost. Gold and Faith purchase prices rise with the Production cost.
   * Each Quarter uses a district slot. Building more Quarters does not increase their cost.

#### Yields & Specialists

* While all Quarters gain Production and Gold yields from their activities, each Quarter has a main yield focus, e.g. Food for the Bakers' Quarter.
   * Buildings in the Quarter will provide this yield type as their main value proposition, although there is some thematic variance representing a part of the industry's evolution through the ages.
   * Specialists provide the base yield of the Quarter, as well as a thematic yield.

### Planning a Quarter

* Quarters interact with upstream and downstream links in their supply chain in two steps:

#### 1. Adjacencies

Adjacency bonuses are initially used to abstractly represent the interaction between the Quarter and other game elements that are adjacent to it.
   * These flat yields help small cities and reflect the Quarter's potential for production and trade.
   * District adjacencies are bi-directional in order to guide the placement of both the Quarter and other districts, as adjacent districts are key to productive Quarters once the later stages of the supply chain are constructed.

   * +1 Production from every 2 adjacent River segments. The Bakers' Quarter requires a Water Mill for this bonus, while a Wind Mill grants +1 Production on Hills instead.
   * +1 Production from each adjacent Base or Specialty Materials resource in this supply chain.
      * Both improved and unimproved resources count.
   * +1 Gold from each adjacent Sales District, and +1 of the Quarter's main yield in return.
      * The Gold represents a guild's charter fee. The return yield can vary with the goods sold. For example, a Harbor receives +1 Production from the Tailors' Quarter.
      * The Commercial Hub is a Sales District for every Quarter because the Market buys all consumer goods. Unique districts count as the districts they replace.
   * With City Lights:
      * +1 Production from each adjacent Rural Community, and +1 of the Quarter's main yield in return.
      * +1 Gold from each adjacent Urban Borough, and +1 of the Quarter's main yield in return.
   * +1 Production from each adjacent Quarter that supplies goods this Quarter needs, and +1 Gold in return.

#### 2. Transactions

Transactions between actors (suppliers, processors and customers) in the supply chain are then used as the basis for more detailed relationships, and are generally implemented as yields on adjacent buildings that are part of the transaction.

Adjacent buildings can trade without improved materials. Stage 2 buildings buy from adjacent Base Materials improvements. Stage 4 buildings buy from adjacent Specialty Materials improvements. Liang’s Putting-Out System extends both purchases to two tiles. The requirements for local supply stay the same.

<!-- gallery: placement -->

## Stage 2 – Intermediary goods building

Procures various Base Materials from stage 1 suppliers and processes those into intermediary goods (e.g. flour, textiles) to sell to customers. These customers could be both downstream actors in its supply chain for further processing (stages 3 and 4), as well as consumers for direct use.

* Stage 2 buildings unlock with appropriate technologies or civics
* Low construction and maintenance cost
* Provide flat yields from transactions with other supply chain actors, and are designed to support smaller cities by exploiting resources on the map, benefiting wide play.

<!-- schematic: intermediary -->

* +1 of the Quarter's main yield from each adjacent Base Materials improvement in this supply chain, and +1 Production and +1 Gold in return.
   * In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.

* The stage 2 building processes these materials into intermediary goods. Maintenance costs 2 Gold per turn.

* Stage 2 buildings sell intermediary goods to local producers and adjacent customers. A Water Mill or Wind Mill can supply only one Granary.
   * +1 Production and +1 Gold from the local stage 3 and stage 4 buildings, providing +1 of the Quarter's main yield to each in return.
   * +1 Production and +1 Gold from each adjacent customer building, and +1 of the customer's designated yield in return.
      * At the required technology or civic, a customer adjacent to a supplied stage 2 building establishes a Service.
      * The Service grants its benefit and adds one Citizen slot unless the host is the City Center.
      * The Service also provides +1 Great Person point per turn of the relevant type.

With Magnus’s [[design/gameplay-integrations#governor-promotions|Wholesale Trade]], each locally supplied stage 2 building can sell intermediary goods to incoming domestic and international Traders from cities without the corresponding Quarter. Each sale gives the seller +1 Production and +1 Gold and the origin city +1 of the Quarter’s main yield. Intermediary goods grant no Amenity and do not count towards policies or research objectives for finished goods.

The [[quarters/bakers|Storekeeper]] gives the Granary +1 Food per Base Materials improvement supplying the Mill, up to +3 Food. The Mill needs at least one adjacent supplier to establish and maintain the Service. Additional suppliers reached through Liang’s Putting-Out System count towards the cap.

<!-- gallery: intermediary -->

## Stage 3 – Consumer goods building

Procures intermediary goods from a stage 2 supplier in the Quarter, and processes those into consumer goods (e.g. Bakery, Tailor, Carpenter) ready for sale to the general city population.

* Most stage 3 buildings unlock at Guilds, with some thematic variation.
* Requires a stage 2 (intermediary goods) building in the Quarter.
* Medium construction and maintenance cost.
* These buildings provide the dual benefit of a minor flat yield, as well as a yield that scales with each Citizen in the city, good for growing cities.

<!-- schematic: consumer -->

* +1 of the Quarter's main yield from the local stage 2 building, and +1 Production and +1 Gold in return.

* Processes intermediary goods into consumer goods in two ways:
   * Processing the intermediary goods supplied by the stage 2 building at a cost of 2 Gold per turn in maintenance.
   * Adding +1 Citizen slot, and granting +2 of the main yield of the Quarter (supply) to Citizens in the Quarter.

<!-- gallery: consumer -->

* Every stage 3 building sells consumer goods to the Market. Some also supply other customers, such as the Temple or Armory.

   * +0.1 Production and +0.1 Gold from each adjacent Market or other eligible customer building per Citizen in its city, and +0.1 of the Quarter's main yield per Citizen to that city in return.
      * Unique buildings count as the buildings they replace at every stage.
      * Both sides of the sale use the **customer city's population**. Count each customer separately. With Reyna’s [[design/gameplay-integrations#governor-promotions|Regional Markets]], customers in her city can buy consumer goods from Quarters up to 2 tiles away at the same rates. Market Rights and district adjacency bonuses still count only adjacent Quarters.
      * At the required technology or civic, the designated customer needs an adjacent supplied stage 3 building to establish and maintain a Service.
      * With Regional Markets, each matching supplier 2 tiles away also contributes the full Service benefit and Great Person point if it has an adjacent improved Base Material. The Service still grants a single Citizen slot. Losing the last adjacent supplier ends the Service, but ordinary sales can continue.
      * The Service grants its benefit and adds one Citizen slot to the customer district.
      * The Service also provides +1 Great Person point per turn of the relevant type.

   * +1 Production and +1 Gold from each incoming trade route, and +1 of the Quarter's main yield and +1 Amenity to the origin city in return, if the stage 3 building is locally supplied and the origin city does not have a Quarter of this type.
      * Trade routes allow sales even without an adjacent customer building.

<!-- gallery: market-routes -->

## Stage 4 - Specialty goods building

Procures intermediary goods from a stage 2 supplier in the Quarter and various Specialty Materials from stage 1 suppliers, and transforms them into specialty goods (e.g. Café, Fashion House, Luthier) for sale to select customers.

* Most stage 4 buildings unlock at Humanism, with some unlocking at more appropriate Renaissance techs or civics.
* Requires a stage 2 (intermediary goods) building in the Quarter.
* This means that there is a fork in the progression tree for supply chain stages, with a stage 3 building not being required for a stage 4 building.
* Scaling yields that support tall play and large cities.
* High construction and maintenance cost.

<!-- schematic: specialty -->

* Purchases inputs from two sources:
   * +1 of the Quarter's main yield from the local stage 2 building, and +1 Production and +1 Gold in return.
   * +1 of the Quarter's main yield from each adjacent Specialty Materials improvement in this supply chain, and +1 Production and +1 Gold in return.
      * In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.

* Processes intermediary goods and Specialty Materials into Specialty goods by:
   * Combining inputs from the stage 2 building and nearby Specialty Materials improvements at a cost of 3 Gold per turn in maintenance.
   * Adding +1 Citizen slot, and granting +1 of the main yield of the Quarter and +1 of another thematic yield (supply) to Citizens in the Quarter.

* Stage 4 buildings sell specialty goods to select customers, including certain Wonders. Each customer receives the Quarter's main yield or a yield specific to its use of the goods.

   * +1 Production and +1 Gold from each adjacent customer building or Wonder for every 5 Citizens in its city, and +1 of the customer's designated yield in return.
      * Both sides of the sale use the **customer city's population**. Count each customer separately.
      * At the required technology or civic, the designated customer establishes a Service if the stage 4 building is supplied with both Base and Specialty Materials.
      * The Service grants its benefit and adds one Citizen slot unless the host is a Wonder.
      * The Service also provides +1 Great Person point per turn of the relevant type.

   * +1 Production and +1 Gold from each incoming trade route, and +1 of the Quarter's main yield and +1 Amenity to the origin city in return, if the stage 4 building is locally supplied and the origin city does not have a Quarter of this type. National Market lifts the origin restriction for domestic specialty goods imports.
      * Trade routes allow sales even without an adjacent customer building.

<!-- gallery: specialty -->

## Stage 5: Services

Services are the capstones of well-planned supply chains and represent how a stable goods economy enables a service economy. Services are implemented as an invisible building granted in the adjacent customer district once the appropriate supplier, customer, era unlock, and material-supply requirements are all met.

Pingala’s [[design/gameplay-integrations#governor-promotions|Great Exhibitions]] grants +5 Tourism for each distinct specialty good produced locally or imported by an outgoing Trade Route. Multiple sources of the same good count once. See the collection in City Details under City Breakdown.

The customer building defines the destination and theme of the Service, while the supplied Quarter defines the industry that makes it viable. For example, a supplied Café can support:

* a Groundskeeper in an adjacent Entertainment Complex with a Zoo.
* a Ride Technician in an adjacent Water Park with a Ferris Wheel.
* a Horticulturist in an adjacent Garden (Leugi) with a Conservatory.

Gameplay-wise, Services normally grant a Citizen slot in specialist-capable host districts and apply the value created by the completed supply chain: growth, housing, tourism, or another thematic effect. This keeps the chain readable: goods create recurring customers, recurring customers create local occupations, and those occupations expand the city's specialist capacity where the game supports it.

Alternate Quarter-building art follows the same activation conditions as the related Service: the appropriate era unlock, the required adjacent improved Material supply, and an eligible adjacent customer. It illustrates the visible impact of the industry that enabled the Service, or the changed activity around the Quarter once that Service relationship is in place; it is not a visual indicator for every ordinary adjacent-building transaction.

Reyna’s [[design/gameplay-integrations#governor-promotions|Food Subsidies]] gives every Specialist in her city +1 Food per active Service in their district, up to +2 Food each. Count each Service once, even when several suppliers support it. Empty slots earn nothing. City Center and Wonder Services have no Specialists to subsidise.

<!-- gallery: services -->

You can earn [[design/gameplay-integrations#eurekas-and-inspirations|Eurekas and Inspirations]] from supplied buildings before their Services unlock.

---

This diagram brings the five supply chain stages together. It shows what each participant receives, from the first improved resource to the customers who support local [[social-classes|Service Providers]].

<!-- schematic: services -->
