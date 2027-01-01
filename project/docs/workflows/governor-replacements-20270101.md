# Governor replacements, 1 January 2027

[Player rules](../../../design/gameplay/policies.md) · [Earlier additive experiment](economic-policies-20270101.md)

These four replacements supersede the Governor and Great Exhibitions rules from the earlier experiment. The seven other policies retain their effects. Keep the existing Gathering Storm promotion IDs and prerequisites. In particular MERCHANT_CURATOR belongs to Pingala. Only detach the twelve Firaxis effects on the four replaced nodes. Do not delete the underlying modifiers or change a Governor tree.

## Gameplay checks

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

## Establishment and final build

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
