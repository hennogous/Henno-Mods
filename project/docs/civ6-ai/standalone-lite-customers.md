# Standalone Lite customer investment

13 December 2026 · Problems 2.1, 14.1 and 14.2

In the three [supplier games](standalone-lite-supply.md), the AI founded
30 of the 55 customer districts that Lite suggested repeatedly beside
working supply. Of those 30, it completed 29. Fourteen were founded on
a suggested plot. Investigate both the investment decision and the choice
of tile. Finishing a foundation looks like a smaller opportunity here.

| Customer | Repeated suggestions | Founded anywhere in city | Founded on a suggested plot | Completed anywhere in city |
| --- | ---: | ---: | ---: | ---: |
| Commercial Hub | 20 | 14 | 5 | 13 |
| Holy Site | 19 | 7 | 1 | 7 |
| Harbor | 7 | 4 | 3 | 4 |
| Encampment | 4 | 3 | 3 | 3 |
| Theater Square | 3 | 2 | 2 | 2 |
| Entertainment Complex | 2 | 0 | 0 | 0 |

The [reader](../../tools/native_ai/late_placement/lite_customer_investment_results.py)
counts each player, city and district type once. Require two different
turns with available, working-supply suggestions and the first by T220.
An exact placement matches any suggested tile up to foundation. A different
plot may still link another Quarter or yield more Faith, Gold or Science.
Compare ordinary yields and supplier loss before judging the placement.
In 19 of the 25 unfounded cases the city submitted another district and
no matching district from first suggestion through 12 turns after the last.
Two city names could not be joined to the contract log.

### The building gap narrows over time

The three archived `supply1` games had 35 Quarter and stage combinations
at T150 with functioning required materials and at least one completed
customer district. Of these, 26 had both building roles operating.
At T250 it was 59 of 60. The counts come from `chain_funnel` on each
full census. They include trading partners such as Markets that do not
host every associated Service. Measure how early the exchange opens,
since a final building count alone can hide a long delay.

### Comparing with Full

Use the pinned three-Quarter version throughout, including the policy
fix. Full's `StageTwoProfiles` and the economy module's `families`
table explicitly list Bakers and Tailors. The installed files matched
the repository. Report the two original Quarters separately alongside
whole-mod totals because Apothecaries have different guidance coverage.
The benchmark seeds are 121226117, 131226127, 131226137 and a fourth
registered before map generation, 141226147.

## Sarpsborg on 131226127

In the earlier `exchange19` game, the AI also had a Holy Site request from
Manage Great Person on T75. The ordinary Holy Site was founded on T96
and completed on T102. The Shrine finished on T107 and Incense Bearer
worked from T108. The Stave Church finished later. Compare the same
`supply1` save against itself to isolate an investment change.

In `supply1`, while Chichen Itza occupied the production queue, the AI
submitted Campus contracts on T97, T100 and T103 and Tailors on T106.
Its first choice after the Wonder was a Water Mill repair, followed by
Tailors. A city can nominate a different district while it builds a Wonder.

## An unbuilt Shrine changed the district nomination

On seed 131226127 we replayed the same T100 save through T112. The
standalone cost-scaled build, city placement clues and other preferences
were identical. Sarpsborg had two of five slots occupied. The AI could
start a Holy Site and Chichen Itza was already under construction.

| T100 contract 1726 | Missing Shrine forecast | District submitted | Value |
|---|---:|---|---:|
| Control | 0 | Campus | 971 |
| Forecast enabled in Sarpsborg | 48 | Holy Site | 1,110 |

These are two different nominees. The difference between their scores
cannot price the effect on the Holy Site itself. The UI read zero in
both arms at setup. On T101 it read 48 only in the treated city, with
zero in the other 52 city-turn readings for the same player through T112.
The [diagnostic switch](../../tools/native_ai/late_placement/lite_customer_forecast_trial.lua)
only changed the potential building benefit. No Holy Site foundation
appeared by the cutoff. Check follow-through after the Wonder finishes.

At T100 the [native site survey](../../tools/native_ai/late_placement/lite_customer_site_alternatives.lua)
found 14 legal owned alternatives. Plots 1499 and 1572 both had +3
Faith, the highest reading. The Quarter neighbor 1499 had one adjacent
woods and no mountain. The other site had neither. Each arm showed
the same two private placement points at 1499. Keep ordinary adjacency,
including all native terrain modifiers, separate from the forecast.

