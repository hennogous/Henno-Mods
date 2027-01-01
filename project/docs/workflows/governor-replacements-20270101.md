# Governor replacements, 1 January 2027

[Player rules](../../../design/gameplay/policies.md) · [Earlier additive experiment](economic-policies-20270101.md)

## Consumer Credit and Great Exhibitions

These rules supersede the original Reyna and Pingala experiment below. The promotion IDs and prerequisites stay in place. The former 3-Citizen specialty step and Tourism per Service are retired.

* **Consumer Credit** reads the customer's promotion on each adjacent Stage 3 sale before aggregation. Keep the ordinary seller rate for Production and optional Gold. Only the credited share contributes a second Production rate. The customer's main yield doubles. Both use the existing Q8 rates per Citizen. The population census, Stage 4 and Trade Routes remain unchanged.
* **Great Exhibitions** groups Stage 4 trade channels by Quarter. Count a supplied, intact local producer or one or more accepted imports. A city-center plot flag for each binary digit of the distinct count funds district Tourism. The art refresh handles local supply and Governors. The synchronized trade receiver republishes the count after all import writes. Building pillage and repair invalidate the UI observation so the host can send the existing complete route operation.
* **Presentation** uses the same catalogue in City Breakdown and in both route choosers. The chooser checks the actual destination with the shared eligibility test. Better Trade Screen calculates the marginal Tourism outside the nominal route cache. A continuing sole supply retains its exhibit. A second supply adds zero. Hover over the collection for supplier names or the local building needed.

### Verification with the normal 18 mods

Tested DX11 Gathering Storm with the normal Governor establishment delay. Used FireTuner to create the cities and supply chains, grant titles and check yields. Appointments and promotions went through GovernorPanel. The Trader used Better Trade Screen. City Details used Simple UI Adjustments.

* Turn 6, Porto Alegre, 10 Citizens, one Tailor and one Market. With no change of turn or population, Consumer Credit raised Production from 13.015625 to 14.03125 and Culture from 17.015625 to 18.03125. Gold held at 30.015625. The Market's rate changed from 26 to 52, the ordinary seller rate stayed at 26 and the Production-only rate became 26. The difference from a whole point follows the existing 1/256 per-Citizen precision.
* Rio's city-center Tourism rose from 0 to 5 for local Confectionery. Both route previews offered another 5 for Fashion from Porto Alegre. Starting the route brought the total to 10. Previewing that same active source showed a retained exhibit and zero marginal Tourism. Removing the Trader took Tourism back to 5. Pillaging the local Café removed the final 5.
* The first pass caught a stale import when pillaging the destination's Fashion House. Gameplay fired BuildingPillageStateChanged while the UI saw only plot properties. The receiver now requests a deferred rescan through the existing route interface. The first UI frame could still see the previous supply. Waiting for GameCoreEventPublishComplete before rescanning fixed it. With two local goods and imported Fashion, the open panel and the Tourism lens API went from 15 to 10 on pillage and back to 15 on repair.
* Offline tests cover duplicate local and imported sources, a single foreign route supplying two goods, the National Market exception, moving the Governor, optional Gold, unique Markets, cross-city rates and the interval between a pillage and its published state. The live route test used Better Trade Screen and a domestic route.

### Independent review

Gemini 4 Neon recommended a separate Production-only rate, an explicit import refresh and fresh marginal previews. We kept both gameplay refresh points and calculate the preview outside the route yield cache. The existing city-center plot requirements consume the count, avoiding any dependence on a city property test in district scope.

Reported model `gemini-4-neon`. Elapsed 132.46 seconds, 47.83953 AI credits, 756,346 input tokens (670,122 cached, zero cache writes) and 7,947 output tokens (3,764 reasoning).

## Original four-promotion experiment

The remaining measurements describe the earlier build. Use them for Liang and Magnus and as a historical baseline for the two redesigned promotions.

These four replacements supersede the Governor and Great Exhibitions rules from the earlier experiment. The seven other policies retain their effects. Keep the existing Gathering Storm promotion IDs and prerequisites. In particular MERCHANT_CURATOR belongs to Pingala. Only detach the twelve Firaxis effects on the four replaced nodes. Do not delete the underlying modifiers or change a Governor tree.

### Original gameplay checks

FireTuner ran an isolated DX11 Gathering Storm game. The test copy gave 18 titles and set establishment time to zero. Appointments, promotions and assignments went through GovernorPanel. Measurements came from the live GameCore, city and plot properties, and the same GetTourismAt API as the Tourism lens. The loaded gameplay database had seven CSC policies, no Great Exhibitions card, and only the four CSC property modifiers attached to the four replaced nodes. The game resolved all four replacement names and descriptions.

