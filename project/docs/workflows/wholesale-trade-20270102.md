# Wholesale Trade and Storekeeper verification, 2 January 2027

[Gameplay rules](../../../design/gameplay/policies.md) and [Bakers' Quarter](../../../design/quarters/bakers.md)

## Implementation

Magnus retains the Industrialist promotion slot. The route evaluator checks the destination's established Wholesale Trade property for all Stage 2 sales. Each channel still checks local supply and the absence of the corresponding Quarter at the origin. Both Mills, the Textile Workshop and the Herbalist use the same generator in the transaction processor before the recipient checks. Flour no longer depends on a Service. Stage 2 sales grant no Amenities and stay outside finished-goods bonuses.

Storekeeper retains the existing Feudalism, adjacent Granary and local supply checks and Great Engineer point. Each Mill attaches Food to the qualifying Granary. The first point follows Service activation. For the other two points the game counts the player's eligible improvements around the Mill, selecting either the adjacent or extended range. This counts a supplier once and leaves ordinary purchases uncapped. In the first trial the mirrored purchase count lagged when adding a distant Farm. The final implementation uses native collection thresholds and needs no Community Extension.

## In-game checks

DX11, Gathering Storm, 18 usual mods including Grand Eras, City Lights, Sukritact's Simple UI Adjustments and Better Trade Screen. Community Extension disabled. FireTuner runs wholesale01 and wholesale02. The second run used the final Granary rules.

* In the capital the Wind Mill was on 1218 and the adjacent Wheat Farm on 1217. A second adjacent Farm raised the Granary from 3 to 4 Food before Liang established. Pillaging it restored 3.
* On turn 6 with Putting-Out System, adding Farms on 1097, 1098 and 1156 gave the following building yields. The Granary includes 1 base Food and 1 from its ordinary exchange.

| Suppliers | Mill Food | Storekeeper Food | Granary Food |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 3 |
| 2 | 2 | 2 | 4 |
| 3 | 3 | 3 | 5 |
| 4 | 4 | 3 | 5 |

* Pillaging the only adjacent supplier left three distant purchases, disabled the Service and returned the Granary to 2 Food. Repair restored 5. Removing and restoring the distant Farms in turn produced 5, 4, 3, 4, 5 and 5 Food within the turn.
* Reassigning Liang cleared the city and plot flags immediately. On turn 6 the displayed Mill and Granary yields remained 4 and 5. On turn 7 they read 1 and 3. Check both buildings after turn processing when testing reassignment.
* An existing domestic route from Fortaleza to Porto Alegre gained all three exports when Magnus established. The destination had a Water Mill without a Granary, a Textile Workshop and an Herbalist. The earlier run also exercised Wind Mill exports. Each seller gained 1 Production and 1 Gold. Pillaging each supplier separately removed its seller's payment and lowered Fortaleza's Food from 7 to 6, Culture from 2.296875 to 1.296875 or Science from 1.5 to 0.5. Repairs restored each sale.
* Reassigning Magnus cleared all three imports and payments immediately. Domestic Food dropped by 3 including 2 from Surplus Logistics. Amenities remained at 3. International routes and matching Quarter exclusions were checked separately with the Lua route tests.

## Review

Copilot identified the flour-specific reader exception, payment checks, Governor refresh and timing risk of the mirrored purchase count. The shared Stage 2 gate uses the existing stage field because every intermediary sale requires the same promotion. A separate governor column would repeat this rule.

Copilot gemini-4-neon took 98.72 seconds and 34.042095 AI credits. It used 269,849 input tokens (199,653 cached, 0 cache writes) and 6,659 output tokens (3,975 reasoning).