The earlier T75 reload with current Lite followed a different production
path. It chose 1499 on T99, finished the district T104, finished the
Shrine T113 and activated Incense Bearer T114. A UI queue method failed
in that replay. These dates come from independent native contracts,
district events and live effects. We removed that call before both
T100 tests. The matched checkpoint SHA-256 is
`11b9e94eaf5200f5bfa7d2937c6aa6b6c4d42c8af3a24d11266d0ec5d9b984c6`.
Use [the replay controller](../../tools/native_ai/late_placement/lite_service_unlock_replay.py)
with the `supply1` source arm, study root, cost-scaled release and
distinct labels. Set `--start 100 --end 112 --player 2 --customer 131073 1499 DISTRICT_HOLY_SITE`
and `--forecast BUILDING_SHRINE off` or `--forecast BUILDING_SHRINE on`.

## Why a building forecast can change the district

The Windows Steam XP2 GameCore `4de40abf` at RVA `0x3df7a0` matches the
earlier Ghidra reference `324c51e9` at `0x3dfee0` for the relevant steps
in CalculateDistrictValues. The current pass checks the city's missing or
pillaged prerequisite district, accumulates positive building contributions
by district type, then adds a common value to positive plot entries
(`0x3dfb07`–`0x3dfb1a`, with special handling for row zero). A future
Shrine could make a Holy Site competitive across this city. Choosing a
specific tile still depends on the district's site comparison.

## What protects a good natural site

The UI bridge calls `plot:GetAdjacencyYield` for the actual player, city
and district. Lite compares Food, Production, Gold, Science, Culture and
Faith separately. In the loaded rules a Holy Site earns one Faith per
adjacent mountain, one per pair of adjacent woods and two per adjacent
natural wonder, alongside district, civilization and other bonuses.
The game calculates the total. Counting the terrain again would distort it.
Sarpsborg's single adjacent wood on 1499 therefore cannot explain +3
on its own.

An owned alternative with at least as much of every ordinary yield and
more of one normally blocks the proposed customer cue. The exception
protects the last supplier for the ready exchange. The alternative still
competes in Civ and the pattern must avoid rewarding the damaging tile.
Frontier sites enter the check for unintended bonuses. A missing preview
for an owned alternative withholds the pattern.

The regression case compares a +3 Holy Site with two private points
against a +4 Holy Site with none. The latter blocks the proposal. The
[opportunity reader](../../tools/native_ai/late_placement/lite_customer_investment_results.py)
associates a potential buyer with a single city, turn, plot and unambiguous
district. It reports subsequent submissions separately from all nominations
during the opportunity. A submission can coincide with the first offer
on the same turn.

## Automatic guidance in Sarpsborg

The integrated `buyer2` build uses one spare building preference after
the city publishes a customer site. It checks the operating seller,
working inputs, district slot and unlocked buyer or prerequisite. Normal
trades and repairs have priority for both slots. Completion moves the
pair to the ordinary building review. Both the placement and forecast
are reconsidered on later city reviews.

The T100–129 replays used the same saved position as the Shrine test.
The control ran cost-scaled research. The integrated build also expanded
Stage 4 building pairs and the layout ranking for Specialty access.

| Sarpsborg | Control | Integrated Lite |
|---|---|---|
| District submitted T100 | Campus, 971 | Holy Site, 1,110 |
| First district started after Chichen Itza | Theater Square 1572, T120 | Holy Site 1499, T116 |
| Next district started | Entertainment Complex 1128, T128 | Encampment 1500, T125 |
| Incense Bearer at T129 | Inactive | Inactive |

Lite forecast the Shrine on T100, T104, T111 and T115. The Holy Site
won again at 1,908 on T115 after the Wonder finished. The city completed
the district on T122. On T124 the next review identified the Shrine as
the final building and on T126 the AI submitted a 3,135-point contract.
The Encampment still occupied the queue at the cutoff.

The extended T100–150 pair (`incense150-current` and `incense150-buyer2`)
repeated this sequence. **Incense Bearer operated for 21 turns versus
zero**. Apothecaries 1425 (district 655369) served Holy Site 1499
(1703959) on every reading from T130 through T150. The Encampment
continued receiving Production through T132. No Shrine production entry
appeared in this city's queue, so the exact acquisition method remains
open. In the cost-scaled control a Campus took 1499 on T135. The
historical `supply1` run used it for a Commercial Hub.

Discard the earlier `buyer1` and `stage4` pilots. Civ reported a missing
`BuildingType` column while loading gameplay SQL. The early building
rules survived but later customer and research definitions were absent.
The corrected release declares the intermediate table columns explicitly.
The controller now checks downstream rules against the frozen release
before autoplay. The isolated T100 Shrine experiment used the valid
cost-scaled build.

## Two other customer decisions

