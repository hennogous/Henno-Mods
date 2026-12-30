---
title: Supply Chain Framework
---

Each industry supply chain follows a structured progression with 5 distinct stages:

1. [[materials-extraction|Materials extraction]]
2. [[stage-2|Intermediate goods processing]]
3. [[stage-3|Consumer goods production]]
4. [[stage-4|Specialty goods production]]
5. [[services|Services]]

*Don't panic.*

Everything you see in the schematic below will make sense in a while, and this structure is the basis for understanding the mechanics of the entire mod. While there are some thematic variations in how this framework is implemented, it's about 80% consistent across the 8 Quarters.

## Adjacencies & Transactions

In order to simplify gameplay with this mod later on, many strategic decisions have been frontloaded into the placement of Quarters. This is the main reason for the extensive use of adjacencies to guide players to place their Quarters adjacent to resources that feed the supply chain (stage 1), as well as the districts with which each Quarter later interacts.

> [!TIP]
> Adjacencies from specific resources employ a custom adjacency system that allows for more granular control of adjacencies. This system is based on Ruivo's excellent [[https://steamcommunity.com/workshop/filedetails/?id=3429735059|Modular Adjacency Bonuses]] mod, so a big thanks to them for their support and excellent work!

Three Economic policies each double the Production and Gold adjacency bonuses earned by one type of Quarter in all your cities.

* **Assize of Bread** unlocks at Feudalism alongside the Storekeeper. It doubles Bakers' Quarter adjacency bonuses, including the terrain bonus from a working Water Mill or Wind Mill.
* **Cloth Halls** unlocks alongside the Tailor at Guilds (Estates with Grand Eras). It doubles Tailors' Quarter adjacency bonuses.
* **Pharmacopoeias** unlocks at The Enlightenment and doubles Apothecaries' Quarter adjacency bonuses.

For example, a Tailors' Quarter earning 2 Production and 1 Gold from adjacency earns 4 Production and 2 Gold with Cloth Halls. An adjacent Commercial Hub still receives 1 Culture from the Quarter. Slot Town Charters to double the Hub's bonus as well.

This adjacency-driven configuration then sets up the more detailed transactions between supply chain actors that unfold as the player progresses through the build trees of the respective districts, as well as the tech / civic trees. Decisions in the middle part of the gameplay of the mod (stages 2-5) are therefore mostly driven by opportunity cost, prioritisation of further investment in Quarters, along with specialist management, rather than detailed micro-management of transactions for each Quarter in a potentially wide empire.

The mod introduces the concept of a transaction as an atomic pattern for the yields provided by an interaction between adjacent actors in a supply chain, and is an abstract modelling of the concepts of Supply, Demand and Payment.

<span id="core-concepts"></span>**Seller** — A building or improvement that produces and sells goods or Materials.

**Customer** (also called the **Buyer**) — A building that purchases goods or Materials, either as an end-consumer or to process them further before acting as a Seller of its output.

**Demand** is driven by the Customer, and flows backward in the supply chain. Implemented as a Production yield bonus to the Seller, representing increased effort to meet demand.

**Supply** is the output of the Seller's response to demand, i.e. the goods produced through that increased production, flowing forward in the supply chain. Implemented as a yield bonus to the Customer — mostly the Quarter's main yield, representing the value created by the supplied goods, but sometimes a more appropriate thematic yield.

**Payment** for provided Supply is implemented as a Gold yield bonus to the Seller.

> [!TIP]
> In my upcoming **Taxes & Politics mod**, this automatic payment element will be replaced by player-driven Taxation policies.

## Stage 1: Materials extraction

* Stage 1 of supply chains consist of standard game improvements (e.g. Wheat Farms, Cotton Plantations and Lumber Mills) that extract Materials from resources or features on the map, and sell them as inputs to stage 2 and 4 buildings.
* Materials mapped to supply chains are classified as either Base Materials or Specialty Materials.
* Standard game bonus resources in scope have mostly been classified as Base Materials, while standard game luxury resources can be either a Base Material or a Specialty Material, depending on their role in the specific supply chain (see [[design/materials|Materials]] for the resources each Quarter uses).
   * Some resources may be a Base Material in one supply chain, and a Specialty Material in another.
   * Standard game luxuries retain their standard Amenity effects, with Quarters offering supplementary local / regional amenities to provide further happiness management options.
* When the Monopolies & Corporations game mode is enabled, a mod setting becomes available that removes city-wide bonuses from Industry and Corporations improvements, as these bonuses are replaced by the effects of the Quarters.
   * With this setting enabled, Industries and Corporations now serve as highly productive and profitable sources of Base and Specialty Materials to Quarters instead.
   * Tourism from resource Monopolies remains unchanged by this mod, regardless of whether the resource is used by a Quarter or not.
* Stages 2 and 3 need an adjacent improved Base Material for supply. Stage 4 also needs an adjacent improved Specialty Material.
   * E.g. a "supplied Bakery" is a Bakery that has an improved Wheat Farm adjacent to it. Since the Water Mill / Wind Mill is a prerequisite for constructing the Bakery, this will result in a fully functioning chain from Wheat Farm, to Mill, to Bakery.