| Replacement | Observed result |
| --- | --- |
| Liang, Putting-Out System | Promoting in place took a Wind Mill from one to three Wheat purchases. Each distant Farm went from 1 Production and 0 Gold to 2 Production and 1 Gold. Both returned to baseline when Magnus took over. |
| Magnus, Division of Labour | A Mill with two buyers plus a Textile Workshop and a Herbalist with one each raised city Production from 25.96 to 33.96. Three intact Quarters recorded 2, 1 and 1 internal sale respectively. |
| Reyna, Conspicuous Consumption | At 15 population one Amphitheater went from 3 to 5 Culture. Its Fashion House went from three sales to five. City Production, Gold and Culture each rose by 2. A second Fashion House across the city boundary took the customer's total from 6 to 10 Culture. The neighboring seller's city went from 14 Production and 13 Gold to 16 Production and 15 Gold. |
| Pingala, Great Exhibitions | A single active Service took city-center Tourism from 0 to 5. Removing Wheat reduced it to 0, rebuilding the Farm restored 5. Adding a Stage Manager made 10. Two Fashion Houses supporting the same Stage Manager still counted once. |

For the two-city check, the first city had an Amphitheater and 15 Citizens. The second had Broadway and 9 Citizens. Both cities had a Fashion House. Allow the Wonder movie to close before reading results. The movie paused event processing while the isolated test was issuing assignments.

* With Reyna in the first city, the Amphitheater received 10 Culture and Broadway received 1. Moving her to the second city changed these to 6 and 3. Population always belongs to the customer, and whole sales are counted separately for each pair.
* Moving Pingala from the first city to the second changed the two city-center Tourism readings from 10 and 0 to 0 and 5. Removing the second city's Silk disabled the Broadway Service and removed its 5 Tourism. Restoring Silk restored both. Ordinary specialty sales continued without the Service.

### Original establishment and build

The second DX11 game used the final package with a separate test ID and 18 titles. Establishment retained its normal five turns. Four different cities each had a Governor assigned and promoted on turn 1. None of the four effects applied during turns 1 through 5. On turn 6 all four were established. Each city had only its own effect.

* Liang’s Mill bought from three Farms instead of one. The live Quarter lens returned five incoming material links instead of two. The two distant Base and one distant Specialty links disappeared on reassignment.
* Magnus's Mill recorded one internal sale. Reyna’s 10-population Amphitheater and its Fashion House both counted three sales instead of two. Pingala's Service gave 5 Tourism. Other cities with Services recorded zero bonus.
* Reassigning the Governors on turn 6 immediately cleared all four old-city effects. The new cities received no benefit while the Governors were traveling.

The standard and Grand Eras contracts, 20 multiplayer fixture tests, 96 transaction tests, lens suite, 392 adjacency gameplay/UI cases, English localization, player-facing building text, supported Quarter validation and Astro site verification passed. The coverage includes the two sides of cross-city purchases, distinct occupations and host districts, Wonder inclusion, district cleanup and distant supply links. Live play covered standard Gathering Storm single-player. Grand Eras and multiplayer were tested offline. No old-save migration or screenshot comparison was performed.

Build from the repository with project/tools/adjacencies/build_test_package.py and the installed cooked art. The final package has 950 files. None of the test SQL or temporary identity ships.

## Implementation and review

The game evaluates local promotion modifiers. Liang and Magnus reuse their existing purchase and internal-sale machinery. Reyna changes the quantity once per actual venue before paying either party, preserving the price per sale. Pingala's host-city property selects the active Service count paid through district Tourism modifiers. This keeps the Mechanics’ Institutes district count independent. The city center carries the Tourism, so it appears in the Tourism lens. Quarter flow arrows include Liang's purchases. Service focus still traces adjacent supply.

The independent Copilot review recommended gating Tourism separately, clearing old city-center facts on district removal, verifying the three unique Wonder activation keys, treating both sides of Reyna's sales consistently, and refreshing the lens on Governor changes. Applied these checks and changes. We retained the adjacent supply requirement for Service focus. We also kept the exact 3-Citizen rule for the current specialty catalogue. All its ordinary steps are 5. Revisit this if another rule introduces a different population step.

Reported model gemini-4-neon. Elapsed 161.20 seconds, 40.818735 AI credits, 266,386 input tokens (204,609 cached, zero cache writes) and 12,811 output tokens (9,648 reasoning).