**Texcoco, seed 131226127, T75–104.** A Commercial Hub at 2618 beside
Bakers had the highest Gold preview (+3, next best +2). The Bakery
entered production on T90, when the exchange score rose from 66 to 90.
The Encampment contract arrived T91 and the first Market forecast T92.
Both arms started the Encampment T93 and Mont St. Michel T97.

The `queued3` replay recognized the exact Bakery at the head of the
production queue. The T90 Market forecast changed T91 contract 1492
from Encampment (1,287) to Commercial Hub (1,558). The Hub started T93,
finished T96 and the Market finished T98. The AI chose 2395, the same
tile used by the Encampment before. It became available T89 and had
+2 Gold on a desert river. Plot 2618 remained the +3 Gold floodplain
option beside Bakers. By T92 the private placement readings were −2
and +2 respectively. No Market exchange developed at the new location.
Test the spatial signal here separately from district investment.

**Faras, seed 121226117, T75–96.** Both arms submitted a Holy Site at
635 on T88 and built it on 1759 on T90, completing T95. The game showed
+1 Faith there, +2 at mountain-adjacent 1609 and +3 at 1685 beside
Tailors. The last site also carried two private placement points. Lite
withdrew the conflicting Bakers proposal on all four reviews. Tailors
had working supply but lacked a ready seller for this customer. No
future buyer was forecast. This case isolates the remaining **site**
problem. Civ can still prefer another plot after we get the district
type and ordinary adjacency right.

For four-way runs, use the [investment report](../../tools/native_ai/late_placement/lite_investment_results.py)
with the study root and `--arms stock current restore5 full`. It counts
Service turns on the common observations, pools elapsed time by shared
popup-free turns and breaks out Full's two managed industries. The
earlier three-map check with `--arms control supply1` reproduces 4,334
and 5,283 Service turns. Running each arm separately can include extra
readings near the endpoint.

## Pricing a specific footprint

14 December 2026. A +3 site has no fixed bid. The
[three-map control data](../research/mods/csc-ai-district-value-audit-20261115.json)
contains four +3 Gold Commercial Hub choices on T76–150, median 1,450
and range 1,232–1,803. The six later choices had median 3,405. All Hub
foundations averaged +3.06 Gold in the middle period and +2.36 later.
The [historical site test](../research/mods/csc-ai-native-customer-signal-20261116.md)
measured a marginal 35–48 native utility per private point across four
cities. Use these as calibration references. A production contract
and a native plot score are distinct observations.

The [matched price trial](../../tools/native_ai/late_placement/lite_customer_price_trial.py)
selects one city, one customer type and a first eligible turn. Lite
chooses the plot. A larger clue requires working supply, no shared
positive footprint and ordinary yields at least as good as the owned
alternatives. Preserve both signs of the original pattern.

| Texcoco T75 save, 131226127 | Hub submission | Plot founded | Innkeeper through T101 |
|---|---|---|---:|
| Early Market forecast, original clues | T91, 1,558 | 2395 on T93 | 0 |
| Multiply signed amounts by 6 | T91, 1,573 | 2471 on T93 | 0 |
| Multiply signed amounts by 12 | T79, 1,042 | 2618 on T81 | 9 |

The last run completed the Hub on T84, Bakery T90 and Market T92.
The intended link operated T93–101. The smaller winning contract is
from an earlier turn with a different set of alternatives.

**Multiplying raw amounts also rewards the wrong plots.** One point
per two districts gave zero for a single neighbor. With amount 12 it
gave six there. The intended site went from 13 to 19 private points
including the standing edge when a third neighbor counted. Faras also
showed this effect. A rival with one adjacent district received three
extra private points under amount six, and the AI chose it. Keep the
unit requirement on both signs and test the weight of the result.

AI+ uses strategic lists to change `PSEUDOYIELD_DISTRICT` globally.
Real Strategy and RHAI5 tune its default in their main SQL files. For an
opportunity in one city, keep that broad setting unchanged and test the
local forecast with the existing supplier guard.

### Keeping complete pairs intact

The weight experiment kept Amount at +1 and −1 for the entire pattern.
The native preview then showed a positive value on just the intended plot
among observed legal city sites. All these observations used the same
Steam XP2 build and the saved city named in each comparison.

| City and turn window | Result with local pricing | Consequence |
|---|---|---|
| Texcoco T75–101 | Weight 12 left the +2 desert choice intact. Weight 18 moved the Hub to +3 Gold at 2618 on T81. | Hub complete T84, Market T92, Innkeeper T93–101 for nine turns. |
| Faras T75–96 | Weight 12 moved the Holy Site from +1 Faith at 1759 to +3 at 1685 on T90. | Holy Site complete T95. No Service yet by T96. |
| Madrid T200–228 | Three units at weight 6 reached +3 Gold at 2501, an improved floodplain. | The Hub still took +2 desert at 2427 on T225. |

