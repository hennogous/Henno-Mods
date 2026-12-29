# Producer and customer follow-through

The corresponding engine model is [prerequisite value and production](https://github.com/hennogous/civ6-ai/blob/main/references/engine/production-and-prerequisites.md)
and [prospective modifier evaluation](https://github.com/hennogous/civ6-ai/blob/main/references/engine/modifier-forecasts.md). These
separate missing-prerequisite foresight from an actual customer-building gate.

The AI can value a missing building and complete useful work in individual cases. The question is how that work passes caches, contracts and competing production, then keeps functioning supply.

```mermaid
flowchart LR
 D[Definition] --> V[Fresh value] --> R[Accepted request] --> Q[Queue selected] --> B[Completed building] --> W[Working retained path] --> E[Benefit]
```

## Lugdunum's Wind Mill path starts before construction

In both ordinary November 20 Continents games, Lugdunum held a completed
inland Bakers Quarter by turn 75. Cattle and Rice were adjacent and neither
had a working improvement at that census. The city was still missing a
producer. Machinery was first logged as researching on 95 and owned on 98.

On turn 94, Lugdunum's native Build City Building tree decoded a Wind
Mill at value 86 and submitted Machinery through Add Goal Tech.
Research contract 1546 appears in the tree and technology logs through 97.
The city submitted construction contract 1645 on 98, then started it on
104 and completed it on 107. Six turns elapsed between the request and
the production start. These were separate native requests.

The original turn-95 publication logged the previous native comparison
for player 4, city 262147, building 206. The locked-producer checkpoint
confirmed that 206 is the Wind Mill in this loadout. The integrated CSC
preference changed the comparison from 22,248 to 136,936 Q8. The native
preparation tree still carried its own value of 86 into the technology
contract. This establishes that an ordinary building nomination can
reach the native preparation path while its technology is missing.
The matched Problem 4 tests measure timeline changes against the
existing guidance.

The turn-50 saves are retained for preparing a locked-producer fixture.
In the turn-100 saves, Machinery is owned, the Wind Mill is still
missing and Rice is working. These provide an unlocked production
fixture close to the original selection. See the
[ordinary Continents run identities](../../../research/mods/csc-ai-axum-builder-availability-20261120.md#same-seed-control-through-turn-250).

### Producer investment in the shared economy

The candidate evaluates one Stage 2 producer against leaving the
Quarter without one. It uses the loaded alternative buildings,
material income, stock unlock and production timing, operating customer
exchanges, and investment costs. The two Mills compete for the same
investment. Unimproved suppliers enter at their forecast work date.
Later stages, Services and future customer construction use separate
decisions.

The publisher can offer a still-locked producer to the native building
selector with two viable adjacent Base suppliers. An unlocked producer
needs the actual city queue eligibility check and either a working
supplier or two viable suppliers. The new preference is capped at 64
native score points for qualification. A previously calibrated
working-chain offer can still supply the stronger preference. Each
Quarter offers one producer at a time. The native preparation tree
retains the prerequisite request, and native production still handles
the queue decision. The guidance follows a supplier's ordinary
development path once the producer enters production.

The turn-75 matched starting point came from repeating the turn-50
checkpoint with integrated 3.2 guidance. The replay differs from the
original continuous run in some cities. Lugdunum has the completed
Quarter, a working Rice Farm, a viable Cattle site and a locked Wind
Mill. Both comparison arms load this same new checkpoint, SHA-256
`51907dae006feb6eb5743bac8607b4174669ac1103ac62e9442fc08d8a35dd19`.
The UI readback at the checkpoint returns false for
`CanProduce(millHash, true)` and true for `CanProduce(millHash, false, true)`
while Machinery is unowned. The policy therefore checks prerequisite
timing from the live player and loaded building definition as well as
the UI queue query.

### Lugdunum matched producer replay

Both arms reloaded the same turn-75 save, matched all 55 opening
structural records and ran through turn 112. The control kept the prior
integrated CSC guidance. The investment arm changed the three Lua files
that price and publish producer nominations, with the same CE and game
build in both arms.

| Lugdunum Wind Mill | Prior guidance | Producer investment |
| --- | ---: | ---: |
| First staged nomination | 78 | 75 |
| First native comparison and Machinery request | 80 | 80 |
| Machinery selected for research | 91 | 91 |
| Machinery owned and first Mill contract submitted | 95 | 95 |
| Replacement Mill contract submitted | 102 | 102 |
| Mill selected | 108 | 105 |
| Supplier planner detected the Mill under construction | 109 | 106 |
| Working Mill observed | 110 | 106 |

The early preference was 10,745 Q8 on turn 75, about 42 score points.
No comparison of this candidate occurred in either arm on turns 75–79.
By turn 80 both arms offered the established working-chain preference.
The recorded candidate rose from 10,061 to 124,749 Q8 in both arms,
and the native tree asked for Machinery. The two turn-102 replacements
also had the same recorded candidate change, 58,398 to 173,086 Q8.
Both contracts entered the queue at the tree's value of 228. The
control then selected a Courser before the Mill. The investment run
selected the Mill while the Courser request was still active. Several
cities received new bids in the investment arm, and the two city
production paths had already diverged. The four-turn gain is a
whole-policy result. The early Lugdunum offer had no native comparison
during the three extra turns.

The supplier planner requested the Cattle Pasture while the Mill was
being built in both arms. Cattle was still unimproved at turn 112.
Both arms retained the Rice Farm and the adjacent Stage 2 customer.
The investment arm also had a working Barley improvement at the
endpoint. The checkpoint census verifies the buildings and plots.
Transaction payouts were not sampled in this replay.

The publisher's mean and maximum wall time over the 38 measured
turns were 0.929 s and 1.083 s with the previous guidance and 0.939 s
and 1.388 s with investment. These samples include the whole publisher,
with different game states after the arms diverged. They give the run
cost, rather than the isolated cost of the added producer quote.

### Axum's producer and supplier share a technology

Axum's turn-50 Tailors had a working Flax Farm and unimproved Bamboo.
Construction unlocks both the Textile Workshop and the Bamboo
Sawmill. The prior policy counted only sources with currently
executable improvement prerequisites when qualifying producer
preparation. This left the Bamboo out of the two-deposit test.

The new check runs for locked producer candidates in completed
Quarters. The loaded transaction must accept the exact improvement
as a producer input, the plot must pass native improvement placement,
and the producer must cover every outstanding tech and civic for that
improvement. This lets Bamboo contribute to preparation eligibility.
Material work remains on its ordinary unlock and assignment path.
The preparation quote still uses the existing supplier ledger, so
co-unlocked Bamboo contributes no speculative income.

The matched opening readback confirmed that
`IMPROVEMENT_RES2_SAWMILL` passed
`ImprovementBuilder.CanHaveImprovement` on Bamboo plot 1977 while
Construction was missing. The live publisher's supplier reader
marked it viable and unready. The new producer-only predicate marked
it eligible to count with the working Flax on 1828.

The turn-50 control matched all 41 opening structural records. The
Games and Recreation civic-boost tree already requested Construction
on turn 50. Axum's district tree also requested it on turn 78.
Research started on 85 and finished on 87. Default Specialization
started the Workshop on 90, and the end-of-player-turn read showed it
working on 92. At turn 132, the UI showed native Workshop Culture
inputs and improvement Production returns on both Flax and Bamboo.

The investment arm before the shared-unlock change reproduced that
timeline. It staged a 64-point Workshop preference on turns 88–90.
The ordinary nomination hook recorded zero comparisons for the three
offers. Default Specialization queued the Workshop on turn 90 in both
arms. The supplier adapter detected Bamboo on 91 and 92 while the
Workshop was in production in both. The turn-132 readback showed both
material exchanges operating in the two replays. This separates the
stock path that built the Workshop from the preparation path under
test in the dedicated shared-unlock arm.

Ghidra's XP2 reference (SHA `324c51e9`) shows that
`QueueNextBuild` itself calls `GetBestBuilding` and can log a
choice under Default Specialization. The tested Steam XP2 DLL
(SHA `4de40abf`) has the corresponding queue calls at RVAs
`3e7d57` and `3e7e59`. Both target the same selector at
`3e3fd0` as the ordinary nomination call at `3e0ec5`.
CE's nomination comparison is restricted to the latter call's
return address `3e0eca`. A building can therefore reach the queue
through Default Specialization with a zero nomination receipt.

The shared-unlock arm staged the Workshop from turn 50, starting at
1,918 Q8 (about 7.5 points). CE applied the preference at native
comparisons on turns 55, 65, 72 and 84, all before Construction.
The building tree picked Walls, a City Lights rural infrastructure
building twice, and Castle at those openings. At turn 55 the Workshop
rose from 623 to 3,990 Q8. Walls led at about 47 whole points.
The city's choice held through the wider replay. Construction still
started on 85, the stock queue selected the Workshop on 90, and the
Workshop worked on 92. The native effect readback confirmed both
material exchanges again at 132.

| Axum replay | Locked Workshop comparisons | Working Workshop | Publisher mean / max |
| --- | ---: | ---: | ---: |
| Prior guidance | 0 | 92 | 1.852 s / 3.890 s |
| Producer investment | 0 | 92 | 1.727 s / 3.085 s |
| Shared unlock | 4 | 92 | 1.780 s / 3.339 s |

The positive price came from sources already represented in the
ordinary ledger. Bamboo's co-unlock made the offer eligible.

## The integrated producer policy in a fresh Continents game

The Small Online game used map seed 1420359491, game seed 299464842,
Steam XP2 build 26595377 and the integrated shared-unlock package.
The shared controller verified the turn-200 save and a clean native
exit. The save SHA-256 is
`90e62b4d81b6da25265f0634ca59a581e0f16eb0c9b59db56280385cf01b6498`.

| Turn 200 | Bakers | Tailors |
| --- | ---: | ---: |
| Completed, functioning Quarters | 17 | 4 |
| Working Stage 2 producers | 16 | 4 |
| Working Stage 2 producers with at least one working Base improvement | 15 | 3 |
| Working Stage 2 producer with a functioning adjacent customer building | 10 | 0 |
| Positive Stage 2 Service property | 9 | 0 |

The Wind Mill tree in Montreal requested Machinery on turn 91, with
research starting on 93 and ownership on 95. Linköping's Wind Mill
tree also requested Machinery on 96 for a different player. That
player started it on 102, owned it on 105, and Linköping selected
the Mill through Default Specialization on 124.

Stockholm's Textile Workshop bid wrote at the native comparison on
turn 159. The candidate moved from 164,259 to 173,322 Q8, a 35.4-point
preference. The tree picked the Workshop and submitted contract 3264
at its native value of 641. The build began on 161 and completed on
163. The turn-175 census confirmed the Workshop and working Sheep
Pasture at the same Quarter. Axum supplies the separate matched test
of the Workshop's before-unlock comparison and paid supplier effects.

Opango's Water Mill was selected on 138 and completed on 141. The
publisher recognized the producer under construction and offered a
Base Flax Farm job on turns 139–141. The Flax was working by 175.
Lugdunum supplies the matched Wind Mill queue comparison. These cases
cover both Mills, the Workshop and the handoff to supplier planning.

The Lua publisher averaged 1.471 s per turn and peaked at 3.384 s,
with 200 complete packets and zero failed publication attempts.
The separate native managed-cell measurement averaged 11.2 ms and
peaked at 28.0 ms per turn. These times cover all integrated
guidance in this game.

## A retained Bakers Stage 2 chain in Boston

The matched tests kept Boston's exact Cattle Pasture next to a working Water
Mill and Granary. Engineering and Feudalism advanced through normal research.
At turns 63 and 66, the Granary produced 2 Food against a base of 1, the Water
Mill produced 1 Production and 1 Gold, and the Storekeeper marker and Growth
property were active. The earlier replay also showed the ordinary exchange
still producing after the supplier was lost, while Storekeeper stayed absent.
[AI-C061](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c061) [AI-C062](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c062)
[Boston evidence and turn-66 checkpoint](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#retained-stage-2-chain-verified-at-turns-63-and-66).

The first long continuation kept the same chain working for 141 full turns.
The Pasture first failed on turn 207, when a blizzard was logged nearby. The
turn-210 save showed Cattle without a Pasture, a pillaged Water Mill, an intact
Granary and zero Storekeeper Growth even though its marker still existed.
[AI-C063](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c063) [Retention and damage evidence](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#the-chain-stayed-active-for-141-turns-before-damage).

In a separate continuation from turn 90, the same chain worked through the
turn-242 save. The original supplier, Mill, Granary and Storekeeper held
through 152 completed turns, with Granary and Mill Food verified separately.
The earlier Boston blizzard did not recur in this playthrough.
[AI-C064](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c064) [152-turn audit](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#the-same-chain-passed-152-turns-in-a-separate-continuation).

The late Boston chain's stock Mill repair waited behind Encampment and
restored its building yields. The Pasture remained missing. In a separate
early test with only the Mill pillaged, the city repaired it after finishing
University. The existing Pasture and Granary then supported the restored
exchange and Storekeeper. [AI-C069](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c069)
[Mill-only recovery evidence](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#mill-only-damage-restored-the-full-service).

### Stage 2 building repair coverage

Stock AI can repair a pillaged Mill through city production. In the isolated
Boston replay the Water Mill was pillaged on turn 66, repaired on turn 70
after a University, and verified working with Storekeeper on turn 72.
Alexandria also recovered after CSC helped repair the Quarter that gated
the Mill. [Alexandria recovery](../../findings.md#ai-c122).

The Stage 2 construction adapter checks for an existing producer or customer
before offering a bid. An existing pillaged building skips that bid. Follow
the Textile Workshop, Granary and Lighthouse through ordinary production
when each is the missing building in a previously working Service. The same
readback should distinguish native repair eligibility, a queue decision and
restored Service effects. Compare timing with ordinary competition before
adding a repair preference.

The prepared Bakers check uses two different empires from the first
ordinary Fractal turn-100 save. One starts with an active Wind Mill
chain at plot 772 and loses the Mill. The other starts with an active
Water Mill chain at plot 2114 and loses its Granary at plot 2187. The
fixture checks the exact producer, recipient and working Base before
damaging either building. It records the affected city's queue and the
Service source property. The replay also reads the native Storekeeper
growth recipients before and after. The same fixture can isolate either
the Workshop or the Lighthouse at Québec's turn-250 checkpoint. That
later checkpoint tests the repair path and records the era for judging
whether the recovered Dockmaster benefit can still be used.

## The Wind Mill needed an ordinary nomination in Melbourne

Melbourne already had a working Rice supplier, an adjacent
Granary and Feudalism. An ordinary nomination preference changed
the offer from Amphitheater to Wind Mill. The offer kept the
native building cache value, and the queue refreshed and accepted
it at the next opening. Melbourne completed the Mill and operated
Storekeeper on turns 138–143. The matched control completed the
Amphitheater and had no working Storekeeper in Melbourne.
[AI-C090](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c090) [AI-C091](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c091) [AI-C092](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c092)
[Matched production and payout](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#melbourne-executed-the-wind-mill-offer-at-its-native-refreshed-value).

The main CSC publisher now bids for an unlocked, missing Mill when
the working Base, customer and Feudalism are in place. The CE review
build changed the ordinary nomination once and reproduced the offer,
completion and Storekeeper at the same checkpoint without an external
writer. The amount is an initial calibration. [AI-C093](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c093)
[Integrated replay](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#integrated-ce-nomination-reproduced-melbournes-wind-mill-and-service).

A City Center building that replaces Granary can serve as a
Bakers customer. CSC copies the
Granary's outgoing exchange attachments to those building definitions.
The native functioning-building requirement and receiving Food modifier
both resolve the target through the owning player's replacement table.
This has been checked in the executable. The matched payout tests used
the ordinary Granary. [AI-N102](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n102)
[Replacement trace](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#granary-exchange-resolves-the-receiving-players-building-replacement).

## Ancyra still needed both buildings

From an earlier turn-120 checkpoint, both legal Bakers buildings lost
their ordinary comparisons to Walls. The Wind Mill had the closer
scores. In both read-only replays the AI finished Art Museum, then
used production for Walls and Line Infantry. Ancyra still needed
both buildings at 135, with the Rice Farm working. Pricing the first
investment requires its immediate benefits and an estimate of when
the second building could arrive. [AI-C125](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c125)

Ancyra's Granary was legal but lost twice to Castle in ordinary
nomination. Its available production slot went to a Cuirassier
contract. The missing Mill meant the Granary would still be one
step short of completing the exchange. The comparison margins
measure the competition in this city. [AI-C094](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c094)
[Granary decision trace](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#ancyras-legal-granary-lost-nomination-and-a-military-contract-took-production).

In Trebizond a working Water Mill could supply the Granary as
soon as it existed. The legal Granary lost its ordinary
nomination to Library, and neither earlier queue opening
included a Granary offer. The Wheat Farm remained a separate
Storekeeper requirement. [AI-C095](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c095)
[Trebizond control trace](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#trebizonds-working-mill-gave-a-closer-granary-comparison).

A matched test changed the nomination to Granary, and the game
validated that offer at its own cache value. Theater Square still
occupied production at the endpoint. [AI-C096](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c096)
[Trebizond nomination replay](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#a-matched-trebizond-nomination-produced-a-valid-granary-offer).

Trebizond bought that exact Granary offer through its ordinary
Gold budget. It used its open production slots for Library and
Encampment. The Water Mill was pillaged by the late endpoint.
A shorter replay captured the exchange before the damage.
The Granary gained one Food, and the Mill gained one Production
and one Gold. [AI-C097](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c097) [AI-C099](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c099)
[Purchase trace](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#trebizond-bought-the-granary-through-the-admitted-contract).

The native Granary forecast returned zero for its four CSC
exchange roots. Civ's Food weighting and income timing put the
incoming Food at about 18–19 score points in this city. The
initial reusable preference credits 18 points for that Food
when an adjacent working Mill can already supply it. Production,
Gold and future Service are separate terms. [AI-C100](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c100)
[Forecast calibration](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#native-granary-valuation-priced-food-and-returned-zero-for-the-exchange-roots).

The clean CE replay applied the 18-point preference to the
correct Granary. Library kept the nomination at this opening.
The qualification uses CE telemetry because an exit hook on
the selector changes the return address used by CE's caller
guard. [AI-C101](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c101)
[Clean integration replay](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#the-clean-replay-applied-the-calibrated-granary-food-bid).

Same-player native Production and Gold samples added about
17.5 points each in the observed income window. CSC now rounds
all three terms down to a 52-point preference for the immediate
exchange. The integrated replay delivered the full bid and
Library still won this opening. [AI-C102](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c102) [AI-C103](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c103)

In the ordinary Small Continents development game, Melbourne's
Wind Mill bid reached native nomination. The city queued a Knight
and later an Industrial Zone, then spent Gold on a later Mill offer
on turn 113. The native Storekeeper effect operated from turn 114.
Nomination, production choice and economic purchase are separate
observations. The run lacks a matched no-bid arm. [AI-C104](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c104)

In the same game, Launceston bought its Water Mill first. The
52-point bid then reached its Granary nomination. The city bought
the resulting offer and Storekeeper operated from turn 189.
This closes live follow-through for one customer. A matched
comparison would be needed to attribute the nomination to the bid.
[AI-C105](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c105)

A customer city can sit beside more than one working Mill. The
publisher now emits a single calibrated preference for each
legal Granary variant in that city. An offline two-Mill fixture
reproduced the duplicate and verifies the corrected packet.
The reviewed CE already kept the largest bid per native key.
CSC's change saves duplicate work and packet space. The
incremental benefits from a second Mill remain unpriced.
[AI-C109](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c109)

[Full exchange calibration](../../../research/mods/csc-ai-bakers-natural-research-20261106.md#native-player-weights-calibrate-the-full-ordinary-granary-exchange).

## A completed Harbor was waiting for its Lighthouse

The November 18 control game records a naturally occurring Stage 2
customer opening for Problem 5. At turn 150, player 3's Tailors at plot
545 had a working Textile Workshop, Flax Farm and Silver improvement.
The Harbor on plot 546 was complete and unpillaged, with the Lighthouse
absent. By turn 175 the Lighthouse and positive Dockmaster property were
present. The two censuses bound the observed change to turns 151–175.

The turn-150 game file is
`CSC_AI_HARMONISED_150_0d2b7e2ea4b6.Civ6Save`, SHA-256
`15e9be36612e60407b88a3b5eacb747fb9d1357ba2e5791389e186c467626ae2`.
The archived opening census is `control250/full-census-150.json`.
Match the live district and building facts when loading the checkpoint
for a comparison.

The current CE and CSC packages reproduced all opening structural
records. The Harbor belongs to Québec, city 131073, and the Workshop
belongs to the neighboring city 65536. Both native queue queries
allowed the Lighthouse. The prior 52-point preference was published
on turns 150–154. The native production fallback took the building
through to a working Lighthouse on 154 without an ordinary nomination
comparison. The control reached and verified turn 176. Its optional
UI read of the exact building locations did not complete. The
gameplay census and transaction modifier readbacks cover these
separate observations in the next replay.

The candidate customer bid now uses the loaded Stage 2 fixed exchange.
It values each leg in its actual receiving city from the estimated
completion of the missing customer. The publisher uses the resolved
building variant in a completed district and checks native queue
eligibility. It sums exchanges with distinct working producers into
one preference per city/building and caps that preference at 64 native
points. The normal building valuation retains its intrinsic yields,
upkeep and production or purchase cost. Future producers, materials
and Service effects make no contribution to this quote.

The queue fallback uses its own native comparison. The CSC customer
publisher opts into it when CE reports the qualified capability.
Both queue callsites use the existing selector hook. CE keeps the
queue and ordinary preferences and receipts independent. Older CE
builds still receive the ordinary customer preference. Only a
completed-district, currently legal customer offer uses the queue
channel. Producer and research preparation continue to use ordinary
nomination. The native queue retains its admitted contracts and
competing unit and project values.

The first live queue package reported the callsites ready and Québec
still queued the Lighthouse through Default Specialization on 152.
The exact receipt recorded zero queue comparisons. Its assembly entry
still bypassed modes 1/0 and 1/1 before the new C++ caller check. The
matching fix makes those modes reach the independently scoped consumer.
The Lighthouse was working on 154. At turn 176 the native effects
identified the Lighthouse's extra Production, the Workshop's Production
return and its optional Gold return. Both buildings were unpillaged in
the structural census.

The corrected package loaded with all 189 opening records matching.
The Lighthouse was first offered on 150. On 152 CE applied its 64-point
preference to the actual queue comparison, raising the exact candidate
from 529,634 to 546,018 Q8. Default Specialization selected it at
2,132.9 points, compared with 2,068.9 in the prior guidance. It worked
on 154 across both arms. The city finished rural infrastructure before
the Lighthouse and started Send Aid afterward in both replays.

The fixed package again confirmed the active two-city exchange on 176.
The Lighthouse in Québec received +1 Production, and the Workshop in
city 65536 received +1 Production and +1 Gold with the Gold option on.
The recipe readback uses the native modifiers for those exact cities.
The matched result establishes delivery to the queue and ordinary
follow-through at this opening.

Offline tests also exercise the actual fixed-buildings definition path.
A synthetic unique Granary inherits the ordinary transaction and receives
Food, while the producing Mill receives Production and optional Gold.
The adapter quotes the unique receiver and skips a still-incomplete
customer district.

## A Granary purchase kept Saint John's Wonder in production

The turn-150 save from the fresh Continents game had a working Water
Mill on plot 871 and no Granary in Saint John's existing City Center
on plot 797. The control matched all 169 opening structural records
and confirmed native queue eligibility. At turn 154 the prior preference
raised the candidate from 57,211 to 70,523 Q8. The native tree
submitted Granary contract 3114 at its stock value of 223. The AI
bought the building on 155 while Mont St. Michel continued to receive
production. The turn-176 UI read 2 Food on the Granary and confirmed
its mill-supplied Food, reverse Production and optional Gold modifiers
in the same city.

The transaction-priced arm offered 64 points from turn 150. The
Granary reached the production comparison on 153, when the city began
Mont St. Michel. The ordinary comparison on 154 raised the Granary
from 57,211 to 73,595 Q8. The native tree submitted the same contract
3114 at 223, and the AI bought it on 155. Both arms kept the same
Wonder production schedule and paid the same exchange at 176. The
native current-scope record thus covers both the queue comparison and
purchase in one existing customer district.

Both customer replays used the corrected CE package from `csc-dev`
`f6f0dd8` (DLL SHA-256
`d6d5940a166e22a2c5bf34495e5f608c9c77c0a9953e0e54223ae425db2dcee2`).
Mean and maximum publisher times over the 27-turn Québec replay were
1.685 and 2.104 seconds with the prior preference, and 1.617 and
1.982 seconds with transaction pricing. In Saint John those times
were 2.489 and 3.286 seconds, and 2.557 and 3.417 seconds,
respectively. These are times for the whole CSC publisher in each replay.

## Customer decisions in a fresh Fractal game

The same integrated CSC and CE packages ran an ordinary Small Online
Fractal game through turn 200 with map seed 864230117 and game seed
427190583. The endpoint save SHA-256 was
`bc18e1605a98e049f4fbd95464daaa444315e6da100af7d0dee02a241189d821`.
The policy staged 441 recorded Granary windows in eight cities. It
recorded 69 ordinary writes across eight cities and 105 queue writes
across seven. These count score writes, and a city can receive them
on multiple turns before its building is chosen.

| Turn 200 | Bakers | Tailors |
| --- | ---: | ---: |
| Operating Quarters | 18 | 3 |
| Working Stage 2 producers | 17 | 1 |
| Working Stage 2 producers with working Base supply | 16 | 1 |
| Working Stage 2 producer–customer pairs | 7 | 0 |
| Positive Stage 2 Service properties | 7 | 0 |

A read-only endpoint reload matched 234 structural records. In one
Bakers chain (player 2, city 393221), it confirmed the working Wind
Mill at plot 1065 and Granary at 1064. The native effects were active
for Granary Food and for the Wind Mill's Production and optional Gold.

The publisher recorded 200 packets with no failures. Its mean and
maximum wall times were 1.111 and 2.575 seconds per turn. Native managed
district-cell work averaged 13.366 ms and peaked at 34.910 ms.

At every census, all Tailors lacked an adjacent Harbor that could host
their Stage 2 customer. There were no Lighthouse bids for those
Quarters.

## Island Plates exercised Bakers and stalled before Tailors investment

Small Online Island Plates (map seed 897607809, game seed 495773652)
reached turn 200 with three operating Bakers Quarters, three Mills
with working Base supply, and three working Mill–Granary pairs.
The turn-200 save SHA-256 was
`9fae9410031c1fb8bfbc8d9f204110d686900c2c06981ec2e030276e552c443e`.
A read-only reload confirmed active Granary Food, Mill Production
and Mill Gold in Antioch, Dundee and Pella.

Ancyra's missing Granary received seven ordinary and 15 queue writes
across 40 staged windows. Its native tree submitted contract 3805
on turn 176, and the turn-177 city log recorded a matching `PURCHASE`
row. The turn-200 census found the Quarter and the Mill pillaged
and the Granary absent. Count Ancyra as a delivered preference with
a recorded purchase action and unverified exchange.

The original AI seats completed zero Tailors. The planner found
qualified geometry in 32 cities and offered a site in 11.
In Swenett, ten native district selections between turns 65 and 91
returned the same owned +3 Tailors footprint, plot 1871 at (21, 25).
All ten attempts failed the early plot check and reached Builder
clearance. Seven recruited a Builder. The construction node then
reported `Not Building` and no Tailors contract was submitted.
Swenett's Rural Community also failed the early plot check and
recruitment on 67, then submitted contract 949 in the same update.
The relevant open question is the Tailors construction request's
admission in Problem 1.6. The turn-50 save precedes the first
observed decision, so an exact-site replay can trace that predicate.
The only finished Tailors on the map belonged to the observer seat
outside CSC tuning.

The publisher recorded 200 packets with no failures. Mean and maximum
wall times were 0.510 and 1.542 seconds per turn. Native managed cells
averaged 9.215 ms and peaked at 20.817 ms.

## Québec bought its Lighthouse while building a Commercial Hub

The targeted follow-up started normally in the Ancient era on Small
Online Fractal seed 28061117, game seed 38061117. The archived seed had
previously formed the opportunity used in the matched Québec replay.
The game used the same integrated CSC and CE packages and resumed from
its own turn-125 autosave after an interruption. The shared controller
matched all 150 structural records before resuming stock AI play. See the
[original full-game protocol](../../../research/mods/csc-ai-material-development-matched-20261118.md).

Ottawa queued its Textile Workshop on turn 130. It was operating at
Tailors plot 545 by turn 150 with working Base supply. Neighboring
Québec finished its Harbor at plot 546 on 153. CSC first published
the Lighthouse preference on 154. Seven packets offered the 64-point
preference (16,384 Q8). It reached the fallback building comparison
in two packets and the ordinary nomination in one. Québec submitted
Lighthouse contract 3202 on 158 and the purchase log carried the
same contract on 160. Québec invested production in a Commercial Hub
on turns 159–162, including the purchase turn. The Lighthouse and
Workshop were operating at the turn-175 and turn-200 censuses, with
a positive Dockmaster property on both turns.

The turn-200 save SHA-256 was
`4fd0a371bf0c05581214079976e5e0c91a024f005484eac2019d3017b76dfb48`.
A read-only reload matched 240 structural records. The actual native
modifier owners and subjects confirmed +1 Production at the
Lighthouse in Québec (city 131073), and +1 Production and +1 Gold
at the Workshop in Ottawa (city 65536, Gold option on). The same
readback confirmed the active exchanges for the eight Bakers pairs.

At turn 200 the original AI seats had eight operating Mill–Granary
pairs and one Workshop–Lighthouse pair. The corresponding counts of
operating Stage 2 producers were twelve and five. Across the original
and resumed segments there were 255 published Granary windows, with
34 ordinary writes and 67 fallback writes. The joint publisher timing
averaged 1.226 seconds and peaked at 8.063 seconds per turn, including
the original turns 1–125 and the resumed turns 126–200. The latter
segment averaged 2.234 seconds per turn. Native managed-cell work across
both segments averaged 9.910 ms and peaked at 35.368 ms.
This run measures the integrated policy in ordinary play with a reload.
The matched tests above establish what happened against the prior policy.

Problem 5.1 is verified for Bakers and Tailors. The matched replays
follow both native selection paths through a physical exchange, including
an already completed Harbor. The ordinary runs repeat the behavior with
the integrated policy, including Québec's purchase while another
investment used production. The unique Granary fixture verifies variant
resolution and pricing using the loaded gameplay definitions.

## AI-C024 — Private producer value reached an unbuilt Workshop decision

A bounded trace captured a legal unbuilt Textile Workshop’s fresh NetValue and nested private getter 80, later best-building selection and queue entry. This is stronger than a UI preview or loaded row.

Scope: Historical Kobdo 110/111 RH package and current-build native consumer investigation.

Limits: The OFF arm never ran. Delivery, consumption and one choice do not prove 80 caused that choice, completion or economic benefit. Today’s population/property-consumer source is not the historical package.

Sources: [Producer decision](../../../research/mods/csc-ai-producer-decision-20261030.md), [live effect](../../../research/mods/csc-ai-producer-live-effect-20261029.md), [current source distinction](../../../research/mods/csc-future-economy-forecast-20261103.md).

## AI-C025 — Accepted work can wait behind another queue

The exact target district request was accepted 103/105 while Builder production continued, selected/Execute at 109 when the queue emptied, and completion-censored at 110. Native construction can use a prepared foundation without an immediate queue replacement.

Scope: Single-target existing-city observation and static contract trace.

Limits: Priority, PresentValue, retained contract value, best-building fallback and final queue arbitration differ. No general finish-first override was proved.

Sources: [Foundation observation](../../../research/mods/csc-ai-foundation-observation-20261029.md), [decision path](../../../research/mods/csc-ai-foundation-decision-path-20261029.md).

## AI-C026 — Strategy building inputs loaded without the hoped response

Twenty-seven CSC counterparts added to RH strategy Buildings lists had verified definitions/adoption but V 7’s physical state, finance and scoped construction/strategy/tree logs matched V 6 through 150. A conditional Granary strategy later reported true/Following while the observed ordinary building path still received preference 0.

Scope: Fixed-A RH package comparison and separate bounded Granary delivery probe.

Limits: These are route/context non-responses, not unsupported Buildings everywhere or proof that another Value increase would help. Specialization probes also lacked a responsive positive control.

Sources: [RH campaign](../../../research/mods/csc-ai-rh5-parity-campaign-20261024.md), [conditional Granary](../../../research/mods/csc-ai-granary-priority-20261031.md), [mechanism controls](../../../research/mods/csc-ai-mechanism-tests-20261025-results.md).

## AI-C027 — Direct Granary preference worked without controlling the target

Direct trait binding delivered preference 1 in 20/20 captured evaluations and two exact 2× Granary winners. The prescribed city still lacked Granary/Bakery after 21 intervals; Choir elsewhere completed Granary and began Bakery. Its Food 2 versus database base 1 is compatible with an additional CSC effect.

Scope: Genghis trait-wide experimental 110→131 control.

Limits: Instrumentation/recovery differences prevent isolated causality; Walls and military allocation changed. The wider gain was not free, and Choir lacked a full retained-chain material/effect census.

Sources: [Direct preference](../../../research/mods/csc-ai-granary-direct-priority-20261101.md), [earlier measured decision](../../../research/mods/csc-ai-granary-decision-20261031.md).

## AI-C028 — Customer geometry was a concrete repeated failure

All four selective-assisted sites had working Both and upstream producers at 150 but no operating customer path. Three lacked Stage 2 geography; Choir had an adjacent City Center without Granary. All four also lacked registered Stage 3 customer geometry.

Scope: Four precisely identified assisted investments in the selective RH screen.

Limits: More Both starts alone would not address the diagnosed customer-path gap. Partial extraction/producer benefits do not require the full operating milestone, so these cases are not automatically zero-income.

Sources: [Selective result](../../../research/mods/csc-ai-paired-selective-chain-screen-results-20261101.md), [customer reconstruction](../../../research/mods/csc-ai-customer-comparison-20261023.md).

## AI-C029 — Current future inputs are explicitly authored

An existing Tailors Quarter supplies Workshop private 80 for BASE plus 40 with SPEC. The RH role bridge does not itself check Quarter completion/pillage. An existing functioning Bakers Mill can target Granary private 40 before Granary exists; the real Mill→Granary exchange instead requires actual recipient Granary.

Scope: Pinned November 3 source and native analysis.

Limits: Fact flags use mapped-resource presence, ownership, reveal and district-free checks, not full improvement buildability or Builder availability. Do not describe historical getter 80 as a run of the whole current source tree or evidence of complete native network simulation.

Sources: [Current forecast investigation](../../../research/mods/csc-future-economy-forecast-20261103.md).

## AI-C030 — Current population returns are realized-state calculations

Stage 3 per-population seller/customer consumers attach to City Centers; Lua computes actual functioning same-owner adjacent relationships and writes bits. Stage 4/export consumers can instead adjust named building yields. Legacy producer-owned definitions can remain present but unattached.

Scope: November 3 source, after consumer changes.

Limits: Native unsupported collections, omitted property gates and missing plot context prevent assuming faithful arbitrary future-chain forecasting. Missing material is not equivalent to no ordinary Stage 3 sales.

Sources: [Forecast/source audit](../../../research/mods/csc-future-economy-forecast-20261103.md).

[Complete source map](source-map.md).
