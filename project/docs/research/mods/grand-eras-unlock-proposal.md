# Grand Eras compatibility

Implemented and tested on 27 December 2026 against [JNR's Grand Eras (6T Core)](https://steamcommunity.com/sharedfiles/filedetails/?id=2769967307), Workshop item 2769967307, version 31. This replaces the October draft. The five parked Quarters remain disabled.

## Progression

All three Quarters open at Craftsmanship. A player can claim a site early, establish production and prepare the adjacent customer before researching its Service. Stages 3 and 4 remain independent investments after Stage 2. Research does not replace the required improved materials, ownership, adjacency or operating customer.

| Building | Research in 6T | Customer | Service research in 6T |
| --- | --- | --- | --- |
| Water Mill / Wind Mill | Engineering / Machinery | Granary | Storekeeper at Feudalism |
| Bakery | Merchant Leagues | Market | Innkeeper at Medieval Faires |
| Café | The Enlightenment | Zoo, Ferris Wheel, optional Conservatory | Groundskeeper, Ride Technician and Horticulturist at Conservation |
| Textile Workshop | Construction | Lighthouse | Dockmaster at Naval Tradition |
| Tailor | Estates | Temple | Sacristan at Patronage |
| Fashion House | Humanism | Amphitheater, Bolshoi, Broadway, Sydney | Stage Manager and all three Wonder Services at Opera and Ballet |
| Herbalist | Calendar | Shrine | Incense Bearer at Consecration |
| Apothecary | Monasticism | Armory | Surgeon at Metal Casting |
| Alchemist | Alchemy | University | Pharmacologist at Medicine |

In the normal trees, Feudalism leads through Merchant Leagues to Medieval Faires. The river site gets an earlier Mill, while Machinery brings wind power in early Post-Classical. Conservation follows Natural History, giving the Ferris Wheel time to open. Biology and Medicine open the Zoo and Conservatory on the separate Science tree.

Estates represents household orders for clothing. Patronage brings ceremonial commissions and requires both Estates and Divine Right. Theology is also on this path. Inland Tailors can pursue these orders without Naval Tradition. The separate coastal market for sailcloth opens before Spinning Wheel. The three Wonder Services still wait for their own adjacent hosts, even if the player already has Opera and Ballet.

Calendar opens Plantations. Consecration requires both Craftsmanship and Mysticism, which opens the Shrine. After the Herbalist, Culture and Science offer independent paths. Post-Classical Monasticism connects the Apothecary to monastic gardens and infirmaries. Requisitions unlocks the Armory. Metal Casting, the first shared successor to Gunpowder and Requisitions, unlocks the Surgeon.

Medieval Alchemy opens the Alchemist and brings regional Amenities forward one era from Renaissance Printing. The building costs and material requirements stay the same. The Pharmacologist still needs Medicine and an adjacent University.

Same-tree prerequisites give research order only. Science and Culture can develop independently, and Tech and Civic Shuffle changes the graph.

## Integration

- Both actions use the existing ModSupport_6T criterion. The gameplay and text files run at 16000, after 6T's boost migration (12000), ordinary customer changes (13000) and special tree population (15000). The base CSC definitions remain the source of costs, construction prerequisites and effects.
- [Gameplay patch](../../../../Civ%20Supply%20Chains/ModSupport/ModSupport_6T.sql) changes five building prerequisites and five requirement arguments. All affected effects and art properties continue to use their existing requirement sets. The extra Dockmaster rows copy only the Classical naval Production attachments and effects for the new Post-Classical era.
- 6T clears research descriptions. Its CivicSpecialUnlockables and TechSpecialUnlockables expose the Service buildings' existing icons, tooltips and Civilopedia pages. Joining the registered buildings picks up the optional Horticulturist. Ordinary buildings appear through their own research fields.
- [Text patch](../../../localization/ModSupport_6T_TEXT.md) replaces five English unlock names and adds the Eureka text. Base, Garden, Monopolies and combined text variants reference the same names. Customer descriptions and Civilopedia entries use them too. No inverse mod criterion is needed. Edit the Markdown sources and regenerate the SQL.
- Removing the vanilla Water Mill can remove its Construction Eureka before 6T moves it to Spinning Wheel. Fill the missing objective with two Textile Workshops or convert the surviving vanilla Water Mill objective. Preserve a surviving third-party objective. 6T still assigns Ancient Walls to Construction.

## Eureka ownership

| Technology | CSC alone | CSC with Grand Eras |
|---|---|---|
| Engineering | Build 2 Quarters | Build 3 Mines |
| Construction | Build Ancient Walls | Build Ancient Walls |
| Apprenticeship (Paper in Grand Eras) | Build 3 Mines | Build an Aqueduct |
| Spinning Wheel | Absent | Build 2 Textile Workshops |

Deleting the Water Mill cascades through the foreign key on Boosts.BuildingType. Without Grand Eras, [CSC_Eurekas.sql](../../../../Civ%20Supply%20Chains/Data/CSC_Eurekas.sql) fills the empty Construction slot after the Quarter definitions and repurposes the vanilla Engineering objective. The native district trigger only accepts one district type. [CSC_EngineeringEureka.lua](../../../../Civ%20Supply%20Chains/Lua_UI/CSC_EngineeringEureka.lua) therefore checks the player's completed Quarters when a Quarter finishes. Two of the same kind in different cities qualify. The game records the reward and applies its own boost percentage.

Both actions require NoGrandEras. Grand Eras needs the original Engineering row to move Ancient Walls to Construction at load order 12000. The [shared text](../../../localization/CSC_ALL_TEXT.md) uses distinct keys so it cannot change the wording of those moved objectives.

## Apothecaries’ research update, 29 December 2026

The GE text action overrides the Supply Chains paragraphs for the Herbalist, Apothecary and Alchemist. CSC alone retains Guilds and The Enlightenment. The [interactive atlas source](../../../tools/grand_eras_atlas/build.py) opens on Apothecaries. Rebuild it with the original tree PNGs or reuse the images embedded in an earlier atlas.

The SDK rebuild installed both GE files. Replaying the installed patch on an in-memory copy of the 28 December GE database changed only the two expected building prerequisites, preserved all 164 boost rows and passed foreign key checks. The eight localization combinations passed. Both atlas markers and the Quarter flow passed at widths of 320, 390, 1024 and 1440 pixels. The live sessions below predate these two research changes.

## Eureka verification, 28 December 2026

Two DX11 Gathering Storm configurations used the same Tiny Continents seeds as the integration checks below. FireTuner placed districts, buildings and improvements on eligible plots and read each player's boost state and research progress. The test read the objective and story through the UI's Locale.Lookup.

- CSC alone awarded Construction for Ancient Walls. One Tailors' Quarter, a Campus and a 10% complete Apothecaries' Quarter left Engineering at zero. Adding a finished Bakers' Quarter awarded Engineering once. Another player earned it with two Apothecaries' Quarters in different cities. The third Mine awarded Apprenticeship.
- With Grand Eras, neither base action loaded. Two finished Quarters gave no Engineering progress. Ancient Walls awarded Construction, the third Mine awarded Engineering, an Aqueduct awarded Paper and the second Textile Workshop awarded Spinning Wheel. All 164 rows in Boosts matched the previous Grand Eras integration snapshot, including the trigger and story keys.

The final CSC-only run verified that Engineering and Construction notifications both carried BOOST_SOURCE_TRIGGER (0), which selects the objective's own story. Both configurations passed gameplay database validation. These checks cover completed construction in fresh games. City transfers, existing saves, multiplayer and visual popup layout were outside the test.

## Service and tree verification, 27 December 2026

A fresh SDK build from main plus this patch loaded in two DX11 Gathering Storm sessions. Both used Continents, Tiny, game seed 18122601 and map seed 18122602. FireTuner established the following in a disposable game with 6T, Leugi's Garden and Monopolies and Corporations.

- The five changed prerequisites and five Service requirements matched the table. The Civics and Tech tree contexts reported the correct entries and icon lookups for the moved Services, zero CSC entries on the five old nodes and four entries at Opera and Ballet. All 14 custom Service tooltips resolved. The combined Café text included the Industry and Conservatory clauses.
- Native Settlers founded four cities. The fixtures granted research and placed buildings and improved materials on checked plots. The first Textile Workshop left Spinning Wheel unboosted. The second triggered the Eureka. The loaded objective was 40%, two Workshops.
- A supplied Tailor beside a Temple activated the Sacristan at Patronage. A supplied Herbalist, Apothecary and Alchemist beside a Shrine, Armory and University activated in turn at Consecration, Metal Casting and Medicine. The Surgeon healing property went from 0 to 10. Pillaging Copper disabled the Pharmacologist while the other two effects stayed active.
- A supplied Café next to a Zoo and Conservatory activated both Services at Conservation. A second Café with no Bakery beside a Ferris Wheel activated its Ride Technician at the same civic. The tested producer effect properties went inactive on supply loss and returned on repair. Established Service buildings remained.
- The CSC-only session had the original building and Service requirements. All eleven sampled producer and customer descriptions showed the original research names, and the five original research descriptions contained Service text. Both gameplay databases passed foreign key validation. No Lua runtime errors appeared during the checks. The frontend logged unrelated duplicate CurrentClickouts localization tags.

Run [the regression tests](../../../tools/quarter_contracts/tests/test_grand_eras.py) with CSC_GAMEPLAY_DATABASE pointing to a CSC snapshot. They cover action criteria, the eight text combinations, prerequisites, Service registration, the missing boost and the three Post-Classical Dockmaster classes. The live checks used the tree data and localized strings. Screen layout, modded Post-Classical ship production, third-party boost variants, save/reload and long-run balance remain unverified. In particular, watch the Great Prophet race, the frequency of a second Workshop and the earlier Science bonus at Medicine.