Barcelona's earlier raw amount experiment moved the Holy Site to 1646 on
T205. Keep it as a check for the integrated version. In Texcoco the raw
amount 12 starting T90 sent the Hub to 2471. Test the timing with a clean
weighted signal before drawing conclusions about the decision deadline.

The standalone implementation uses a weight of 18 for one net unit and 6
for two or three. It checks ordinary yield dominance and working supply
before upgrading the signed pattern. Existing terrain-only fallback
patterns retain their prior weight. The city-level forecast still needs
an available slot, the exact operating or queued producer and spare
building capacity in the two-offer budget.

### The placement signal has to precede the nomination

15 December. The matched T75 save tested a weight of 18 in Texcoco
with the Market forecast active in both arms. The same Hub request
(1492) arrived on T91. The site preview showed the added private
unit only at 2618 in both arms by T92.

| First offer | T91 submission | T93 foundation | T96 completion | Innkeeper through T101 |
|---|---:|---|---|---:|
| T90 | 1,586 | 2618 beside Bakers | Yes | 3, from T99 |
| T92 | 1,558 | 2395 away from Bakers | Yes | 0 |

This decision still used the earlier choice when the signal arrived
between submission and foundation. Give an eligible site its price
while the previous item is under construction. Do not wait for an empty
queue. Earlier still, the T75 treatment allowed a different nomination
on T79 and six more active turns by the same cutoff.

The logs and restoration receipts are in
`Desktop/Codex/csc-lite-placement-20261215/texcoco-weight18-t90` and
`texcoco-weight18-t92`. The current manifest changes the load order of
an inactive resource-mod text patch. The gameplay and opening match.

### Integrated price1 replays

15 December. Five completed replays on the same saved positions combined
the signed prices, investment checks and updated review schedule. The
controller verified each release and restored settings after each replay.
The [full-game comparison](standalone-lite-investment-matrix.md) measures
how frequently these situations arise across the maps.

| City | What happened | What to take forward |
|---|---|---|
| Texcoco, T75–101 | Commercial Hub founded at 2618 T81, finished T84. Innkeeper worked T95–101, seven turns. | The stronger local price still moved a district after integration. The exchange opened two turns later than the isolated weight-18 trial. |
| Sarpsborg, T100–150 | Holy Site at 1499 T119, complete T126. Incense Bearer worked T130–150, 21 turns. | The two-unit signal and buyer forecast carried through to the intended customer. |
| Faras, T75–96 | The city submitted a Holy Site while Jebel Barkal occupied the queue. T91 brought a +4 Faith alternative at 1683. Lite withdrew from +3 at 1685. No Holy Site founded by T96. | Preserve the natural-site check. The earlier isolated trial founded the district before that alternative appeared. |
| Barcelona, T175–212 | Lite promoted Holy Site 1646 T196, forecast a Shrine T198. The city submitted Commercial Hub 4637 T203, founded it at 1793 T207 and interrupted it T211. | The competing district won. Separately, plot 1793 left the Holy Site candidate list T182, reappeared T202 and received one of the pattern's three private units before the next review. Track changes to eligible rivals. |
| Madrid, T200–228 | The +3 Gold site at 2501 held all three weighted units before request 5360 T221. The city founded on +2 desert at 2427 T225. | The signal reached the intended plot in time. Keep the cost of displacing the improved floodplain in the comparison. |

These are selected mechanism checks. Keep the two successful links and
the stronger natural alternative as regression cases. The Barcelona
signal was specific to Holy Sites, so it did not reward the Commercial
Hub that later occupied 1793. The four-ring Quarter penalty optimization
is a separate change and leaves these customer patterns unchanged.

### Price on the last recorded offer before nomination

