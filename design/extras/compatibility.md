---
title: Compatibility
---

You can play all three Quarters with **Rise and Fall** and **Gathering Storm** alone. All the additional mods and game modes below are optional. Civ Supply Chains (CSC) detects supported mods when you start a game and loads the relevant changes automatically.

## Setup & multiplayer

* **Starting a game.** Choose your resource mods and game modes before generating the map. Open **Advanced Setup → Civ Supply Chains** to change the defaults. Keep the same gameplay mods enabled when you return to a save.
* **Multiplayer and hotseat.** Both modes are enabled in the mod. Use the same gameplay mods and versions on every machine. The extra AI planning described below runs in single-player only. Multiplayer synchronization still needs testing across two machines.
* **Dependencies.** CSC includes its own adjacency system and Supply Chains lens. You can play without Modular Adjacency Bonuses, More Lenses or Community Extension.

## Gameplay

### Resources

The [[design/materials|Materials]] page shows every resource used by the three playable Quarters, with icons and sources. Flax comes with CSC. The following mods give you more ways to supply the same buildings.

| Resource mod | What it adds to the current supply chains |
| --- | --- |
| [Resourceful 2](https://steamcommunity.com/sharedfiles/filedetails/?id=1369684991) | All three Quarters gain options. For example, Barley feeds the Mills, Bamboo supplies the Textile Workshop and Medicinal Herbs supply the Herbalist. Poppies can serve the Café or the Herbalist. |
| [Latin American Resources](https://steamcommunity.com/sharedfiles/filedetails/?id=2155632734) | Quinoa for Bakers, Coca and Yerba Mate for Apothecaries, and Llamas for Tailors when animal resources are enabled. |
| [Cannabis and Hemp](https://steamcommunity.com/sharedfiles/filedetails/?id=1302739491) | Hemp supplies both Tailors and Apothecaries. Cannabis also supplies Apothecaries. |
| [Sukritact’s Resources](https://steamcommunity.com/sharedfiles/filedetails/?id=1150492115) | Gold is a Specialty Material for the Fashion House and the Alchemist. |
| [Sukritact’s Oceans](https://steamcommunity.com/sharedfiles/filedetails/?id=2542898147) | Kelp counts as a Base Material for Apothecaries even though it is a feature. Fishing Boats on Fish or Crabs in Kelp can supply an Herbalist. Coral also qualifies with animal resources enabled. |

[CIVITAS Resources](https://steamcommunity.com/sharedfiles/filedetails/?id=1293801965) and [Wetlands](https://steamcommunity.com/sharedfiles/filedetails/?id=2135724456) have mappings for upcoming industries. They supply none of the three playable Quarters yet.

**Combining resource packs.** When two packs add the same resource, CSC keeps one version. CSC prefers Gold from Sukritact’s Resources, Coral from Sukritact’s Oceans and Potatoes from Latin American Resources over the Resourceful 2 equivalents.

**Map settings**

* **Include animal resources** is off by default. Enable it to supply Bakers with Dairy (Cattle) and Honey, Tailors with Wool (Sheep), and Apothecaries with Honey. It also enables Llamas, Cashmere, Coral and Sponge where available.
* **Remove unused modded resources** (on by default) removes selected resources from supported packs. Turn it off to keep those resources for other uses. The duplicate rules above still apply.
* **Additional Quarter resources** (on by default) adds suitable deposits during map generation and leaves existing deposits in place. It scales with resource abundance, including [Truly Abundant Resources](https://steamcommunity.com/sharedfiles/filedetails/?id=901009089). It currently improves placement options for Tailors while preserving existing Bakers’ sites. It does not add deposits specifically for Apothecaries or change an existing save.

### Monopolies & Corporations

This optional game mode makes improved materials more valuable. An Industry doubles all three yields of a [[materials-extraction|material transaction]]. A Corporation triples them. For example, a Cotton Industry receives +2 Production and +2 Gold from an adjacent Textile Workshop, which receives +2 Culture in return.

**Remove M&C City Bonuses** appears when the mode is active and defaults to on. It removes the passive city-wide bonuses from Industries and Corporations. Turn it off to keep those bonuses alongside the stronger material exchanges. Monopoly Tourism is unchanged either way.

### Grand Eras

Enable [6T – Grand Eras](https://steamcommunity.com/sharedfiles/filedetails/?id=2769967307) in the schematic settings to see JNR’s research tree on the Quarter pages. Construction costs, building prerequisites and local supply requirements stay the same.

| Building, Service or policy | Standard unlock | Grand Eras unlock |
| --- | --- | --- |
| Bakery | Guilds | Merchant Leagues |
| Market Rights | Medieval Faires | Merchant Leagues |
| Tailor | Guilds | Estates |
| Cloth Halls | Medieval Faires | Estates |
| Herbalist | Irrigation | Calendar |
| Apothecary | Guilds | Monasticism |
| Alchemist | The Enlightenment | Alchemy |
| Groundskeeper, Ride Technician and Horticulturist | Urbanization | Conservation |
| Sacristan | Divine Right | Patronage |
| Incense Bearer | Mysticism | Consecration |
| Surgeon | Gunpowder | Metal Casting |
| Pharmacologist | Chemistry | Medicine |

**Policies.** In the standard game, Medieval Faires unlocks both Market Rights and Cloth Halls. Grand Eras pairs **Market Rights** with the Bakery at Merchant Leagues and **Cloth Halls** with the Tailor at Estates. Both civics lead to Guilds, where **Journeymen** unlocks on both trees. All other [[design/gameplay-integrations#economic-policies|supply chain policies]] keep their standard civic.

The Grand Eras research trees show when each Service unlocks. The Dockmaster’s naval Production bonus also covers the added Post-Classical era.

<!-- Grand Eras objectives from gameplay/boosts.md -->

**Great People.** Li Shizhen grants the Eureka for Medicine instead of Chemistry, following the Pharmacologist’s unlock.

### Extended Eras

[Extended Eras](https://steamcommunity.com/sharedfiles/filedetails/?id=2123444827) slows research without increasing the Production cost of Quarter buildings. You have more time to develop each stage of a supply chain before the next one unlocks.

Extended Eras sets the base value of Eurekas and Inspirations to **25%** of the research cost. If you also use Grand Eras, build 2 Textile Workshops to earn the 25% Eureka for Spinning Wheel.

### Better Balanced Game

With [Better Balanced Game 7.5.1](https://github.com/CivilizationVIBetterBalancedGame/BetterBalancedGame/releases/tag/7.5.1), build a Water Mill or Wind Mill in the [[quarters/bakers|Bakers’ Quarter]]. Both use CSC’s supply chain rules. Neither gives BBG’s citywide Production bonus to Farms or Terrace Farms. Babylon’s Palgum keeps its BBG bonuses.

Select a Trader to see Quarter deliveries alongside the route’s regular yields. On routes to a city-state where your Amani is established, the panel includes her +2 Food and +2 Production.

### City Lights

[City Lights](https://steamcommunity.com/sharedfiles/filedetails/?id=2190389813) adds two district exchanges to all three Quarters. Each adjacent Rural Community gives the Quarter +1 Production. Each adjacent Urban Borough gives it +1 Gold. In return, either district receives +1 of the Quarter’s main yield — Food from Bakers, Culture from Tailors or Science from Apothecaries.

The City Lights Craftsmen’s Quarter improvement appears as **Prospectors’ Guild**. A Trading Post on a qualifying Specialty Material can supply the Café.

### Garden District

[Leugi’s Greenery: Garden District](https://steamcommunity.com/sharedfiles/filedetails/?id=2937953680) adds a customer to the [[quarters/bakers|Bakers’ Quarter]]. An adjacent Garden gives the Quarter +1 Gold and receives +1 Culture in return.

For every five Citizens in the Conservatory’s city, an adjacent Café receives +1 Production and +1 Gold and returns +1 Culture. This exchange works before the Service unlocks.

At Urbanization, or Conservation with Grand Eras, a Conservatory beside a locally supplied Café establishes a **Horticulturist**. The Garden gains one Citizen slot, plus +2 Tourism and +1 Great Artist point per adjacent supplied Café.

## UI

**[[design/user-interface|Supply Chains lens]].** Open the lens menu or hold **Q** and press **1** for Bakers, **2** for Tailors or **3** for Apothecaries. Select a Quarter or Service icon to focus on its connections. The lens works with the standard menu and [More Lenses](https://steamcommunity.com/sharedfiles/filedetails/?id=871712879).

<!-- gallery: interface -->

| UI mod | What to look for |
| --- | --- |
| [Real Great People](https://steamcommunity.com/sharedfiles/filedetails/?id=900089445) | With Infixo’s mod enabled, portraits of the [[design/gameplay-integrations|new Great People]] appear on the Great People screen and in the Civilopedia. You can recruit all twelve and use their abilities with or without this UI mod. |
| [Detailed Map Tacks](https://steamcommunity.com/sharedfiles/filedetails/?id=2428969051) | District tacks include Quarter adjacencies. The Bakers’ forecast shows possible Mill bonuses separately until you build a Mill. Tacks do not predict building transactions or Services. |
| [Sukritact’s More City and Unit Info Stack](https://steamcommunity.com/sharedfiles/filedetails/?id=2781905367) | The city panel lists active supply chain effects. Enable **Suppress supply chain notifications** to silence pop-ups while keeping this list. Notifications are on by default. |
| [Sukritact’s Simple UI Adjustments](https://steamcommunity.com/sharedfiles/filedetails/?id=939149009) | Imported yields appear under **Outgoing Trade Routes** in the origin city. The destination’s Production and Gold stay with its buildings. Plot tooltips also show Services hosted by Wonders. |
| [Better Trade Screen](https://steamcommunity.com/sharedfiles/filedetails/?id=873246701) | Route previews and the trade overview include eligible imports, exports and Amenities on domestic and international routes. The selected Trader panel also shows CSC effects. |
| [Better Report Screen](https://steamcommunity.com/sharedfiles/filedetails/?id=1312585482) and [Extended Policy Cards](https://steamcommunity.com/sharedfiles/filedetails/?id=2266952591) | Better Report Screen calculates the extra Quarter yields from district adjacency policies. Extended Policy Cards uses those estimates on the cards themselves. |

<!-- gallery: trade-and-policies -->

Other mods that replace the same placement panels, trade screens or tooltips may hide parts of the display. If a preview is missing, check the city’s actual yields before assuming the exchange has stopped.

## AI

**Single-player.** CSC includes AI Lite. It helps computer players weigh Quarter locations, nearby materials and pairs of buildings that can trade. It works with the standard AI and requires no separate AI download. The additional planning can increase turn times.

**[RomanHoliday’s AI Rework v5](https://steamcommunity.com/sharedfiles/filedetails/?id=3840533557).** With its district planner enabled, RomanHoliday’s AI handles early district placement and spending. CSC supplies guidance on Quarter sites and related buildings. Disabling that planner also disables CSC’s extra planning for that combination. The underlying supply chain rules still apply.

The v5 integration has been tested in single-player games. Other AI overhauls and earlier versions of RomanHoliday’s AI have no dedicated integration.