* Base Materials improvements: +1 Production and +1 Gold from each adjacent stage 2 building, and +1 of the Quarter's main yield in return.
   * In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.
* Specialty Materials improvements: +1 Production and +1 Gold from each adjacent stage 4 building, and +1 of the Quarter's main yield in return.
   * In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.

## Stage 2-4: Quarters

* Stages 2, 3 and 4 of supply chains are implemented as buildings inside of 8 new districts called Quarters, each dedicated to the goods supply chain of a specific industry, e.g. Baking or Textiles.
* All Quarters unlock at Craftsmanship and have a maintenance cost of 1 Gold.
* Each city can build one Quarter of each type. Each Quarter uses a district slot.
* On Standard speed, the first Quarter in each city costs 60 Production. Each additional Quarter in that city takes about 30 more Production to build than the previous one, before other bonuses.
   * Only the number of Quarters in that city matters. The game era, build order and Quarters in other cities have no effect.
   * The city builds each additional Quarter more slowly. The listed cost stays the same, as do purchase prices in Gold or Faith.

* While all Quarters gain Production and Gold yields from their activities, each Quarter has a main yield focus, e.g. Food for the Bakers' Quarter.
   * Buildings in the Quarter will provide this yield type as their main value proposition, although there is some thematic variance representing a part of the industry's evolution through the ages.
   * Specialists provide the base yield of the Quarter, as well as a thematic yield.

* Quarters interact with upstream and downstream links in their supply chain in two steps:

1. Adjacency bonuses are initially used to abstractly represent the interaction between the Quarter and other game elements that are adjacent to it.
   * These flat yields help small cities and reflect the Quarter's potential for production and trade.
   * District adjacencies are bi-directional in order to guide the placement of both the Quarter and other districts, as adjacent districts are key to productive Quarters once the later stages of the supply chain are constructed.

   * +1 Production from each adjacent Base or Specialty Materials resource in this supply chain.
      * Both improved and unimproved resources count.
   * +1 Gold from each adjacent Sales District, and +1 of the Quarter's main yield in return.
      * The Gold represents a guild's charter fee. The return yield can vary with the goods sold. For example, a Harbor receives +1 Production from the Tailors' Quarter.
      * The Commercial Hub is a Sales District for every Quarter because the Market buys all consumer goods. Unique districts count as the districts they replace.
      * With City Lights:
         * +1 Production from each adjacent Rural Community, and +1 of the Quarter's main yield in return.
         * +1 Gold from each adjacent Urban Borough, and +1 of the Quarter's main yield in return.
   * +1 Production from each adjacent Quarter that supplies goods this Quarter needs, and +1 Gold in return.
   * +1 Production from every 2 adjacent River segments. The Bakers' Quarter requires a Water Mill for this bonus. A Wind Mill grants +1 Production on Hills instead.

2. Transactions between actors (suppliers, processors and customers) in the supply chain are then used as the basis for more detailed relationships, and are generally implemented as yields on adjacent buildings that are part of the transaction.

   Adjacent buildings can trade without improved materials. Stage 2 buildings buy from adjacent Base Materials improvements. Stage 4 buildings buy from adjacent Specialty Materials improvements.

### Stage 2 – Intermediary goods building

Procures various Base Materials from stage 1 suppliers and processes those into intermediary goods (e.g. flour, textiles) to sell to customers. These customers could be both downstream actors in its supply chain for further processing (stages 3 and 4), as well as consumers for direct use.

* Stage 2 buildings unlock with appropriate technologies or civics
* Low construction and maintenance cost
* Provide flat yields from transactions with other supply chain actors, and are designed to support smaller cities by exploiting resources on the map, benefiting wide play.

* +1 of the Quarter's main yield from each adjacent Base Materials improvement in this supply chain, and +1 Production and +1 Gold in return.
   * In Monopolies & Corporations, all three yields increase to +2 for an Industry or +3 for a Corporation.

* The stage 2 building processes these materials into intermediary goods. Maintenance costs 2 Gold per turn.

* Stage 2 buildings sell intermediary goods to local producers and adjacent customers. A Water Mill or Wind Mill can supply only one Granary.
   * +1 Production and +1 Gold from the local stage 3 and stage 4 buildings, providing +1 of the Quarter's main yield to each in return.
   * +1 Production and +1 Gold from each adjacent customer building, and +1 of the customer's designated yield in return.
      * At the required technology or civic, a customer adjacent to a supplied stage 2 building establishes a Service.
      * The Service grants its benefit and adds one Citizen slot unless the host is the City Center.
      * The Service also provides +1 Great Person point per turn of the relevant type.

### Stage 3 – Consumer goods building

Procures intermediary goods from a stage 2 supplier in the Quarter, and processes those into consumer goods (e.g. Bakery, Tailor, Carpenter) ready for sale to the general city population.

