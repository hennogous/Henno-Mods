# Economic policies and Governors, 1 January 2027

[Player rules](../../../design/gameplay/policies.md) · [Gameplay contract](../../specs/gameplay/policies.yaml)

## What changes

The eight Economic cards replace the earlier nine-card set. Retire Assize of Bread, Cloth Halls, Pharmacopoeias, Army Commissariat and Export Bounties. The standard policies for districts receiving Quarter adjacency still work. Leave the Gold amounts on ordinary sales unchanged. Journeymen pays staffed positions. National Market and Liang can cause additional ordinary sales, each at the normal price.

Add a local benefit to each existing promotion and retain its original text, modifiers, prerequisite links and position. Liang’s district construction remit extends to siting workshops. Magnus’s industrial Production now rewards processors with local buyers. Reyna’s population-based city income pairs with the customer side of population-scaled specialty demand. Tax Collector keeps its vanilla Gold. Court Patronage changes only the buyer’s return. The three benefits end when their Governors leave.

## Live checks

Two fresh Gathering Storm DX11 games used the FireTuner harness with isolated mod copies. A test-only SQL tail gave 18 titles and set establishment time to zero. The ordinary package contains neither override. Create a 13-population test customer, a Market next to all three Quarters, a staffed building in each, and a supplied Bakery Service. Swap cards through the policy UI operation. Appoint, assign and promote through GovernorPanel. Add a Café, Theater Square and a second Bakers’ city with a Trader for the route checks.

| Check | Observation |
| --- | --- |
| Guild Charters | Café forecast 13 → 11 → 13 turns. In the second city the Tailors’ Quarter went 21 → 16 → 21 and Wind Mill 19 → 16 → 19. These are queue estimates. |
| Rural Crafts | With Liang, two distant Wheat Farms each rose from 2 to 3 Production. Coffee with two buyers rose from 3 to 5. Gold held at 1 on each Farm and 4 on Coffee. Removing the card reversed the extra Production. |
| Journeymen | One worker in each Quarter raised Production from 19.96 to 25.96. Net Gold rose from 41.96 to 43.96, including the loss of God King’s 1 Gold. Both returned to baseline. |
| Market Rights | Three adjacent sellers took Amenities from 7 to 10 and back to 7. |
| Industrial Schools | One purchase in each industry gave 1 Food, 1 Culture and 1 Science. With Liang, three Mill purchases and a Café purchase gave 4 extra Food, from 29.32 to 33.32. |
| National Market | A real domestic Trader between two Bakers’ cities gained the Café import and corresponding export only while slotted. Consumer goods stayed blocked. Removing the adjacent Wheat cut the export even with Liang present. |
| Mechanics’ Institutes | One host district took Science from 12.82 to 14.82 and back. |
| Great Exhibitions | One live Service raised the city center’s GetTourismAt result from 0 to 3 and back. The active native modifier had one subject and Amount 3. |
| Liang | First run exposed a stale native promotion requirement. After changing to a Quarter plot gate, promoting in place raised Mill purchases from 1 to 3. Replacing Liang reduced them to 1 and reassigning her restored 3. With only distant Wheat there were still 2 purchases, zero Bakery supply and zero active Bakery Services. Restoring adjacent Wheat restored supply, Service and export. |
| Magnus | Three internal sales gave 6 Production, from 19.96 to 25.96. Adding a Café gave the Mill a second buyer. The second game recorded internal counts of 2, 1 and 1. |
| Reyna | Amphitheater Culture returned by the transaction was 2 → 4 → 2. The Fashion House return stayed at 2. |

The game resolved all eight English policy names and descriptions and all three combined promotion texts. Both sessions closed, checked all 145 mod preferences, restored six autosaves and removed the temporary mod. Some WorldBuilder-assigned plots failed to receive native plot yields, so the seller checks above used naturally owned tiles. Database log localization collisions referenced Firaxis CurrentClickouts. No CSC gameplay load or Lua runtime errors were observed in the second game.

## Verification boundaries

Standard and Grand Eras gameplay contracts, localized text generation, Quarter validation for Tailors and Apothecaries, mapped materials including Bakers, building variants, route and transaction suites, multiplayer fixtures, lens checks and site verification passed. Adjacency tests replayed both a pre-change cache and the new game database, covering 392 gameplay/UI cases each. The dedicated Bakers design contract does not exist. Use the mapped-resource and building-description tests for Bakers.

After the live runs, the cleanup path was hardened for removing an extended Quarter when its type is already unknown. Offline tests cover that case, two occupations sharing one district, duplicate suppliers, Wonder exclusion from Science, and buyer-only patronage across city boundaries. The Sales Civilopedia also gained the domestic exception. No live multiplayer, Grand Eras, M&C or old-save migration run was performed. Normal establishment delays and full-turn Tourism accumulation remain outside these measurements.

Build with project/tools/adjacencies/build_test_package.py and the installed cooked art. The Firaxis manifest task produced 950 files. All changed runtime files matched the repository byte for byte. The installed mod was left in place.

## Independent review

GitHub Copilot recommended preserving vanilla promotion effects, reusing complete purchase and Service eligibility after integrations, targeting only Reyna’s customer and refreshing on government or Governor changes. Adopted those recommendations. Magnus counts two possible in-Quarter purchases directly. Routing them through the Trade Route snapshot would omit cities with no Trader. The suggested REQUIREMENT_CITY_PROPERTY_MATCHES and EFFECT_ADJUST_PLOT_PROPERTY were absent from the installed game database. The synchronized gameplay mirror instead reads native city modifiers and publishes plot properties. The second game confirmed both sides of Liang’s exchange after promotion in place.

Reported model gemini-4-neon. Elapsed 129.25 seconds, 42.78951 AI credits, 384,836 input tokens (303,494 cached, zero cache writes) and 9,223 output tokens (5,641 reasoning).
