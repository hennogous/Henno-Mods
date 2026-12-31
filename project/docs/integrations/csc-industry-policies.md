# Supply chain policy implementation

[Player-facing rules](../../../design/gameplay/policies.md) · [Adjacency policies](csc-adjacencies.md)

The six industry cards register in `CSC_Policies.sql` at 3500. The Grand Eras
action adjusts the civic prerequisites at 16000. The separate
`CSC_IndustryPolicyEffects.sql` action at 9998000 reads the finished unit
list and material rules. PolicyModifiers own every payout, so unslotting a
card removes its effects and leaves the economic facts intact.

| Card | Fact and recipient |
| --- | --- |
| Rural Crafts | Each worked improvement earns an extra Production per adjacent qualifying Stage 2 buyer. The synchronized Quarter refresh counts adjacent producers by building type. The policy tests the ordinary material requirements on the seller, including the optional Kelp alternative. Industry and Corporation increments do not multiply this bonus. |
| Journeymen | Each Quarter plot publishes its actual worker count after assignment changes and during normal reconciliation. The policy pays district yields at that location. The lens attributes those yields to the specialists once. |
| Great Exhibitions | The Stage 4 Service source property supplies one flag per Quarter, even when several venues are active. Tourism goes to that Quarter. |
| Market Rights | The Stage 3 scanner counts distinct selling district types in the Market city after resolving unique buildings and ownership. Ordinary Market transactions require no Service. |
| Army Commissariat | The route scan takes the union of locally supplied consumer goods and domestic Stage 3 imports. Three thresholds apply to trainable land combat units. Civilian, support, sea and air units are excluded. |
| Export Bounties | The synchronized route snapshot includes international sales and their attribution by Quarter. Count each ordinary consumer and specialty sale once. Genroku's separate bonus is excluded. The city center receives the Gold. Better Trade Screen uses the exporting player's card. |

## DX11 checks, 30 December 2026

A disposable official-content game on the standard trees gave Journeymen at
Guilds while Cloth Halls was still locked. Medieval Faires then unlocked
Cloth Halls and Market Rights. A preliminary build also proved the engine
accepts a technology prerequisite, but both final trees use civics.

* One Wheat Farm earned 2 Production without Rural Crafts and 3 with it.
  Mill pillage reduced this to 1, repair restored 3 and removal restored 2.
  Gold remained 1 while the Mill functioned. Use a normally acquired tile.
  The original `ipairs` check could miss outer plots in the sparse
  `GetOwnedPlots()` table. Even a listed plot can lack a payout target
  after a WorldBuilder grant. See [material plot QA](../workflows/gameplay-qa.md#material-plot-returns).
* Three Quarter workers added 6 Production and 3 Gold. Three types of
  Market purchases raised Amenities from 7 to 10.
* With three types of local goods and no staffed Quarters, Infantry fell
  from 22 to 17 turns. Builder and Galley remained at 3 and 4 turns.
* Great Exhibitions raised the Fashion House Quarter from 0 to 6 Tourism
  and back to 0. Its adjacent Theater Square retained 2 throughout.
* A controlled two-sale property added 6 Gold, reversed on removal and
  reapplied on reslotting. A live incoming AI trade route was not established.
  The international-route tests exercise the production sender, receiver,
  per-Quarter counts, eligibility changes and Better Trade Screen preview.
* Grand Eras uses the offline database replay. No two-client test was run.

The regression suites live under `project/tools/gameplay_contracts`,
`quarter_contracts/tests`, `transactions`, `adjacencies` and `lenses`.
Keep the pre-policy population hashes unchanged. The test checks the extra
Market count separately before comparing the original transaction outputs.