* Most stage 3 buildings unlock at Guilds, with some thematic variation.
* Requires a stage 2 (intermediary goods) building in the Quarter.
* Medium construction and maintenance cost.
* These buildings provide the dual benefit of a minor flat yield, as well as a yield that scales with each Citizen in the city, good for growing cities.

* +1 of the Quarter's main yield from the local stage 2 building, and +1 Production and +1 Gold in return.

* Processes intermediary goods into consumer goods in two ways:
   * Processing the intermediary goods supplied by the stage 2 building at a cost of 2 Gold per turn in maintenance.
   * Adding +1 Citizen slot, and granting +2 of the main yield of the Quarter (supply) to Citizens in the Quarter.

* Every stage 3 building sells consumer goods to the Market. Some also supply other customers, such as the Temple or Armory.

   * +0.1 Production and +0.1 Gold from each adjacent Market or other eligible customer building per Citizen in its city, and +0.1 of the Quarter's main yield per Citizen to that city in return.
      * Unique buildings count as the buildings they replace at every stage.
      * Both sides of the sale use the **customer city's population**. Count each customer separately.
      * At the required technology or civic, the designated customer establishes a Service if the stage 3 building is supplied.
      * The Service grants its benefit and adds one Citizen slot to the customer district.
      * The Service also provides +1 Great Person point per turn of the relevant type.

   * +1 Production and +1 Gold from each incoming trade route, and +1 of the Quarter's main yield and +1 Amenity to the origin city in return, if the stage 3 building is locally supplied and the origin city does not have a Quarter of this type.
      * Trade routes allow sales even without an adjacent customer building.

### Stage 4 - Specialty goods building

Procures intermediary goods from a stage 2 supplier in the Quarter and various Specialty Materials from stage 1 suppliers, and transforms them into specialty goods (e.g. Café, Fashion House, Luthier) for sale to select customers.

* Most stage 4 buildings unlock at Humanism, with some unlocking at more appropriate Renaissance techs or civics.
* Requires a stage 2 (intermediary goods) building in the Quarter.
* This means that there is a fork in the progression tree for supply chain stages, with a stage 3 building not being required for a stage 4 building.
* Scaling yields that support tall play and large cities.
* High construction and maintenance cost.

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

   * +1 Production and +1 Gold from each incoming trade route, and +1 of the Quarter's main yield and +1 Amenity to the origin city in return, if the stage 4 building is locally supplied and the origin city does not have a Quarter of this type.
      * Trade routes allow sales even without an adjacent customer building.

## Stage 5: Services

Services are the capstones of well-planned supply chains and represent how a stable goods economy enables a service economy. Services are implemented as an invisible building granted in the adjacent customer district once the appropriate supplier, customer, era unlock, and material-supply requirements are all met.

The customer building defines the destination and theme of the Service, while the supplied Quarter defines the industry that makes it viable. For example, a supplied Café can support:

* a Groundskeeper in an adjacent Entertainment Complex with a Zoo.
* a Ride Technician in an adjacent Water Park with a Ferris Wheel.
* a Horticulturist in an adjacent Garden (Leugi) with a Conservatory.

Gameplay-wise, Services normally grant a Citizen slot in specialist-capable host districts and apply the value created by the completed supply chain: growth, housing, tourism, or another thematic effect. This keeps the chain readable: goods create recurring customers, recurring customers create local occupations, and those occupations expand the city's specialist capacity where the game supports it.

Alternate Quarter-building art follows the same activation conditions as the related Service: the appropriate era unlock, the required adjacent improved Material supply, and an eligible adjacent customer. It illustrates the visible impact of the industry that enabled the Service, or the changed activity around the Quarter once that Service relationship is in place; it is not a visual indicator for every ordinary adjacent-building transaction.

**Eurekas and Inspirations**

On the standard research trees, five boosts reward the industries you develop. You can earn them before any related Service opens. For instance, once your Textile Workshop supplies sailcloth to a Lighthouse, you gain the Inspiration for Naval Tradition. Completing the civic lets the Harbor establish a Dockmaster if the supply chain is still working.

| Research | What earns the boost |
|---|---|
| Feudalism | A supplied Water Mill or Wind Mill adjacent to a Granary |
| Naval Tradition | A supplied Textile Workshop adjacent to a Lighthouse |
| Guilds | Two different supplied Stage 2 supply chains anywhere in your civilization. Water Mills and Wind Mills both count toward the Bakers' supply chain. |
| Opera and Ballet | A supplied Fashion House adjacent to an Amphitheater |
| Chemistry | A supplied Alchemist adjacent to a University |

Each producer needs an adjacent improved Base Material. The Fashion House and Alchemist also need an adjacent improved Specialty Material. For Guilds, the producers can be in different cities and need no adjacent customers. Once earned, the boost survives a break in supply.

These objectives replace the usual ones. You can still research every technology and civic without building a Quarter. [[Extras/compatibility|Grand Eras]] shares the Feudalism, Guilds and Opera and Ballet objectives and has its own set of Eurekas and Inspirations.

---

This diagram brings the five supply chain stages together. It shows what each participant receives, from the first improved resource to the customers who support local [[social-classes|Service Providers]].