16 December. In the first two [integrated games](standalone-lite-investment-matrix.md#two-maps-with-all-five-profiles),
22 available working-supply suggestions led to a foundation by T250.
The [reader](../../tools/native_ai/late_placement/lite_customer_investment_results.py)
joins the winning contract to its submission and checks the latest
working-supply offer strictly before that turn. It includes prepared
offers in this history. A recorded offer can subsequently be withdrawn.

| Last recorded pricing pass | Founded on that plot / founded |
|---|---:|
| 18 on one ordinary pattern unit | 9/9 |
| 6 on two or three ordinary pattern units | 6/6 |
| No price upgrade recorded on that offer | 2/7 |

Two of the seven had received the upgrade earlier. The map changed and
the ordinary pattern gave way to a solution using longer terrain or
feature thresholds. These solutions keep the existing six-weight yield.
The zero in the price diagnostic identifies a skipped upgrade. The site
can still have private adjacency.

| City | Last recorded price before request | Submission | Actual plot |
|---|---|---|---|
| Meroë, 121226117 | T123, 1687, one net unit using Grassland and floodplain thresholds of four and a floodplain deduction per pair | T126 | 1838 |
| Malinalco, 131226127 | T168, 2614, one unit from three Grassland tiles | T171 | 2470 |

Both had buyer forecasts and an adopted player strategy before the
submission. Use the [diagnostic overlay](../../tools/native_ai/late_placement/lite_customer_price_trial.py)
to test stronger prices on the exact fallback. Its additional definitions
cover one host type and leave the supplier deduction untouched. The
separate Sedeinga case had two viable sites and a player-wide Hub strategy
adopted on T167, before its T181 nomination. Test the two-site pattern
independently. Neither test directs construction.

### Stronger prices on longer patterns

**16 December. Keep the existing catalogue.** The extra definitions moved
one unit of private adjacency from weight 6 to weight 18 on each intended
plot. The two cities submitted exactly the same orders at the same values
in both versions. Adding these definitions to every customer would expand
the database without an observed improvement.

| Same checkpoint for each pair | Strong signal in the trial | Native district decisions in both replays |
|---|---|---|
| Meroë T100–135 | Commercial Hub 1687, T114–133 | The sixth slot opened T113. The AI submitted Industrial Zone 2208 at 2,031 on T126 and founded it on 1909 T129. All 70 city contract rows matched. |
| Malinalco T150–179 | Holy Site 2614, T156–169. The control first reached this price T166. | The AI submitted Entertainment Complex 3453 at 3,884 T161 and Commercial Hub 3573 at 3,102 T165. It founded both by T168 and had no slot left T169. All 83 contract rows matched. |

These resumes changed which district the city pursued compared with the
original uninterrupted games. They answer the narrower question of whether
a stronger site signal changes **district choice** in these positions.
The original same-district site losses remain unexplained. Compare the
paired `meroe-` and `malinalco-` folders with the suffixes `price1` and
`long1` under `Desktop/Codex/csc-lite-placement-20261215`. The inputs record
the checkpoint hashes. Use `CSC_CUSTOMER_PRIORITY_READBACK` for the
two yield channels, `CSC_CUSTOMER_WINDOW` for slot availability and
`AI_CityBuild.csv` for the actual submissions.

### Two good Hub sites in Sedeinga

**16 December. One safe alternative can be worth keeping.** On map
131226127 the Commercial Hub moved next to Bakers 1173 without changing
the production schedule. Both adjacent plots gave +1 Gold. The site
chosen by the control gave zero. The same city, original supplier and
contract can be followed across both T175–190 replays.

| Sedeinga | Existing price | Shared price |
|---|---:|---:|
| Ordinary Gold at 1247 / 1174 / 1469 | 1 / 1 / 0 | 1 / 1 / 0 |
| Private site units at 1247 / 1174, T178 | 2 / 1 at weight 1 | 2 / 1 at weight 6 |
| T179 submission 4083 | 2,531 | 2,816 |
| T181 submission 4160 | 2,270 | 2,539 |
| Foundation T184, finished T189 | 1469 | 1247 |

The private units came from one point per **pair** of adjacent Plains.
The [overlay](../../tools/native_ai/late_placement/lite_customer_price_trial.py)
switched to the existing weighted yield. The standing private point for
being beside a Quarter stayed in place. The +269 difference in the winning
bid includes a change of plot. The diagnostic ended one turn after completion,
before assessing a Market or an Innkeeper. Compare `sedeinga-price1` with
`sedeinga-peer1` under `Desktop/Codex/csc-lite-placement-20261215`.
Both used the T175 checkpoint with SHA-256 prefix `62767059c058`.

The two original price1 logs have 40 shared-site records. One T220 record
repeats across the observer handoff. The other 39 city-turns represent eight
pairs, two for Hubs, three for Holy Sites and three for Encampments. The
Sedeinga Hub and one Holy Site were the only subsequent foundations of
those customer types in those cities. The Holy Site already used an
offered site. Treat access to another eligible plot as a narrow exception.

For `pair1`, allow exactly one other safe plot with an equal preview in
all six ordinary yields and working supply from the same Quarter. Require
at least one ordinary point and no better owned alternative in any yield.
This keeps a zero-yield defensive choice with Civ. Retain the solver's
checks for resources, reserved sites, unknown neighbors and unowned
competition. The preferred site may receive 12 or 18 private points and
the other site at most six. Keep the broader production and forecast
signals at their previous confidence threshold. The trace records the
eligible alternative in `CSC_LITE_SHARED_PRICE` and the actual positive
spill in `CSC_LITE_SHARED_CUSTOMER_SITES`.

The integrated `sea1` replay repeated the same T181 Hub request at 2,539,
foundation on 1247 at T184 and completion at T189. Another city in this
replay received the shared Holy Site signal at 2346 and 2273. Each plot
had +1 ordinary Faith. That city founded a Dam at 2197 on T187.
In the separate T175–184 Encampment check on 121226117, both 2528
and 2602 had zero ordinary adjacency. The T178 shared pattern retained
its ordinary weight. The new price did not apply.

### Looking ahead before Currency

The T25–66 replay on 121226117 compared `terrain1` with `future1` on
the same checkpoint. The latter allowed the existing shortlist to price
future host terrain before the unlock. Seven additional comparisons
found +2 Gold Hub plots in two cities. In each, the leading Quarter
footprint stayed ahead. On T34 the AI kept Bakers 2066 with space at
1993, then founded the Quarter on T35. Both runs had identical records
for 88 Quarter offers, 26 Quarter observations, 43 other district
observations and 18 customer prices. The early preview works, but this
window gives no reason to expand the search budget.

On T34 the player 3 research file scored Currency with 12 turns remaining.
The candidate found a legal Hub tile and a +2 ordinary preview anyway.
Player 4 likewise had nine turns of research cost showing on T43. Its
T60 callback still saw the gate closed when the research file for T60
recorded ownership. Use T34 and T43 for the unambiguous locked cases.
Keep the distinction between an ordinary map preview and admission.

The new trace recorded eleven rejections for a stronger natural site,
including repeat reviews. Ten compared sites one ordinary point apart.
None of the eleven had the matching producer ready. Keep the existing
natural-site limit while investigating mature sellers.

### Why two cities chased Harbors on a lake

**16 December, standalone Lite.** On 121226117 Edinburgh and Aberdeen
were competing to serve Tailors 905 from different sides of the same
lake. The district eligibility check passed. The native AI assigns a
coastal district on a lake an intrinsic value of **−9,999** before the
ordinary adjacency calculation. Stronger placement clues cannot repair
that part of the evaluation.

| City and proposed Harbor | Available reviews / Lighthouse forecasts | First to last suggestion | Local Harbor submitted |
|---|---:|---|---|
| Edinburgh 906 | 15 / 14 | T101–155 | No |
| Aberdeen 831 | 10 / 10 | T107–183 | No |

In `price1`, Scotland followed the Harbor strategy from T101 and stopped
on T195. Forres submitted a Harbor on T103. The two lake offers used the
same Sheep at 978. In Kerma on 131226127 the sea site at 660 received a
single available offer and went on to earn 88 Service turns. Across ten
T250 games on these two maps, 78 of 80 distinct Harbor starts were on sea
at T1. The other two starts were on plot 2579, classified as land at T1.
None were on an opening lake. Use owner-filtered foundation events,
deduplicated per plot per game, and the original map for this classification.

**Engine trace.** Ghidra on Windows XP2 `324c51e9` maps CanHaveDistrict
to the placement check at RVA `25a360`. For the district flag at byte
`e1`, bit zero, it requires shallow water. The district Value function
at `52d500` tests the same flag, calls IsLake at `52d647` and returns
the signed value at `b66cb0` on a lake. In the actual benchmark core
`4de40abf`, the calls at `25a7f9` and `25a812` distinguish shallow water
from ordinary land. The value routine at `52d4e0` tests the flag at
`52d5de` and calls the lake predicate at `52d627`. The branch returns
−2,559,744 in Q8, equivalent to −9,999. This is the district's intrinsic
input to NetValue. Final contracts use different units.

**Test the correction.** `sea1` starts with `pair1`. Remove lake credit
from the initial coastline scan, planned customer footprints and proposed
sites for every loaded district with the Coast flag. Retain all built
customers, including existing lake Harbors. The Workshop planner uses
its own placement path. Replay both versions from the T100 Edinburgh
checkpoint (`e077e47f8f57`) before measuring the candidate on four maps.

**Matched result through T116.** The corrected build removed all seven
lake offers (five Edinburgh, two Aberdeen) and all five Lighthouse
forecasts in the two cities. Aberdeen kept considering the Holy Site at
830 beside Edinburgh's Tailors. The same T111 order 1808 changed from
a Campus at 1,172 to a Tailors Quarter at 1,501. The control founded the
Campus on 1050 T113. The corrected build founded Tailors 977 on T115,
adjacent to the working Sheep pasture at 978. Both Quarters can use this
input, and damage to it would affect both cities. Check the longer games
for an operating sale and any lost Campus investment.

### Testing the remaining nomination gap

On the first two `price1` maps, 23 of the 45 working-supply opportunities
never saw that district founded. Twelve were Holy Sites. In 21 of the 23
cities another district type got a local Build City District submission
before the last offer plus twelve turns. Ten missing customers had received
both an upgraded site and a buyer forecast at some point. Those ten
included Edinburgh and Aberdeen, six Holy Sites, one Hub and one Encampment.
Only one of the ten received a local submission for the proposed district
in the window.

### Tenochtitlan at three times the price

On 16 December, the T175–190 replays `tenochtitlan-price1` and
`tenochtitlan-ceiling` compared a [local price change](../../tools/native_ai/late_placement/lite_customer_price_trial.py)
in this one city on 131226127. Plot 1953 showed two private units at
weight six in the control and two at weight 18 in the trial. The native
preview confirmed the swap on **all 16 readings**. Both retained one
standing point, room for a seventh district, legal placement, an available
Holy Site and five Shrine forecasts. The city grew from 20 to 21.

All 20 of Tenochtitlan's production rows were identical. The city made
no Holy Site submission. Its five new `Build City District` contracts
requested Military Engineers, including contract 4298 at 3,324 on T184,
selected T185. The Café selected T186 was cancelled T187 when the city
chose a Settler. Keep the existing price. This window points to the step
between an attractive site and a district construction request.

Filtering T1–250 `AI_CityBuild.csv` by original AI seats, `SUBMITTED`
and the `Build City District` tree gives these counts across four maps.
Use the item columns to separate the requests and include each resumed
turn only once. An individual unit can attract several requests.

| Profile | District requests | Builder requests | Military Engineer requests |
|---|---:|---:|---:|
| Stock | 1,634 | 981 | 202 |
| Previous Lite | 1,642 | 606 | 204 |
| restore5 | 1,643 | 808 | 299 |
| sea1 | 1,652 | 787 | 271 |
| Full | 1,613 | 874 | 345 |

Only Montezuma issued these unit requests in this roster. In the shipped
tree node 24 receives the district, while nodes 25–34 include the player
ability check and the hurry contract. The 1,058 unit submissions on sea1
are separate from its 1,652 district requests. Of 46 named customer
opportunities that never reached foundation (including single reviews
through T250), 12 had either kind of unit request in the same city from
first offer through 12 turns after the last, including three with Engineers.
That leaves 34 misses elsewhere to diagnose. Preserve the native hurry
behavior and keep the district filter on the actual item.

### Edinburgh and Stirling waited over 100 turns for their Holy Sites

On the fourth `sea1` map (141226147) the original AI seats earned
1,820 Service turns. Bakers accounted for 1,759 and Surgeons for 61.
**No Tailors Service operated.** At T250 six of 14 Tailors had a
working Base and all six had a Textile Workshop. Four had a Tailor.
No supplied Quarter had an adjacent Harbor. The three Holy Sites in
the table all took a proposed site beside their intended Tailors.

| City | Quarter | First site offer | Winning district request | Foundation | Completion |
|---|---:|---:|---:|---:|---|
| Edinburgh | 2677 | T122 | T232 | T234 | T239 |
| Xalapa | 971 | T191 | T240 | T244 | Unfinished |
| Stirling | 2677 | T101 | T242 | T248 | Unfinished |

Two cities planned around the same working Flax at 2678. Stirling
submitted a Holy Site on T200 and again on T217 before the winning
request. Edinburgh spent the middle game building an Industrial Zone,
Theater Square and Spaceport. It finished the Holy Site, started a power
plant on T239, picked Launch Mars Base on T242 and submitted the Shrine
on T243 at 1,220. There was still no Temple on T250.

**A decision to test.** Edinburgh proposed its exact Holy Site on 2676
on T122 with two private units at weight six. The player's Holy Site
preference was active that turn. A new Tailor could already sell to
the Market at 2602. Lite gave that Tailor its top closing priority,
and the city selected it on T129. The first Shrine forecast appeared
on T130, the same turn the Industrial Zone entered the comparison at
2,247. This is a timing candidate even with a good placement cue.

The [closing-seller diagnostic](../../tools/native_ai/late_placement/lite_customer_price_trial.py)
uses T125 save `7afff6b5fd04`. Allow a spare forecast when this city's
first building offer would close a real exchange and the exact same
producer could serve another confidently placed customer. Keep the
other customer's unlock, working supply and stage gates. Compare the
passive Shrine preview and native district submissions through T140.
Only the diagnostic pin uses the earlier forecast.

**16 December result.** Edinburgh received the Shrine forecast four turns
earlier. In `edinburgh-sale-early` Lite published it on T126 and the
city's potential Shrine yield read +48 from T127. In `edinburgh-sale-sea1`
the equivalent turns were T130 and T131. Both retained the same Holy
Site signal on 2676. All 23 Edinburgh production records matched. The
Industrial Zone request 2717 at 2,247 on T130 led to a foundation on
2308 on T138 in both. The earlier forecast reached the city in time.
Keep the existing rule and the spare slot for other building work.

### A possible sale in Roxburgh

The `future1` T175–198 control found a functioning seller beside Hub
site 688. That site had a Farm, started at zero Gold and reached +1.
Site 540 had +2 Gold. The comparison withheld the Hub signal throughout
and the AI founded a Theater Square on 540 at T197. The human-facing
design grants additional income only once the buyer exists.

The diagnostic `exchange1` replay keeps Civ's land cost and the guard
against placing on resources. Test only a +1 candidate facing a +2
alternative when there is an operating seller in the same city. Require
an unlocked buyer and enough population for its declared exchange to
replace the missing yield with another two units projected on an improved
plot. Check the actual winner. The replay has no effect on release pricing.

**16 December result.** The exchange changed the choice of district.
Both arms loaded the T175 checkpoint `30bf806f6382`. They started the
same Entertainment Complex on T176 and Campus on T186. The city put
production into the Library on T192 and University on T193 in both games.

| Same district opportunity in Roxburgh | Control, future1 | Trial, exchange1 |
|---|---|---|
| At population 9, Hub 688 +1 vs +2 elsewhere | Withheld | Withheld |
| At population 10, T190 | Withheld | Two units at weight 6 and a Market forecast |
| T193 district contract 4122 | Theater Square, 2,991 | Commercial Hub, 3,575 |
| T197 foundation | 540 | 688, beside Bakers 762 |

The Bakery–Market declaration gives 0.101 units per customer citizen.
The trial conservatively counted only whole units of each declared
return. At ten population the same city could recover a point of Gold,
plus a point each of Food and Production once the Market operated.
The two extra units cover the trial's allowance for displacing a Farm.
The projected benefit depends on completing both the Hub and its Market.
The T198 endpoint captured the foundation.

The comparison also exposed another opportunity. The +2 rivals at 540
and 615 started with Flax and Cattle. As late as T190 and T195 two nearby
cities still planned Tailors relying on that same Flax at 540. The
control's Theater Square occupied it on T197. Check whether a stronger
natural site would cost a planned supplier before allowing it to veto a
safe alternative. Keep independent evidence for a sale repaying the gap
and for the value of preserving the deposit.

### Roxburgh followed through with an Innkeeper

The longer pair from [the same checkpoint](#a-possible-sale-in-roxburgh)
repeated the two T197 foundations. In `roxburgh-exchange1-t225` the Hub
finished on T201. The city immediately chose a Market at 871.9. Its
production reached 64.5/60 on T202. That Bakery and Market operated
an Innkeeper on every reading from **T203 through T225**. Flax 540
still featured in Tailors plans on T225. In `roxburgh-future1-t225`
the Theater completed T203 and the city selected an Amphitheater.
No Innkeeper operated in Roxburgh. The control's last complete Service
reading was T224, giving 22 extra Innkeeper turns on the common sample.
All players together recorded 611 versus 586 Service turns on T176–224.

Standalone Lite now compiles the population-based transaction with its
actual producer and buyer. Replacements can inherit the same sale.
Reconsider a +1 site facing a +2 alternative only if an operating local
producer can sell to the unlocked buyer. Count whole units of the actual
returns. Cover the missing yield in kind and leave at least one additional
unit, or two if the AI would lose an improvement. Keep competing paired
sites and stronger alternatives protected. Reuse this calculation only
within one candidate comparison. A prerequisite such as a Shrine cannot
promise a Temple's returns. The normal signed pattern, production and
capacity checks still apply. The experiment used a city-specific
[overlay](https://github.com/hennogous/civsupplychains/blob/1ffdcd30/project/tools/native_ai/late_placement/lite_customer_price_trial.py).
The [integrated code](https://github.com/hennogous/civsupplychains/commit/94f456e1)
repeated the outcome in `roxburgh-integrated-sale1` from the same
T175 checkpoint. The T193 Hub request at 3,575 was followed by a
second at 3,211 on T196. This second contract, 4244, won. Hub 688
started T197 and finished T201. The Market drew a request at 2,663
on T203. The city queue spent T202–206 on a unit, so leave the Market
acquisition method open. The same producer and new recipient operated
an Innkeeper on all six readings from T205 through T210.
