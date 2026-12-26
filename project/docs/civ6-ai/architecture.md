# CSC AI architecture

## AI Lite — following a layout across turns

Lite gives each city one preferred layout. It can
start from either district. A city with a Quarter may support a customer
in the next city. A city with a customer may seek its own supplier Quarter.
The [development cases](roadmap.md#next-design-to-test--follow-an-exchange-across-decisions)
explain where this matters.

### How a city review reaches Civ

The [Lite source](../../../Civ%20Supply%20Chains/Lua_UI/AI/CSC_AI_Lite.lua)
has one industry pass for both ordinary and urgent work. Start at
`reviewPlayer`. It checks construction and displaced plans before
selecting a city for a full review. A building change can instead use
the short path if no site decision is pending and the map survey is
still fresh. That path leaves the survey deadline alone.

```mermaid
flowchart TD
    P[Player turn] --> Q[Check queue and plan changes]
    Q --> S[Due survey or map change]
    Q --> B[Building change with fresh map]
    S --> L[Rank Quarter sites and resolve competing layouts]
    L --> I[Inspect the proposed or founded Quarter]
    B --> I
    I --> R[Request player preferences]
    I --> T[Collect local trades with working Base]
    T --> U[Select up to two building offers]
    U --> C{Full review?}
    C -->|Yes| A[Price customer sites]
    A --> F[Consider a buyer in a free slot]
    F --> W[Publish city building forecasts]
    C -->|No| W
    R --> N[Civ makes its choices]
    A --> G[Protect suppliers during full reviews]
    G --> N
    W --> N
```

`reviewIndustry` shares a supplier survey across two decisions.
`requestInvestments` uses each real queue to decide whether to request
player-wide interest in the Quarter, trading buildings, an unlock or a
Builder. `offerLocalTrades` checks the actual pair for the local building
forecast. A proposal alone can ask for its district. A founded Quarter
with working Base can prepare a trade across a city boundary. The
Workshop profile additionally calls `renewFoundation` on an unfinished
Quarter. Changing ownership clears customer cues and building forecasts
together. The Service research and recovery callbacks share their own
player snapshot for the turn.

For an unbuilt customer district, the signed pattern prices **where**
to place it. A forecast for its first building can raise the value of
building that district anywhere in the city. In the [Madrid replay](standalone-lite-investment-matrix.md#madrid-and-the-earlier-shrine)
each of 12 Holy Site options rose by the same amount. Standalone Lite
can now use an idle forecast slot for a Stage 2 or 3 buyer when the
supplier works and its missing producer can enter construction.
Require an available district and a confident site. Check the actual
producer city's queue, including across city boundaries. Keep the
stricter operating or queued producer test for a sale that trades
away natural adjacency. These checks reuse the current review and
the existing private yield. They add no persistent plans or timers.

Standalone Lite can ask the native Builder evaluator to restore a
missing link. The player-level strategy affects other eligible tiles,
so a request requires a legal supplier job and an exchange whose
other prerequisites already hold. Every Quarter keeps its gameplay
mapping. Farm and Mine each get a private yield, and improvements
that require a resource share a third. SQL checks the loaded placement
rules, including modded hosts. A job that also allows bare terrain or
features gets its own price instead of joining the resource group.

The [three-Quarter tests](standalone-lite-investment-matrix.md#two-lean-maps-17-december)
used 12 relationships, six strategies and three recovery yields.
Farm requests keep separate industry cooldowns. Lua resolves simultaneous
requests for one yield by stable strategy ID, so a player asks for each
price only once that turn. Civ can still decline the selected strategy
during its cooldown. No timer is simulated in Lua. The comparison
records actual activation separately from reservations and repair.

The 17 December consolidation combined two player preference passes.
In an offline comparison with `483203de`, the requested city and item
sets agreed in 65,536 simulated states. The fixture varied supply,
improvement jobs, producer alternatives, city ownership of the buyer,
nearby Builders, existing buildings and queue eligibility. Unique queue
queries fell from 154,332 to 80,609 in the fixture. The effect on live
turns depends on how often a city lacks Base or Specialty. Both
`lean1` games use the earlier frozen code.

### What survives a review?

| Version | What the next review inherits |
|---|---|
| Earlier Lite (`lifecycle1`, Workshop `closeTrade`) | The active native clues, supplier switches, review state and recorded target plots survive. Each city review rebuilds its local `plans` table. The previous Quarter and customer plots have no shared identity to break a tie. |
| AI Full | `CSC_AI_PlanContinuity.LayoutRecord` stores a proposed pair per city and Quarter, with both cities, deposits, substitutes and purchase cost. A separate record follows native-confirmed Quarter decisions. `CSC_AI_EconomyAdapters` reads and rechecks both. |
| New Lite | One preferred spatial pair per city. The first turn and the two typed plots can survive the transition from two empty sites to one missing district. A separate pair identifies the supplier Quarter and customer district for building decisions. |

### Shared decisions

| Decision | Shared behavior in both Lite profiles |
|---|---|
| Before either district | Compare a short list of Quarter sites and possible customer plots. Publish compatible clues for both where capacity and terrain permit. |
| One foundation | Recheck ownership, supply, slot availability and alternatives. Keep a viable second footprint during a temporary hold. A working supplier can justify a stronger clue beside a founded Quarter. |
| Competing plans | Withdraw a competing Quarter clue if it would cover a critical supplier or the chosen footprint. Where possible, discourage other districts from taking the last input. |
| Buildings | Recheck the two physical plots and the next legal step in each city. Forecast up to two investments. An operating partner can justify the higher closing value. |

Standalone also prices the loss of a matching improvement more highly
after the Stage 2 civic. Workshop keeps its original improvement amounts
and early foundation planner. The stronger seller, direct first-work,
repair and Workshop supplier-weight trials are separate experiments.

### Follow the districts even when the plan changes

The [layout reader](../../tools/native_ai/late_placement/lite_exchange_results.py)
tracks both the saved plan and the districts it was trying to connect.
For each exact first foundation it follows that owner's district until
the plot changes owner or gets a new district handle. A later foundation
of the same customer type on any adjacent plot can complete the layout,
including one in another city. Count each actual Service link once per
observed turn. This also works when the customer comes first.

On 101226097, `exchange2` had the following Quarter-first outcomes.

| What happened after an empty layout was proposed | Standalone | Workshop |
|---|---:|---:|
| Intended Quarter founded there | 13 | 23 |
| Original plan continued | 6 | 12 |
| Original plan issued a customer clue | 3 | 6 |
| Both founded under the same plan | 0 | 1 |
| Adjacent customer completed, including later revisions | 2 | 1 |
| Layout produced a Service | 2 | 0 |
| Service turns from those layouts | 151 | 0 |

Standalone recovered one original Holy Site and one alternative Hub
after a change of plans. Workshop completed Kawa's Hub beside Bakers
but never established the exchange. This table covers the openings
where both district sites started empty. Other links, including those
using an existing City Center, contribute separately to the game total.

### Remember the supplier that can actually serve the plan

After the `exchange15` pin, both profiles use the existing six-tile
survey to rank material copies. Prefer a working improvement, then a
mapped improvement that needs repair or an eligible new job, then a
raw deposit. The first tile in the fixed ring order wins a tie. The
saved plan keeps the Base plot, while conflict checks during the same
survey can use both Base and Specialty plots.

The earlier implementation could remember a blocked copy when another
tile supplied the only eligible job. The regression fixture reproduced
this with an incompatible improvement, a locked site and a damaged
supplier. When nothing works yet, Lite now withholds its own competing
Quarter clue on the only eligible job. Look for `base_job` and
`specialty_job` in the conflict trace. A second eligible tile removes
that restriction. Builder routing and district selection stay with
the game. The change needs a full-game observation.

### Cross-city building reviews need two plots

`exchange6` began saving the seller and customer plot indices together.
The seller-side survey already passed two plots to `inspectPair`.
The reverse survey starts at a district returned by
`GetDistrictByIndex`. A district has coordinates and its own ID.
Resolve its map plot before reading a plot index or comparing the
location of a building. Skip a pair if the plot is unavailable.

The original standalone `exchange7` and `exchange8` replays on
101226097, T75–95, both hit this bug on T91. The Lua fault handler
disabled subsequent reviews across the session. Both runs showed
zero reviews on T92–95. Exclude them from the comparison. The older
`exchange2` survey used the supplier plot for the reverse building
check and did not store the two indices together.

`exchange12` changes the reverse lookup only. Replay labels ending
in `plot` carry the same correction on the original experiment pins.
The offline regression supplies a district with coordinates and no
plot API, then checks that the buyer proposes a Temple for an operating
Tailor in the neighboring city.

All three corrected standalone replays (`exchange7plot`, `exchange8plot`,
`exchange9plot`) reached T95 without a review fault. There were 7, 6, 6
and 7 city reviews on T92–95 respectively. Each replay recorded the
same handoff in Stirling (player 5, city 65536).

| Turn | Evidence |
|---|---|
| 80 | Lite recorded Commercial Hub 1859 beside another city's Bakers 1858, supplied by 1857. Civ submitted Hub contract 1344 at 768. |
| 85 | Lite published the exact site clue. Civ selected contract 1344. |
| 89 | Civ finished the Commercial Hub. |
| 91 | The buyer's review proposed a Market linked to the neighboring Bakers. |
| 92 | Civ submitted Market contract 1697 at 930. |
| 93–95 | Lite renewed the Market offer on T93. The contract still awaited selection at T95. |

Both interrupted runs lacked the T92 Market submission. The fix restored
reviews across the empire, so isolate the Market offer separately to
measure its contribution. All three corrected runs earned 67 Storekeeper
turns and no other Services during the window.

### When does Civ invest in a suggested building?

Run [lite_building_windows.py](../../tools/native_ai/late_placement/lite_building_windows.py)
on the closed T250 folders for one profile at a time. Count the first
local offer per player, city handle and building across both slots.
Recover the city from the enclosing review. Include actual spending
through T249, even if the offer later expired. The queue names the
city without an owner, so omit ambiguous names and give each proposal
at least ten turns before the cutoff. Purchases require a matching
contract. The median covers only cases with observed spending.

| Profile | First offers | Identifiable with time left | Spent by +10 | Spent by T249 | Median turns |
|---|---:|---:|---:|---:|---:|
| Standalone lifecycle1, three seeds | 62 | 54 | 36 | 50 | 6 |
| Workshop closeTrade, three seeds | 151 | 109 | 41 | 88 | 13 |
| Standalone exchange2, 101226097 | 27 | 26 | 21 | 26 | 5.5 |
| Workshop exchange2, 101226097 | 53 | 34 | 11 | 28 | 16 |

Workshop's earliest suggestions include Granaries beside unfinished
Quarters. In the three controls only 4/41 received spending within ten
turns, versus 26/53 Bakers producers and 11/15 Tailors producers.
The early start of the Granary clock matters when comparing profiles.

Of the 41 Workshop Granaries, 34 first received a suggestion beside a
single unfinished Bakers, six beside a finished one and one beside
multiple observed districts. Of the 34 foundations, 30 reached completion
under the original owner and district ID after a median 32 turns from
the offer. In standalone seven of 16 suggestions began beside a
foundation. All seven finished after a median one turn. Starting the
clock at the first closing signal instead, 11/19 Workshop and 7/8
standalone Granaries showed their first spending on that turn or in the
next ten. This second cohort requires a closing signal by T239. It
selects exchanges whose producer came online. Early completion of the
Quarter remains the more promising place to intervene.

Within the ordered city decision log, another item had already been
chosen on the same turn as the first later submission for 22/107
Workshop control requests and 7/48 standalone control requests. For
`exchange2` these counts were 4/34 and 3/20. At Sedeinga, Mont St.
Michel was submitted T168 and chosen T170. The Tailor suggestion
appeared T169 and its 10,569 request followed the Wonder selection
on T170. T175 and T200 still showed a working Flax supplier and
Temple. The city put 16 production entries into the Wonder and 26
into Builders from T165 through T249, with none for the Tailor.
Distinguish a late submission from a bid that competed and lost.

**Stage 3 sensitivity test.** From the 81226097 Workshop `closeTrade`
T200 save, compare `exchange12` and `seller288` through T240 with
`rhai5_saved_building_replay.py --test-delivery --watch-trades`.
[lite_seller_window.py](../../tools/native_ai/late_placement/lite_seller_window.py)
creates the diagnostic pin with `--pin` and compares the two finished
replays without it. Both use the same Lua, +48 preparation, customer
and Stage 2 rules. For a Stage 3 producer the experimental SQL raises
only the closing component from +96 to +240, doubling the combined
private forecast from 144 to 288. This applies in all eligible cities.
In both replays Shaat had the Water Mill by T223 and Market by T225.
Its T225 Bakery request was 2,233 in both. The closing preview changed
on T228. The next requests on T232 were 6,110 and 11,908. Both cities
had selected Campus on T230 (contract 62,104.4) and went back to a
21,352.5 strategic project on T235. Neither spent production on the
Bakery. Both recorded 158 Storekeeper, 167 Innkeeper and 31 Sacristan
turns. The higher amount reached the native bid, but arrived after
the Campus choice and was still below the later project. Keep the 144
combined amount. The replay's building dates differ from the original
full-game chronology and should be compared only within this pair.

### Kerma and Heh completed the customer-first plan

The 12 December Workshop comparison on 101226097 paired `exchange15`
with `closeTrade` from opening `5e55e82d5221`. Both reached T250.
The candidate recovered from T75 after losing its observer. Use the
248 common Service readings (T2–249) for both arms. The reference
scores 938 when its extra T250 reading is included.

| Measure | closeTrade | exchange15 |
|---|---:|---:|
| Storekeeper | 630 | 703 |
| Innkeeper | 206 | 237 |
| Sacristan | 96 | 13 |
| All other Services | 0 | 0 |
| Total / excluding Storekeeper | 932 / 302 | 953 / 250 |
| Quarter foundations / initially supplied | 67 / 61 | 67 / 65 |
| First losses of last Base | 20 | 17 |
| Interruptions / resumptions | 19 / 2 | 14 / 0 |
| Popup-free seconds, mean / maximum over 197 common intervals | 7.78 / 48.1 | 8.06 / 46.7 |
| Surviving AIs / cities / population at T250 | 5 / 66 / 574 | 4 / 66 / 611 |
| Production / net Gold / food surplus at T250 | 1,769 / 671 / 318 | 1,750 / 445 / 317 |

Five exact planned links earned 207 turns, 194 Innkeeper and 13
Sacristan. The reference Sacristan at Faras ran T106–201. In the
candidate Heh founded Holy Site 2149 on T65 and completed it on T86.
Kerma marked adjacent Tailors 2076 on T90, founded it on T94 and
completed it on T117. Both Flax deposits were working at T100.
Kerma chose its Tailor on T140. Heh selected the Temple on T148.
The Service ran T158–170. Heh changed owner around T170. By T175
Kerma still had its buildings and a working Flax, but had lost its
same-owner customer. An earlier start and a second customer could
both improve durability here.

For plans that began on two empty sites, 29 Quarters landed first
on the planned tile. Of these, 28 used the last district slot.
Four gained a completed partner, two at the original location and
two at another adjacent site. Of the 22 with a subsequent comparable
Workshop placement, four had a customer cue at the preceding review
and none chose that exact site. One had no intervening review, one
failed to encode a cue, and 16 had no site cue. Seven of the 16
still held a customer plan. After losing the final Base, all five
tracked city reviews arrived within three turns.

Reproduce from `101226097/exchange15-vs-best.json` and
`lite_exchange_results.py` on `lite-workshop-exchange15-t250`. Use the
Workshop log for foundation order, the queue for building selection
and the physical observer for ownership and working effects.

### Which half of the plan wins a district slot?

`lite_exchange_results.py` reports `workshop_slots.choices` for the
last completed review before each Workshop placement. Count the first
capacity-consuming placement after each review. Include neighboring
cities and plans that started with a district already on the map.
Use the ordinary K243 comparison for this table. The separate military
branches took another 9, 4 and 13 slots respectively in `exchange15`.

| What the city had when planning | exchange2 on 101226097 | exchange15 on 101226097 |
|---|---:|---:|
| Empty pair, proposed Quarter won | 24/35 | 29/39 |
| Empty pair, proposed customer won | 0/35 | 1/39 |
| Customer already present, proposed Quarter won | 4/8 | 7/11 |
| Quarter already present, proposed customer won | 6/45 | 8/49 |
| Quarter already present, same customer type on another adjacent tile | 1/45 | 2/49 |

In the combined candidate, 13 of 39 empty pairs had a matching
customer clue. Eight of these placed the Quarter first, each with a
+12 Quarter signal. Drammen placed the Harbor on 2321 first at T200.
Its Aerodrome took the planned Tailors tile 2322 on T227 in the separate
military branch. Kerma's successful plan began with an existing Holy
Site in Heh. These are distinct ways to build around a customer.

Of the 49 ordinary decisions after an existing Quarter, 15 had the
matching customer cue and four chose that exact district and tile.
Four more exact placements came from the other 34. This comparison
includes all established Quarters regardless of how the AI found them.
It supplements the 22 next-slot observations for the two-empty-site
plans above. Different levels of supply and native adjacency affect
which offers Lite can publish.

**Cempoala replay.** In the Workshop game above, the city offered
Hub 2775 and Bakers 2776 from T104. Bakers won T124 with a score of
70 and filled the second slot. Supply was working by T127. Tailors
took the next slot T141 and the Hub went to 2628 on T159.
[The sequencing trial](../../tools/native_ai/late_placement/lite_customer_first.py)
uses the original recovered T75 save, with a living return seat and
the same observations for both runs. Run it with the benchmark root
and `--run`. Only the test Lua differs. It can retire the entire Bakers
clue bundle after the matching Hub clue is active. The shared plan
survives. Each regular review starts again from current conditions.
Keep the city and plot filter confined to this controller experiment.

### First full Workshop game with exchange2

On 101226097, the T250 comparison used the same opening as `closeTrade`.
All 249 turns from T2 were covered. Group the physical links by **first
active turn** and credit each group all its active turns through T250.

| First active | Prior links | New links | Prior Service turns | New Service turns |
|---|---:|---:|---:|---:|
| Through 150 | 7 | 4 | 332 | 298 |
| 151–200 | 8 | 9 | 376 | 312 |
| 201–250 | 8 | 5 | 230 | 87 |
| Total | 23 | 18 | 938 | 697 |

The last group accounts for 143 of the 241 lost turns. Across all
links, dividing active turns by turns available from each first activation
through T250 gives 938/1,836 (51%) and 697/1,326 (53%). Fewer openings
and their timing deserve attention first. Storekeeper changed from 634
to 542, Innkeeper 208 to 127, Sacristan 96 to zero and Dockmaster zero
to 28. Mean popup-free time on 196 matched turns was 7.86 and 7.93 s.

Of 72 attempts beginning with both sites empty, 35 spanned multiple
reviews. All 72 received a Quarter clue and none a matching customer
clue. In 23 attempts the Quarter landed on its planned tile. Twelve
continued with the same planning city, first turn, seller and two
typed plots. Six of those recorded the matching customer clue. One
got both foundations during that plan. In Kawa, player 5 proposed Bakers
2435 and Hub 2508 on T102, founded Bakers that turn, retained the Hub on
T104 and founded it on T106. Builder 7536646 harvested the only Rice
on 2436 on T109. The city put an Aerodrome there on T129. Bakers
finished on T215 and the pair never operated. This was one of five
last-deposit losses with a matching harvest across the game.

**What happened when the city placed its next district?** For the 23
planned Quarters, RHAI5 reported 22 at the city's population limit
immediately after placement. Four had no later recorded slot placement.
Tenayuca replaced its original Quarter on the same plot. Of the 18
remaining decisions, Madrid placed another Quarter in the same pass.
The other 17 had at least one intervening Lite review.

| Last completed city review before the next Workshop placement | Decisions |
|---|---:|
| Customer site cue | 3 |
| Tried to encode a site and missed | 3 |
| Neither a site cue nor a logged search miss | 11 |

Kawa chose the indicated Hub. Cempoala chose an Aerodrome over a Holy
Site. Haddington favoured a second Quarter over a Hub serving a neighbouring
city's Bakers. The most frequent winners were Industrial Zones (4),
Campuses (3) and other Quarters (3). Check host eligibility, remaining
land and ordinary yields before raising the premium again. A larger
premium alone reaches only the three decisions with a live customer cue.

Of the 11 silent reviews, four still named a customer in the planning
city. Bjarkoy, Palenque and Huexotla had a supplier job available.
Kristiansand had working supply. Follow the actual landholder separately.
Qasr Ibrim already had a Hub completed on T64. It proposed Bakers 1783
on T80 and placed it on T87. **Napata** took up the matching Hub 1856
on T88, renewed it through T113 and placed a Hub at 1861 that turn.
RHAI5 credited that site with +9 for leaving space for Big Ben. The
same-city slot count misses this cross-city opportunity. Check the two
Hub scores in the Texcoco T100–125 replay on the same opening.

The [slot audit](../../tools/native_ai/late_placement/lite_workshop_slots.py)
in `lite_exchange_results.py` joins capacity-bearing K243 entries to
observed foundations by owner, plot, type and date. It follows the city
ID and uses log order for same-turn decisions. The counts cover local
site offers. Standing SQL adjacency and player-wide interest can also
apply independently. The six cues above count offers at any point in
the original plan, including those superseded before the next placement.

**Retiring a displaced plan.** Cempoala's T200 Holy Site offer depended
on the Sheep at 1379. The last deposit disappeared by T203, RHAI5 placed
the Aerodrome on T206 and Lite next reviewed the city on T207. Across
this seed six Workshop customer plans still referenced a Quarter at
the loss of its last Base. The next review came 2–11 turns later.
The standalone game had three such plans, with waits of 1–4 turns.
An adjacent city's construction can also displace a site without
triggering a callback in the planning city.

After the `exchange12` pin, the normal city rotation checks ownership,
the mapped Base and the two saved district plots before choosing cities
to review. Empty footprints and the intended districts are both valid.
On displacement the city joins the existing urgent queue. The regular
review can adopt a second supplier or find a new pair. Cities without a
plan need one property read, and the limit stays at two reviews per
player per turn. The offline checks cover harvest, conquest, another
district and a Wonder. Measure the live delay again on the next pin.

Kawa changed hands around the start of this sequence. Player 1 placed
a Holy Site on 2435 on T85. The T100 checkpoint did not yet expose
Kawa under player 5. The city appears under player 5 in the original
T101 production log. Both the fixed-owner search and a name search
across the living majors stopped at load. The original T101 ownership
event identifies City Center 2509. The [revised observer](../../tools/native_ai/late_placement/lite_supplier_watch.lua)
follows that physical city across owners and records Rice 2436 even if
the city is temporarily missing. In the latter case the observer writes
−1 for the missing city and player. The replay requires the city from
T101 and player 5 from T102, after the transfer. Use the actual owner's
job offers and reservations when interpreting the replay.

Reproduce with `lite_exchange_results.read(arm)['layout_handoffs']`.
This counts planning attempts. Plot 1011 appears twice. A neighboring
city picking up the same sites independently starts a separate plan.
Across **all** plan origins, six pairs eventually operated for 155
turns, including exchanges first identified after a district existed.
Use `lightweight_results.read_arm` for the whole-game cohort counts.

### Two standalone plans survived both foundations

The standalone comparison on 101226097 uses the same opening
`2fc9d929360c`, with 249 common Service readings from T2 through T250.
The early placements in Teotihuacan and Atzcapotzalco show why the
planner needs to remember two tiles across city reviews.

| Measure | lifecycle1 | exchange15 |
|---|---:|---:|
| Storekeeper | 1,207 | 1,215 |
| Innkeeper | 24 | 290 |
| Sacristan | 291 | 302 |
| Tailors Stage 4 | 20 | 0 |
| All other Services | 0 | 0 |
| Total / excluding Storekeeper | 1,542 / 335 | 1,807 / 592 |
| Active chains at T250 | 9 | 14 |
| Quarter foundations / initially supplied | 36 / 28 | 38 / 29 |
| First losses of last Base | 8 | 8 |
| Interruptions / resumptions | 8 / 0 | 8 / 3 |
| Popup-free seconds, mean / maximum over 196 common intervals | 6.98 / 21.7 | 7.02 / 21.6 |
| Mean by 50-turn interval | 2.26, 4.62, 6.89, 9.71, 11.49 | 2.16, 4.54, 6.73, 10.45, 11.28 |
| AI cities / population at T250 | 53 / 581 | 48 / 540 |
| Production / net Gold / food surplus at T250 | 1,719 / 219 / 195 | 1,627 / 548 / 122 |

Of 16 two-empty-site plans where the Quarter landed first, ten
retained the original pair and six issued a matching customer clue.
Two completed both exact foundations during the plan.

* Teotihuacan identified Bakers 2491 and Hub 2490 on T60. They
  landed T61 and T78. Innkeeper operated T107–250 for 144 turns.
* Atzcapotzalco identified Tailors 1955 and Holy Site 1880 on T183.
  They landed T184 and T212. Sacristan operated T234–250 for 17 turns.

Following those 16 physical Quarters even after revisions, six gained
a completed customer of the intended type and five delivered 311
Service turns. This includes Valencia, where the Holy Site landed on
975 instead of 974. The two exact continuous plans above are part of
that total. The first Innkeeper anywhere in the game advanced from
T179 to T94.

Expansion deserves a second map. Across the five AI seats, Settler
queue cost crossings fell from 49 to 43. Norway alone went from 11
to four and bought a Settler with Faith on T70. Nidaros spent T45
finishing Tailors instead of a Settler. The Settler completed on T49.
Norway had three cities on T150 against six in the reference. The
other four players combined had 29 cities at T150 in both runs.
Check the other two seeds before changing the opening priority.

Use `standalone-lite/101226097/exchange15-vs-best.json` and
`lite_exchange_results.py` on `lite-standalone-exchange15-t250`. Count
Settler spending from `City_BuildQueue.csv` when progress reached cost,
using unambiguous owner names from `AI_CityBuild.csv` and excluding
the observer. Purchases appear separately.

### Standalone exchange2 on the same map seed

The standalone arms shared the 101226097 opening, Small Continents,
Online, T2–250. All 249 Service readings resolved in each game.

| Metric | lifecycle1 | exchange2 |
|---|---:|---:|
| Storekeeper | 1,207 | 1,023 |
| Innkeeper | 24 | 202 |
| Dockmaster | 0 | 13 |
| Sacristan | 291 | 353 |
| Stage Manager | 20 | 0 |
| All other Services | 0 | 0 |
| Total / outside Storekeeper | 1,542 / 335 | 1,591 / 568 |
| Service turns from another founder | 289 | 69 |
| Links ever active / active at T250 | 17 / 9 | 20 / 9 |
| Observed outages / same link resumed | 8 / 0 | 13 / 2 |
| Foundations / with owned Base | 36 / 28 | 40 / 29 |
| Last Base deposit loss events | 11 | 16 |
| AI cities / population at T250 | 53 / 581 | 55 / 624 |
| AI Production / net Gold per turn at T250 | 1,719 / 219 | 1,739 / 658 |
| Mean / maximum seconds, 196 common popup-free turns | 6.92 / 21.68 | 7.21 / 23.57 |

Most of the gain came late. Links established by T150 earned 1,387
and 1,206 turns respectively. Links starting later earned 155 and 385.
The new version earned 1,522 turns from its owners' own foundations
against 1,253 previously, including Quarters returned to the founder.

Of 93 two-empty-site plans, 13 landed the Quarter first. Six continued
the same plan, three signalled the customer and none got both foundations
during that plan. Across all starting states six exact pairs supplied
404 Service turns (353 Sacristan, 51 Innkeeper). Two early Holy Sites
already existed when the planner identified Tailors sites on 2805 and
2490. Both landed. Retain the ability to build around an existing host
when improving plans for two empty sites.

### When two industries compete for the same slot

`lite_exchange_results.competing_quarter_cues` follows a review with
another positive Quarter offer to the next observed foundation in that
city before the plan ends or the city reviews again. A new review renews
or replaces the offer. Count exact type and plot on either side.

| 101226097, exchange2 | Competing reviews | Planned site | Other Quarter's site | Elsewhere |
|---|---:|---:|---:|---:|
| Workshop, waiting for customer | 97 | 2 | 8 | 13 |
| Workshop, waiting for Quarter | 20 | 0 | 4 | 2 |
| Standalone, waiting for customer | 93 | 1 | 3 | 22 |
| Standalone, waiting for Quarter | 2 | 1 | 0 | 0 |

At Meroë T20 the preferred Tailors site and competing Bakers each
received +12. Bakers won T22. The controller trial
`lite_anchor_priority.py` freezes `exchange2priority` from `exchange2`.
When a selected Quarter already has working supply and a Service host,
test reducing a tied single-Base rival to +6 by removing one positive
clue. Keep all deductions. Spare mapped operating or current-production
buyers, including the Granary, and preserve competing sites with their
own non-Center Service host or multiple Base. Compare the T25 openings
using `CSC_TEST_ANCHOR_PRIORITY` and the actual Workshop K243 placements.

In the T25 replay `exchange2priorityQ`, Meroë was training a Settler
on T20. Removing the river clue reduced the Bakers signal from +12
to +6. Workshop's T22 score fell from 100.5 to 64.5, exactly six
points for each unit removed. It chose Bakers 2447 both times.
Keep the competing offer until a different investment proves useful.

Sedeinga is a useful counterexample. Its T77 Bakers offer had +18,
three Base and a river. The competing Tailors on 1929 landed later on
T121. Its actual Holy Site was in Qasr Ibrim on 1854. Sedeinga's own
Temple belonged to another site. Tailors completed T153, the city
selected Textile Workshop T165 and submitted a Tailor bid of 10,569 on
T170 while choosing Mont St. Michel. Investigate building timing there.

### When a customer site is hard to describe

Of the six continued plans without a matching customer clue, four
reached the actual search for the intended site. It missed 11 times
on those four tiles (2410, 754, 536 and 1605). Two plans have no
such search recorded. The same game had 56 search misses across 18
distinct player, city, district and plot combinations. Of these, 21
were repeat attempts at the Hub on 1823.

`exchange9` keeps the normal single and three-clue paths. After both
miss, the same private terrain and feature rules can combine up to
three additions and three deductions. Require exactly one point on
the target and zero everywhere else. Try two against two first using
the table already in memory. Up to 30 unique vectors give at most
4,526 subsets. Remember up to 64 failed signatures so identical
geometry and the same target skip the larger lookup next time.

Offline, running the pinned Lua against the recorded 16-site Dumbarton
Holy Site surveys (41226091 T79–83) recovered tile 1362 on all five
turns. Each used six terms and 1,351 subsets. The short search in
`exchange8` stopped after 211 subsets and missed all five. Both missed
the Ayr Hub at 1417 on 101226097 T83, 86 and 87. The last identical
miss needed only 154 subsets instead of 834.

On the standalone 101226097 T75–95 save, the longer search reduced
failed searches from 47 to 36. Of 21 plans for a customer beside an
existing Quarter, 8 received a site clue with `exchange9plot`, up from
6 with `exchange8plot`. The two additions were a five-term Commercial
Hub clue at 2001 on T83 and a six-term Entertainment Complex clue at
2749 on T91. Both remained open at T95. Each replay recorded one
exact customer foundation and two alternative adjacent foundations.
Ayr still had no Hub.

### Reading a competing city's current order

The first `exchange2priority` test left both offers at +12 in Meroë.
No reduction was published. On T20 the city's production log shows a
Settler. The UI helper `GetEconomyCityNumber(...,'currentBuilding')`
returns nil for a unit. The original experiment treated nil as unknown
and preserved the full alternative. The `exchange2priorityQ` diagnostic
reads the active type through the gameplay queue instead. Keep a working
or queued Granary protected, allow a known unit order through the check,
and record the type and the resulting change separately.

### When two proposals consume the same land

On Workshop 101226097, `exchange2` issued both of Madrid's Quarter
clues on T15 and T16. Tailors at 2162 relied on Sheep 2161. Bakers
targeted 2161 itself. RHAI5 recorded both foundations on T16, with
the second replacing a Pasture and Sheep. Tailors had zero Base at
the first foundation observation. The ordinary protection for an
existing Quarter could only see this after the damage was done.

`exchange10` checks proposals against the city's selected layout before
publishing any of them. A customer waiting for capacity also retains its
footprint when no active pair outranks it. Each proposal already has a
survey of Base and Specialty inputs. Check both directions, including
whether building the preferred pair would strand the second proposal.
Two Quarters can still share a deposit. With two working copies the
planner may spend one. Withdraw the entire conflicting clue, including
its deductions, and omit it from the building and supplier review.
The native engine may still choose that site.

The Madrid replay compared `exchange2` with `exchange2safe` (only the
above arbitration backported) from opening `5e55e82d5221`, using
`--opening-end 25` in `rhai5_workshop_controls.py`. The intervention
withdrew the competing Bakers clue on T15 and T16. In both runs
RHAI5 founded both Quarters on T16, with Tailors first at 2162.

| Madrid | exchange2 | exchange2safe |
|---|---|---|
| Bakers site and Workshop score | 2161, 84 | 2160, 25 |
| Removed by Bakers (K240) | Sheep and Pasture | Unimproved Cattle |
| Tailors working Base at foundation | 0 | 1 |
| Bakers raw Base at foundation | 2 | 1 |
| T25 census, Quarters with any Base | 0 of 2 | 1 of 2 |

On T20 both control Cattle and the treatment's remaining Cattle at 2235
disappeared without a district taking the plots. The protected Sheep
still supplied Tailors at T25. All four foundations remained unfinished.
Keep the conflict check and measure the remaining first-work delay.

### How the planner follows a layout

```mermaid
flowchart TD
    facts[CSC gameplay definitions + observed map] --> review[Review a due city]
    saved[Saved city plan] --> review
    review --> q[Find a Quarter beside an existing or feasible customer]
    review --> c[Find a customer for a founded Quarter]
    q --> terrain[Preview customers on closely ranked Quarter layouts]
    terrain --> choice[Compare both orders]
    c --> choice
    choice -->|No foundation to follow| opening[Compare customers beside shortlisted Quarter sites]
    opening --> cues
    choice --> cues[Check clue spill and competing sites]
    cues --> saved
    cues --> native[Native placement and RHAI5 where active]
    native --> found[Actual foundation]
    found --> review
    found --> paired[Check actual neighbors and working suppliers]
    paired --> steps[Find legal building steps in each owning city]
    previous[Saved building pair] --> steps
    steps --> previous
    steps --> offers[Forecast up to two local buildings]
    offers --> orders[Native construction or purchase]
    orders --> review
    orders --> service[Observe operating Services]
```

In `CSC_AI_Lite.lua`, `beginExchange` reads the owner, seller city,
district types, plots, supplier and first turn from city properties.
It recomputes value and eligibility. A working Base, the right stage's
operating or queued producer, redundancy and ordinary customer adjacency
help rank alternatives. Stage 4 also needs Specialty. `selectExchange`
compares a new Quarter beside an operating buyer with a new customer
beside an existing Quarter before either proposal writes a placement
property. Both get 40 local points for working supply and 24 for the
ready counterpart. The two-point continuity preference breaks ties.
It is smaller than one ordinary yield point (four local points).

The signed solver handles focused customer proposals, including those
that need only a single clue. It can use up to three additional private adjacency points for
a ready exchange within the combined four-point allowance. It checks
rivals and suppliers before publishing. The same city avoids promoting
a second Quarter on that customer's plot. A new mapped foundation
wakes its city and relevant neighbors for the next budgeted pass.
`finishExchange` saves the next link or retires it. If the solver finds
a viable alternative, the saved host and plot follow the published hint.
City properties
carry the identity through reload and supplier replacement. Each review
rechecks the live map, including the actual position of a new district.

**Before either district exists.** In the standalone 101226097 replay
from turn 75 to 95, `exchange1` had five distinct openings. All five
received the intended Quarter cue. None received a matching customer cue.
Of 15 plans beside founded sellers, three received a matching customer cue
and three saw a customer placed on a different adjacent tile.

On the same save, `exchange2` gave all ten openings a Quarter cue
and still gave none a matching customer cue. For 21 plans beside
founded Quarters, six got the intended customer cue, one saw the
exact placement and two saw another adjacent placement. All three
versions, including `openslot1`, earned 67 Storekeeper turns and
no other Service turns during T76–95. Ayr never founded a Hub.

**Comparing layouts before committing to a Quarter tile.** Until
`exchange7`, the first legal customer footprint earned 16 local points.
Lite compared the actual yields of those future districts only after
choosing a Quarter target. Two sites with space for a Holy Site could
therefore tie even when only one left the Holy Site near mountains.

In `exchange8`, an alternative within 12 points of the leader can
trigger a comparison. The planner checks the city's own open, deposit-free
neighbors for unlocked Stage 2 and 3 Service hosts using the player's
district variants. Only the strongest future option on each layout
earns credit. Each ordinary yield adds four local ranking points, up to
12. The first additional Base contributes 16 and working supply contributes
24. The early credit orders Quarter options and the signed search still
checks the actual sites and competing tiles.

The city shares up to 24 extra native adjacency previews across industries
per review, equivalent to four six-tile rings for a single host type.
When the budget runs out during an industry comparison, that industry
keeps its previous ranking. The later customer pass can reuse the previews.
No new recurring event or persistent cache is needed.

For comparison, 23 of 34 standalone `lifecycle1` Tailors foundations
on the exact suggested site came from reviews with at least two eligible
Base sites. The figures were 44 of 64 on Workshop `closeTrade` and 42
of 65 on Workshop `lifecycle1`. That is the pool to examine for better
layouts. Only a subset will have close scores and rival customer sites.
Reproduce with `vocabulary_outcomes.read`, filtering foundations by
district, `plot == target` and `supplied_sites >= 2`.

Compare `exchange7` and `exchange8` from T75 to T95 on standalone
101226097 and Workshop 81226097. In trace builds, `CSC_LITE_OPENING_RANK`
records turn, player, city, Quarter index, original and revised leader,
host, host plot, ordinary yield and new preview count. Check the subsequent
published target and the actual foundation separately. A
`CSC_LITE_OPENING_LIMIT` entry records a discarded comparison.
The [exchange reader](../../tools/native_ai/late_placement/lite_exchange_results.py)
reports these counts in `opening_shortlist`. It credits a foundation
only when the last completed review in that city changed the leader
and published a matching cue that survived arbitration. A later
unchanged review ends that attribution.

The corrected standalone `exchange8plot` replay compared 41 shortlists.
The leader changed 16 times and 10 changes survived to a published
Quarter clue. None of those changed leaders became a foundation before
the next review. The extra cost was 133 ordinary yield previews, at
most nine per city per turn. Check the longer placement record before
raising the preview budget.

The corrected Workshop comparison on 81226097 made three shortlist
comparisons for seven additional ordinary previews, at most five in one
city review. On T92 Stirling changed its Tailors cue from 2935 to 2716
for a Holy Site at 2641 with one extra ordinary yield. Both arms logged
the same 61 distinct K243 placements through T95 and 45 Storekeeper
turns. Neither recorded a different foundation on the revised clue.
Keep this as a low-cost tie-breaker while measuring full games.

**With RHAI5 on 81226097.** Loading the same T125 `closeTrade` save
with each pinned version gave the following totals across AI players
over all 20 turns from T126 through T145.

| Version | Storekeeper | Innkeeper | Sacristan | Total |
| --- | ---: | ---: | ---: | ---: |
| openslot1 | 140 | 80 | 9 | 229 |
| exchange1 | 146 | 80 | 11 | 237 |
| exchange2 | 152 | 84 | 11 | 247 |

Each exchange version recorded 27 stretches of plans awaiting a
customer. Matching cues rose from 16 to 17. Both saw two exact
placements and one alternate adjacent placement. The Service gain
therefore came alongside the same count of successful placements.
Use complete games to judge the size and durability of the gain.

The ten extra turns in `exchange2` relative to `exchange1` came from
three producer cities. Abu Simbel's Bakery operated from T140 instead
of T142. Two adjacent recipients gained two Innkeeper turns each.
El-Kurru and Forres gained four and two Storekeeper turns respectively
when their Water Mills came online at T142 and T144. The earlier arm
still lacked both at T145. Tracing how the buildings arrived changes
the interpretation of that ten-turn gain.

| City | What changed between the two runs | Extra Service turns |
| --- | --- | ---: |
| Abu Simbel | Both submitted the Bakery at 5,214 on T138. Its contract purchase moved from T141 to T139. | 4 |
| Forres | Both submitted the Water Mill at 7,377 on T142. Only the second bought it by the endpoint, on T143. | 2 |
| El-Kurru | Both completed Bakers on T139. One chose a University. The other chose a Water Mill through Default Specialization at 2,433.1 on T139, before the T140 forecast. | 4 |

Use `lite_exchange_results.py <first delivery> --compare-buildings <second delivery>`
on the two sibling replay folders. The reader matches a purchase via
the player's submitted building contract. The first UI forecast can
precede the first sample in which that building is legal. The comparison
keeps legal previews, direct selections, production, purchases and actual
operation separate. The queue opens on completion, sometimes before
the next Lite review.

**Preparing the next building during construction.** The
[matched trial](../../tools/native_ai/late_placement/lite_construction_forecast.py)
reloaded Workshop 81226097 at T125 and ran through T145. Both arms
identified the same two finishing Quarters with working inputs and
operating buyers. Only the trial arm activated the ordinary +48 private
building forecast while the Quarter was in production.

| First choice on completion | Zero | +48 | Storekeeper through T145 |
|---|---|---|---|
| Forres, T138 | Factory 9,427.8 | Water Mill 9,927.2, then Factory T139 | 2 → 6 turns |
| El-Kurru, T139 | Water Mill 2,433.1 | Water Mill 9,379.2 | 4 → 4 turns |

Both choices came through Default Specialization. El-Kurru's T139
preview showed +48. Forres still showed zero in the earlier UI sample.
Forres began operating on T140 instead of T144. Total Service turns
in the window rose from 247 to 251, all four from that link.

After the `exchange12` pin both Lite profiles check the active queue in
the existing turn pass. Only an unfinished Quarter under construction
gets a six-neighbour check. A matching Stage 2 trade can borrow one
unused building slot until the next pass. It stays active across the
completion callback. Regular building offers have priority and can
take over the same forecast at closing grade. The two-slot limit and
standalone behaviour still need verification in full games.

**Integrated replay on the same T125 save.** The `exchange14Late`
control omitted the construction check. `exchange14` used the ordinary
planner, including its limit of two offers. Forres received the only
advance offer, on T138 for Bakers 3086 and its Granary partner at 3085.
Nine other recorded first choices following district completion agreed.

| Forres, district 2687012 | Ordinary review | Prepare during construction |
|---|---|---|
| First choice on T138 | Factory 9,427.8 | Water Mill 9,927.2 |
| Turns spent building the Mill | T142 | T139 |
| Turns spent building the Factory | T139–141 | T140–142 |
| First Coal Power Plant work | T143 | T143 |
| Storekeeper on the original pair | T143–145 | T140–145 |

This changed the order of two investments. Both were complete on T142.
Service turns rose **239 → 242** across the replay. All three additional
turns came from the same link between districts 2687012 and 1966106.
The earlier diagnostic gained four because its control began a turn
later. The UI still read zero on T138. Use the actual selection and
queue records to check this transition. See `integrated-first-order.json`
and the two `delivery-exchange14*` folders in the archived T125–145 pair.

**Carrying the plan into construction.** The `exchange6` candidate
keeps the physical producer and customer plots separately from the next
district plan. The saved plot pair breaks ties only after the city's
current buildings, real partners, supply and legal steps qualify again.
An alternative foundation can establish a different valid exchange.
An empty review retires the saved building intent. The City Center
properties survive reload and use the existing owner check.

The shared SQL reads one level of customer prerequisites into
`CSC_AI_LiteBuyerSteps`. It includes replacements in the same district
family. A Shrine can now prepare a Temple. Only an actual transaction
can qualify the pair. A functioning side may start preparing beside a
foundation. Two working districts can advance together even when the
buyer needs its parent first. The ordinary forecast is +48 private
units. A building that would close a trade gets +144. A shared seller
can outrank a comparable single-customer project. Its forecast stays
at the same amount. New parent rows carry no global building preference.

### Preparing a prerequisite beside a working customer

The `exchange19` candidate extends the construction offer to a working
Stage 3 Service customer. For example, a Temple beside a supplied
Tailors foundation needs the Tailor, which needs the Textile Workshop.
While the city is building Tailors, Lite can offer that Workshop using
the same spare +48 forecast slot as an early Mill. A direct Stage 2
exchange takes priority. The prerequisite must belong to this Quarter,
be unlocked and pass the existing site checks. After district completion
the ordinary building review decides which step is legal.

The pending comparison uses the Workshop `lifecycle1` T100 save on
81226097 (`b435219500da`). In the original game Barcelona had working
Cotton at 2504, Tailors under development at 2578 and a Temple at 2651.
The city finished Tailors on T107 and chose the Statue of Zeus. It
started the Textile Workshop on T115 and the Tailor on T119. Replay
T100–125 with `exchange18` and `exchange19`, watching trades and parents.
Check the offer during construction, the first selection after completion
and the first active Sacristan turn. The two pins differ only in Lua.
Offline tests cover supply, unlocks, alternative parents, order of
iteration and priority. The replay is still pending.

### Selecting a supplied building replay

The first Bilbao replay on 81226097 used the Workshop `closeTrade`
T150 save (`b4bc05644d03`). By then [Valencia's Hub had replaced the
shared Flax](lite-supplier-lifecycle.md#when-a-builder-and-a-district-claim-the-same-input).
Neither Quarter in Bilbao had a Base. The Shrine was already under
construction. Both `exchange5` and `exchange6plot` moved on to Settler,
Harbor, Trader and Nuclear Submarine and earned the same 278 Service
turns through T170 (121 Storekeeper, 137 Innkeeper, 20 Sacristan).
Sedeinga gained a Textile Workshop forecast on T168, with no submission
before the endpoint.

Use the **Workshop lifecycle1** T150 save (`0ffc2344fd5b`) for the
supplied comparison through T175. Both Tailors (2735 and 2883) have
working Flax beside Holy Site 2809. The Temple and producers are missing.
Verify that starting state from the census, then run the same pins with
`--test-delivery --watch-trades --watch-parents`. The UI reader derives
prerequisites independently. `CSC_LITE_BUILDING_PLAN` records the selected
forecasts. Follow the Shrine, Temple and producer offers through native
evaluation, work or purchase and completion in both cities.

### Can Workshop score the saved pair directly?

Yes. The [controller experiment](../../tools/native_ai/late_placement/lite_exchange_cooperation.lua)
gave an existing owned site the missing score up to four private
adjacency units, capped at 24 Workshop points. It checked the opposite
district and supplier in the live plan. It ran inside the replay only.
Both arms used `exchange2` and the same Workshop 81226097 save from
T125 to T145. Each saw the same six eligible comparisons. The neutral
arm ran the checks with a zero budget.

The [comparison reader](../../tools/native_ai/late_placement/lite_cooperation_results.py)
reproduces these six matches with `--budget 24`. It keeps each observed
pass with its K243 placements, including a second slot used in that pass.
Use the final placement record for the score. Workshop can adjust a site
after TileScore for lost improvements, a held slot or another city's land.

| City and turn | Planned site | Added points | Actual foundation at zero | Actual foundation with credit |
| --- | --- | ---: | --- | --- |
| Edinburgh 127 | Hub 2418 | 14.4 | Hub 2418 | Hub 2418 |
| Roxburgh 130 | Holy Site 2643 | 18 | Campus 2940 | Campus 2940 |
| A Coruña 131 | Hub 2425 | 0 | Hub 2425 | Hub 2425 |
| Napata 137 | Holy Site 1536 | 6 | Industrial Zone 1536 | Holy Site 1536 |
| El-Kurru 137 | Entertainment Complex 1381 | 18 | Water Park 1085 | Entertainment Complex 1381 |
| Buhen 137 | Bakers 1686 | 0 | Bakers 1686 | Bakers 1686 |

**Next sensitivity test.** On 101226097, Tenochtitlan completed Tailors
2933 on T88 with working supply. Lite gave Harbor 2860 two private points
from Floodplains Plains. Theater Square won on T94 and Industrial Zone on
T97. Check the original T75 save through T100 for the actual Harbor
comparison. If the standing and dynamic yield sum to three, the remaining
point is worth 7.2 Workshop points at the Harbor multiplier. The controller
caps the test credit at 12 and stops at four private units. Skip the
second replay if no missed comparison has room for credit. Test a new
native encoding only if the comparison warrants the additional work.

Napata's Holy Site already had the best raw site score, 55.8 against
43.4. The Industrial Zone's type preference was 18 against 2. Both
would remove the same Farm for 9.5 points, so the Holy Site lost
48.3 to 51.9. Six more site points reversed that comparison, 54.3 to
51.9. El-Kurru's new site won 43.1 to 40.7. Neither changed foundation
received Production through T144, the last queue tick before return.
The neutral arm earned 247 Service turns and the treatment 239. The
entire difference was two Innkeepers in Abu Simbel opening four turns
later. A direct integration demonstrated placement leverage. It would
still need production follow-through to justify adoption.

**Independent native experiment.** At T134 Nuri had an operating Textile
Workshop and could start a Tailor. Napata's preferred Holy Site beside
it received +1 standing and two +1 dynamic points. `exchange7` lets
Workshop Lite use an existing +3 single hint when a unique descriptor
identifies that footprint, it remains competitive, and standing credit
leaves enough room. A supplied operating, queued or immediately eligible
seller with an operating mapped prerequisite qualifies. Stronger sites,
revealed deposits and ambiguous frontier clues retain their checks. No
Workshop source change or callback ships.

### Napata chose the Holy Site with ordinary Lite guidance

The T125–145 replay on 81226097 isolated the same change on `exchange2`
as `exchange2cue`. Only the Lite Lua differed. Both started from
`8c3953f4dd99`. Nuri's Tailors 1610 had one Cotton, pillaged at load.
Napata's review first offered +1 on T128. By T134 its review recorded
working supply on 1684 and kept the same Holy Site plan at 1536.

| Observed decision | exchange2 | exchange2cue |
|---|---|---|
| Dynamic part at T134 | +2, Grassland and Grassland Hills | +3, Grassland alone |
| RHAI5 T137 K243 | Industrial Zone, 51.9 | Holy Site, 54.3 |
| Actual foundation | Plot 1536 | Plot 1536 |
| Civ T139 contract 4269 | Industrial Zone, 24,096 | Holy Site, 32,751 |
| T137–144 Production | Hermitage | Hermitage |

The extra point reproduced the scoring callback's result in Napata.
K240 recorded removal of the same resource-free Farm in both runs.
Both placements spared Nuri's sole Cotton. El-Kurru still chose the Water Park.
Across the replay the exact planned customer foundations increased from
two to three. Each arm earned 152 Storekeeper, 84 Innkeeper and 11
Sacristan turns. Retain the cue. Check when the city can start the
district and whether the two cities complete their respective buildings.

**Testing an earlier customer cue.**
`exchange3` builds on `continuity1`. When there is no founded partner
to follow, it compares local Stage 2 and 3 customers beside the selected
Quarter sites. The first legal footprint still establishes room to grow.
The city checks actual ordinary adjacency before selecting a customer
to guide. It needs a working Base or a feasible supplier job. A customer
can receive one private point here. The city spends its existing single
pattern search, including the stronger-site and supplier checks. A failed
search rotates to another qualified alternative on the next review.
There is no new player-wide production preference for a speculative site.
The offline fixture covers a better second footprint, an equal-yield retry
and persistence as the Quarter becomes a foundation.

`exchange4` also tests a hold between opening and foundation. The
customer clue clears when capacity is unavailable. The city still
checks the saved buyer tile against the current owner's land, supplier
and district rules before keeping the plan. A retry can choose a
different buyer for the selected Quarter. This keeps the seller aligned
with the earlier production preference. Competing Quarter proposals on
the chosen customer site yield before publication.

On standalone 101226097 (T75 save `bac6521192f7`), `continuity1`
issued no matching customer clue in ten two-site plans. `exchange4`
issued three in six plans. At T95 one was open, one had been revised,
and Teotihuacan had built Bakers on the desired Hub plot. Both runs
earned 67 Storekeeper turns. Ayr's Hub plot 1417 went to an Aqueduct,
submitted on T85 and selected on T87.

Teotihuacan illustrates why a review after a request can be misleading.
The original T71 clue favored Bakers at 2490. The game submitted
contract 1157 on T73. Lite switched to 2491 on T74. The T75 save
preserved that pending contract. On T77 `exchange4` proposed Bakers
2491 and Hub 2490. The game chose 1157 on T78 and laid Bakers on
2490. The old clue matched the placement. In a short replay, check
the parent CSV for requests that predate the checkpoint.

**Supplier continuity experiment.** `continuity1` extends the last-input
guard from `exchange2` across a temporary production hold. Each review
reconstructs the previously guarded district types from the city's saved
modifier slots. A held type must still be legal for that player, threaten
a working input and have another owned site. Renew only a clue that
deducts six private units once on each matching critical tile and leaves
every other legal site untouched. Prefer protecting more dependent
Quarters, then more deposits, then the stable clue name. The extra path
does no ordinary yield queries. Replacing a lost input, losing ownership
or discovering a conflicting alternative can retire the guard.
Wonder placement follows a separate native path.

The test trace records `CSC_LITE_EXCHANGE` for layouts, missing Quarters
and missing customers. Compare with the published clue, actual foundation
and later Service samples separately. A temporary slot hold can leave a
plan saved with no active clue. The first version focuses on ordinary
district customers. Wonders and City Centers keep their existing paths.
Several cities can still value the same producer. Cross-city arbitration
and the effects of losing a contested footprint need live evaluation.

The earlier `exchange1` pin could retain a site when a rival improved by
one Gold. The solver would then reject the saved site. A second publisher
could also bypass the plan. The Lua regression now exercises the modifier
properties through a tie, an improved rival and a customer foundation.

### Measuring follow-through

The controller's supplier observer also records ordinary district additions
and completions in `CSC_QUARTER_WATCH_OTHER_DISTRICT`. The two district IDs
in a live Service link can therefore be mapped to the planned plots in
either district order. Run `lite_exchange_results.py <arm> --details` for
the first competing district, exact or alternate location, and elapsed
turns until a choice. One continuous attempt to place the same missing side
counts once across reviews. A completed step can lead to a second attempt
on the other side. Exact Service totals count each resolved physical link
only once per turn, even if both attempts named it. Use the existing full
game report for total output including alternative locations. Older logs
without ordinary district records cannot establish this exact conversion.
Use matched popup-free clocks for speed comparisons. In archived games
the Lua timer advanced in whole seconds despite its microsecond label.

## AI Full — how customer SQL and Lua combine

The following sections describe the archived CE planner. See the
[shipping decision and retained findings](full-archive.md).

Customer scoring retains native site value, including the SQL private-yield
signal, and adds Lua's signed ordinary-economic site differential through the
fresh-result hook. Native preferences/building aggregation and competition then
continue. Customer scoring is not the managed whole-bid overwrite used for
Quarters. The private yield is excluded from central-model ordinary income.

SQL currently adds1 private yield per adjacent mapped Quarter, with a25% native
yield-weight bias; these are not25 utility points. This coarse signal has no
Base-material gate. Customer-first Lua preparation is material-aware (Harbor/
Tailors16–24 utility, shared cap32, preserves best ordinary adjacency). Existing
Quarters also receive signed customer economic residuals. These mechanisms can
reinforce or counteract each other, but do not retain a joint customer commitment
after Quarter foundation. The current regression records their overlap and
physical follow-through before further calibration.

**16 November economic-definition migration:** ordinary fixed, local, Stage3/4
and directional material transactions have gameplay-owned headers, payout legs
and checked native consumer bindings. Processors generate metadata, payout and
gate arguments; gameplay and AI share declared quantities, yields and gates.
The source-to-native path and diagram are in the
[migration report](../research/mods/csc-population-transaction-catalogue-20261116.md).
Population gameplay matches the QAed source in288 offline worlds and67 live
cities. Fixed/native material graphs match the QAed baseline. A bounded live pass
processes22 actual chain sites;30 lifecycle observations qualify material
damage/recovery and shared protection. The pure joint ledger now shares customer
investments/queues and pools population targets before rounding. Ordinary staffing
reads native citizen-yield definitions and actual assignments; the mature smoke
observes28 workers and30 ordinary streams.17 November adds shared native route
definitions and one route-network pass after shared scheduling, with city-level
amenity pooling. The affected-customer world now builds and prices real candidate
footprints (8/8 sampled native quotes). Routine signed customer differences
now retain ordinary type-level value, while new Quarters use the same marginal
world model. Mature bounded-work qualification passes; fresh full-game delivery
and outcomes are next. Explicit recurring-interval quotes preserve the native weights while
correcting the time-zero origin. [Customer worlds and pricing](../research/mods/csc-customer-world-pricing-20261117.md).
[Route implementation](../research/mods/csc-joint-route-economy-20261117.md).
[Contract](../integrations/csc-economic-contract.md).

```mermaid
flowchart LR
    DECL["Gameplay transactions<br/>fixed / population / directional materials"]
    TAG["Gameplay resource and partner tags"]
    GEN["SQL projections<br/>native effects / gates / input hosts"]
    LIVE["Live facts<br/>owners, buildings, plots, workers"]
    MODEL["Central economic ledger<br/>actual legs, recipients, timing, rounding"]
    Q["Quarter bid adapter"]
    P["Material protection adapter"]
    D["Material development adapter<br/>exact jobs, Builder capacity, prerequisites"]
    C["Signed customer residual<br/>same-city/type reference"]
    R["Observed routes<br/>actual endpoints and paid counters"]
    T["Joint scheduling then route network<br/>pooled amenity counterfactuals"]
    W["Shared before/after candidate worlds<br/>Quarter/customer, suppliers, queues"]
    PRICE["Native interval quotes<br/>yield weights / city happiness / discount"]
    N["Native comparisons<br/>selection and execution"]
    DECL --> GEN
    TAG --> GEN
    GEN --> LIVE
    DECL --> MODEL
    LIVE --> MODEL
    MODEL --> Q --> N
    MODEL --> P --> N
    LIVE --> D --> N
    GEN --> R
    R --> T
    MODEL --> T
    LIVE --> W
    MODEL --> W
    T --> W
    W --> PRICE
    PRICE --> C --> N
    PRICE --> Q
    PRICE --> D
```

**16 November Dockmaster adjustment:** Tailors +1 may bid beside a completed
owned Harbor. The shared facts carry the Harbor plot to initial/final/grace
admission; real income stays unchanged and the minimum preference/weak cap apply.
Harbor-first material preference becomes16–24 per supplier city/type, total32,
while the best ordinary-adjacency gate stays strict. Broader prospective Service
value is roadmap14.3.95 economy/Lua tests pass; no new live run.
[Details](../research/mods/csc-ai-dockmaster-siting-20261116.md).

**Native valuation/calibration,15 November:** the economic ledger now receives
native site-cost residuals and actual horizon/discount; stock item-specific
construction estimates feed readiness. An adapter maps missing-building income
to native-style investment weights without changing physical transaction amounts.
Smooth control-district references, timing-aware spatial preferences and quality
caps govern the final bid. New Quarter proposals honour the shared supplier
protection map. Eight exact native wins/eight foundations occur in Online50;
the mature200 zero-turn inspection checks weak/strong price separation.
[Mechanisms, diagram, code scope and results](../research/mods/csc-ai-native-valuation-20261115.md).

**15 November temporal coherence:** complete valuation now consumes only named
supply-protection losses from the early planner. A separate plain-record
continuity module remembers native-confirmed choices, persists bounded primitive
state, and supplies the selected footprint-cost baseline plus one-turn owned
data grace. It never holds the whole bid above current economics or constructs
anything. [Design and tests](../research/mods/csc-ai-coherent-investment-20261115.md).

**Current spatial revision,15 November:** the shared facts snapshot now exposes
concrete customer footprints and native terrain adjacency. The decision adapter
compares compatible single/pair layouts and adds bounded planning preferences
beside the economic ledger. Future customers remain absent from income/current
adjacency. One cross-quarter offer pass checks current legality, capacity and
footprint conflicts. No settlement changes or additional DLL API.
[Policy, tests and run protocol](../research/mods/csc-ai-spatial-layout-20261115.md).

**Current policy, 14 November:** +2 minimum / +3 preferred adjacency for both
families. Base supply, current customer footprints and positive economics remain
required; native capacity and competition remain authoritative. The +3/+4
thresholds in the dated results below describe those earlier test packages.

**Latest correction:** capacity is observed at publication, while native CanZone
controls admission. A global publication can precede per-player growth in the same
turn. Full/unknown allocation therefore no longer erases worthwhile future bids.
The paired short replay verifies earlier positive delivery and exact native values;
it does not improve construction in that window. A subsequent normal250 restores
the earlier ungated result: seven guided foundations and57 exact native winner
values, with byte-identical city-build logs and matching core censuses. This is
reproduction, not a new outcome beyond that earlier trial.
[Timing evidence](../research/mods/csc-ai-capacity-timing-20261113.md)
· [Full-game results](../research/mods/csc-ai-timing-correction-250-20261113.md).

The target is one shared account of a Quarter economy, with adapters that offer
its value at the decisions Civ actually makes. Civ retains legality, competition,
production, purchases and execution. We do not order a city to build a chain.

This implements the architecture agreed on 6 November (commit `057d4c55`). The
13 November revision covers **Problems 1.1–1.8 and 2.1–2.2**. It replaces the
Quarter's forecast at the late district-value boundary, rather than trying to
reconstruct and subtract each of Civ's modifier-interpreter mistakes.

**Preceding delivery revision, 13 November:** corrected source passes 243 native checks and
25 economy tests, with Astra review and controlled delivery qualification.
The normal Online game to turn 250 run completes: 57 exact new-site comparisons; all seven
AI-founded Quarters have Base and actual +3 or better at turn 250. Held Quarters drop
26 to 9 (two weak captures), with two operating Bakers Stage 2 chains and no
Tailors Stage 2 chain. This verifies placement selectivity in one world, not
all follow-through, building, Builder or Service capabilities.
[Full outcome and limitations](../research/mods/csc-ai-quality-placement-250-20261113.md),
[implementation and corrected assumptions](../research/mods/csc-ai-managed-placement-20261113.md).

**Admission is a separate boundary.** A valuable future Quarter site can win a
district nomination while the city has no population-limited district slot.
Native validation then rejects the request before city logging or production
competition. The first capacity adapter deferred full/unknown scopes, but a paired
phase replay confirms growth after publication left a stale negative bid during
newly available capacity. The corrected adapter retains future economic bids and
records readiness without treating it as permission to construct. UI counters
cross-check population/live inventory; extra-allowance freshness remains partially
observed. Existing construction/repair stays separate.
[Capacity trial](../research/mods/csc-ai-capacity-placement-20261113.md).
[Captured cases and limits](../research/mods/csc-ai-quarter-request-admission-20261113.md).

## From the world to a decision

```mermaid
flowchart TD
    DB["Loaded CSC rules<br/>materials, buildings, customers, adjacency"]
    LIVE["Live game facts<br/>ownership, districts, buildings, research,<br/>production, workers and purchase quotes"]
    FACTS["One player / publication snapshot<br/>EconomyFacts + shared supply reader<br/>current facts; bounded preparation estimates"]
    MODEL["Central Quarter economy<br/>EconomyModel<br/>eligible investment plans and transaction ledger"]
    PRICE["CE read-only pricing<br/>native context, site costs and yield discounting<br/>Q8 utility; unavailable is not zero"]
    SITE["Quarter bid adapter<br/>economic value + future-income investment weight<br/>timing-aware spatial preference + quality cap"]
    CAP["Current capacity facts<br/>UI used/allowed + live inventory<br/>readiness annotation; native admission remains final"]
    PROTECT["Material-protection adapter<br/>economic loss + structural safeguards<br/>last Base / Specialty and working supply"]
    PLAN["Planning adapters<br/>legal targets, frontier quotes,<br/>ownership completion and place/defer scopes"]
    SQL["Native customer-placement signal<br/>SQL private-yield adjacency<br/>one signal per mapped district–Quarter edge"]
    PACKET["Versioned CE packet<br/>bounded; refreshed each AI turn<br/>no duplicate early and complete bids"]
    CE["CE DLL / native decision boundaries<br/>refresh after aggregation and before consumers<br/>reprice retained new-Quarter requests<br/>supplier guards + ownership acknowledgement"]
    CIV["Civ compares and executes<br/>other districts, units and projects still compete<br/>native treasury, queues and worker allocation"]
    OBS["Evidence<br/>published → read / compared → selected / requested<br/>→ owned / built → actual economic benefit"]
    DB --> FACTS
    LIVE --> FACTS
    FACTS --> MODEL
    FACTS --> SPATIAL["Concrete future customer layouts<br/>native terrain quality, alternatives,<br/>distinct footprints and bounded material clumps"]
    SPATIAL --> SITE
    MODEL <--> PRICE
    MODEL --> SITE
    CE -. "bounded confirmed-choice journal" .-> INTENT["Persisted native intent<br/>selected footprint baseline,<br/>bounded lifetime and missing-input grace"]
    INTENT --> SITE
    FACTS --> CAP
    CAP --> SITE
    MODEL --> PROTECT
    FACTS --> PLAN
    DB --> SQL
    SQL --> REVERSE["Reverse generated partner graph<br/>customer → Quarter type → material classes"]
    REVERSE --> FIRST["Customer-first preparation<br/>concrete linear / triangular layouts<br/>one contribution per supplier city/type; total cap32"]
    FACTS --> FIRST
    CAP --> FIRST
    FIRST --> PACKET
    SITE --> PACKET
    PROTECT --> PACKET
    PLAN --> PACKET
    PACKET --> CE
    SQL --> CIV
    CE --> CIV
    CIV --> OBS
    OBS -. "next ordinary refresh" .-> FACTS
```

Read the central box as an economic ledger, not another controller. It records
who supplies whom, which buildings must exist, when a transaction could start,
who receives the yield, and whether it is tile income or city income. A decision
adapter asks a particular question of that ledger. A native system is preferable
where the game already exposes a suitable input, as with customer adjacency.

## Where the code lives

The active economic families are Bakers and Tailors. The shared pipeline is
reusable; the other six Quarters still need their gameplay/economic definitions
and acceptance data. All reusable CSC policy is in `Civ Supply Chains/Lua_UI/AI/`:

| Layer | Files and responsibility |
|---|---|
| UI read boundary | `Lua_UI/Adjacencies/CSC_AdjacencyUI.lua`: raw invoices, population-district allocation and UI-only cost/yield/research reads return scalars/plain records; the older exclusive-buyer screen stays separate. |
| Live facts | `CSC_AI_EconomyFacts.lua`: loaded definitions, completed customer footprints, actual buildings, research paths, construction estimates, supplier observations and per-publication caches. Capacity population/inventory is cross-checked against live claims. |
| Central rules | `CSC_AI_EconomyModel.lua`: transaction recipients, population rounding, exclusive producers, prerequisite and queue timing, bounded optional investment plans, recurring yields and marginal loss. No game writes. |
| Economic decisions | `CSC_AI_EconomyAdapters.lua`: native pricing, complete Quarter bids, weak-site policy and material-loss quotes. Managed types defer unquoted/unknown sites; unavailable economic capability retains the older policy explicitly. |
| Placement preparation | `CSC_AI_AdjacencyScan.lua`: adjacency, viable present/future footprints, quoted frontier options and poor-site/deferral facts. Future customer space can establish feasibility; it earns no speculative customer yield. |
| Existing chain decisions | `CSC_AI_QuarterPlacement.lua`: shared suppliers/chains, exclusions, material and building development, and repair. The economy reader prices exact material work from signed gameplay transactions and starts eligible jobs when the matching producer enters active construction. Separate adapters send a bounded value to the improvement selector, extra present value to an uncovered Builder production request, and delayed income to a prerequisite's native research comparison. All three offers renew from each live snapshot. |
| Publication | `CSC_AI_BakersGameplay.lua`: despite its historical name, coordinates Bakers and Tailors; refreshes and publishes one bounded packet, then reads receipts. |
| Transport | `CSC_AI_DistrictBridge.lua`: validates and publishes typed CE entries atomically. Complete Quarter bids are exclusive with the old early score adjustment for the same pair. |
| Native database input | `Data/CSC_Q_ALL_AI_Connectors.sql`: moderate private-yield adjacency for mapped customer districts, with replacement expansion and edge deduplication; also retains the existing modest Builder controls. |
| CE mechanism | Isolated CE feature branch `codex/quarter-value-delivery`: managed-type defaults, consumer refresh, retained-request repricing and native economic quotes. CSC rules do not belong in CE. No upstream PR is submitted. |

Material development compares the legal improvement or repair on the
original supplier plot. CSC refreshes that bid each turn from the current
buyer and supplier facts. Stock terrain analysis chooses a preferred
improvement type, then the city looks for a tile when its ordinary
improvement slot opens. A supplier can compete again at a later opening.
Its score follows the admitted job through the native tree and helps
price both existing-worker recruitment and an
ordinary Builder production request. The separate production offer
credits value already carried by that job. CSC's capacity estimate
matches nearby charged workers and imminent local queues to jobs.
The engine still owns recruitment, queue selection and legal orders.
Finishing is enabled by default when CE exposes the finishing-only
consumer. CSC publishes an exact repair offer when an operating buyer has
one mapped supplier and a charged Builder is on its pillaged tile.
Matched controls set `CSC_AI_TEST_LAST_SUPPLIER_FINISH=false` in their
test package. The CE consumer rechecks that
the native repair tree controls that Builder at the start of its normal
worker pass. Each assignment can move earlier once, with at most one
advance per player and turn. The native tree issues the repair and checks
its legality. Offers, reordered updates and observed repairs have separate
records.

Research offers price delayed transactions from exact missing prerequisites.
The current material qualification starts when the job is legal. The
outcome observer counts completed material changes independently of the
decision adapters.

The follow-up material valuation also prices a Service when an exact job
can restore it using the live buildings, unlocks and other suppliers.
Quarter and material decisions share the same gameplay-derived effects
and native price adapters. A separate ordinary material subtotal keeps
additional Builder charges from claiming the same activation twice.

The adjacent Builder, building, research and recovery problems remain distinct
roadmap capabilities. Keeping their working adapters does not mean the new
economic bid has solved those capabilities or priced every Service.

## Coverage of all ten sub-problems

| Problem | Model or shared fact | Decision path |
|---|---|---|
| **1.1 Materials** | Actual mapped Base/Specialty, viable improvements, working supply and tile staffing. | Quarter economic bid plus existing material-aware planning. |
| **1.2 Neighbors** | Completed mapped customer footprints and eligible future buildings; feasible future footprints remain preparation facts. | Quarter transaction ledger; no yield credited to an unbuilt customer district. City Lights mappings follow loaded rules; unsupported contracts fall back. |
| **1.3 Rivers** | Loaded river adjacency and one eligible local Mill; Wind terrain and Water river edges are alternatives. | Direct adjacency now and producer-terrain income only after its Mill. |
| **1.4 Adjacency** | Current materials, terrain and completed customers; alternative Mill geometry. | +2 minimum, +3 preferred. Latest spatial bands48/144/288/432/576 at+2/+3/+4/+5/+6+, plus bounded material/layout preferences. |
| **1.5 Tile purchase** | Native quoted footprint cost and credible supply; separate supplier-acquisition facts. | Frontier bid, native savings/payment, intended-city ownership acknowledgement and supplier purchase route. No subsidy or direct purchase is introduced. |
| **1.6 Follow-through** | Unlock estimates, native legal targets and population-limited capacity. | Native district comparison → request/tree → foundation → completion. Retained new-Quarter request values are repriced through the native tracked setter; reservations, queues and existing foundations/repairs remain native. |
| **1.7 Place or defer** | Whether a credible Base/customer path exists, with unknown distinguished from absent. | Negative managed default plus sparse positive offers. Nonpositive new investments are withheld during native placement selection; fresh facts can promote them next turn. |
| **1.8 Poor placement** | Missing Base, covering mapped materials, absent customer path and low realised adjacency. | Complete Quarter valuation, +2/no-Base gate and bounded profitable-site preferences; actual native choice and foundation quality qualify suppression. |
| **2.1 Customer placement** | Generated all-stage/tag partner graph reversed to Quarter material classes, native terrain adjacency and concrete future Quarter footprints, including triangles. | Native SQL beside built Quarters; customer-first preparation gives8–16 utility per supplier city/type, capped32 total, with exact distinct-Quarter matching, best ordinary adjacency and current customer eligibility. Quarter unlock/capacity can arrive later. City Center settlement and Wonder placement remain separate. |
| **2.2 Material protection** | Shared retained chains, last viable/working Base or Specialty, marginal lost transactions. | Existing district deductions and qualified native exclusion, Wonder and destructive-Builder guards. Economic quotes enrich rather than replace structural protection. |

This table is a code/ownership map, **not ten new completion claims**. For the
evidence and remaining native acceptance checks, read [current status](STATUS.md)
and the [numbered roadmap](roadmap.md).

## Timing, units and boundaries

The ordinary turn refresh creates one player snapshot. Static rules persist;
ownership, research, staffing, construction and quotes expire with the snapshot.
Raw invoices price all known frontier alternatives. Positive purchase guidance
still requires an unambiguous intended buyer; otherwise the complete bid is at
most zero. The CE ownership hook recognises an already-correct purchase and does
not choose Economic's buyer. Civ retains plans, reservations and execution; the managed request adapter refreshes the value of new-Quarter requests.

CE publishes a new version atomically and consumes entries when its native
decision runs. A packet is neither a reservation nor a construction command.

Recurring amounts are ordinary yield per turn. CE prices them in native **Q8
utility** (256 integer units per utility unit), using native yield weighting and
discounting. The initial model uses a 50-turn window and a 4.0 discount parameter;
these are explicit calibration assumptions. Purchase Gold is a fixed invoice,
not recurring upkeep. Production costs delay serial construction; they are not
also subtracted using an invented universal conversion.

Optional later construction must not reduce the best feasible Quarter plan.
Only one Mill is counted. Population payouts follow the gameplay registry and
receiving-city rounding. Improved but unworked material tiles feed a producer
without earning assumed citizen-worked tile payouts. The bid includes observed
worked-footprint income displaced by the new Quarter.

The ledger is deliberately incomplete: future specialists, trade-route changes,
Service-specific premiums and perfect empire-wide construction scheduling are
not priced. It supports the current unit-transfer contract and checks the loaded
leaf amounts; a changed unsupported contract is reported rather than guessed.
City Lights and other optional integrations require their own acceptance data.

For a managed Quarter type, unknown or omitted sites receive a negative default,
not an untouched native building premium. The adapter quotes revealed owned
and frontier radius-three potential without requiring a current BUILD menu
entry. Native eligibility, invalid sentinels and legality remain authoritative.
Sparse positive offers can be trimmed at capacity while retaining the defaults;
material protection keeps precedence. Missing economic capability is separately
logged and keeps the established non-economic path rather than claiming whole
valuation. Existing district foundations/repairs are outside new-investment
ownership, determined from the actual city district collection. Row+50 is
improvement presence; row+51 omits incomplete/pillaged districts. Neither
cached flag is an adequate exemption.

CE refreshes the matrix after aggregation and immediately before joint selection,
type-specific location selection and present-value reads. A reserved tile can be
priced: Civ still applies its reservation thresholds. GetBest can choose negative
scores, so nonpositive managed new investments are temporarily masked and every
byte restored afterwards. Location also respects critical supplier exclusions.

Native UnitRequestContract.Update keeps max(previous,current). An additional
post-update adapter rebases only managed new-Quarter requests through the native
tracked-value setter. Building/unit branches, invalid updates and existing
footprints remain native. Locationless requests use the native zero-floored
column maximum, with an existing-Quarter guard. This changes the offer, never
creates a request or cancels a reservation.

The preference estimates remain96/192/288/384 native utility for profitable
+3/+4/+5/+6+ alternatives, plus16 for both material classes. A +2 site is now
eligible without an adjacency premium. These preferences cannot make a
loss-making investment positive. Mill alternatives are ranked on the final
placement bid, so a profitable Wind+3 option can beat an earlier Water+2 option.
These bands need outcome calibration; they are not inferred exact vanilla prices.

Each native pass is bounded to37 rows and at most16 managed types per player.
No hook calls Lua. Counters distinguish delivery, masks, reserved-cell writes and
retained-request changes and report native processing time. Managed samples are
lossy/bounded (2048 per packet), separate from legacy write budgets and reserve
half the core journal for other evidence. Dropped samples are explicit; missing
samples must not be called absence of delivery. Performance and actual native
consumption remain live qualification requirements for this candidate.

## How we judge a change

Separate the layers of evidence: a ledger can be correct while an offer is never
consumed; a consumed offer can lose; a winning request can wait; a completed
building can still lack supplies or customers. Diagnostics and controlled tests
must identify the layer reached. Outcome games use only main CSC tuning, the
shared controller and pinned packages. Their results determine calibration and
remaining weaknesses; the diagram alone proves none of those outcomes.


### Initial runtime qualification

The fresh three-turn smoke (`csc-ai-economy-20261113/smoke03`) qualified native
pricing for all five AI cities and restored preferences/packages with exit0.
Both pricing and final interfaces reported ready. **No complete economic bid
was demonstrated:** Quarter readiness was unavailable, so established guidance
remained active. That result exposed the fact-binding gap; the next revision
adds explicit UI-only numeric reads and separates raw invoices from the
exclusive-buyer screen. The corrected 30-turn window demonstrates repeated
complete bids and native consumption; the final review revision repeats the
native acceptance in a fresh 3-turn smoke with 16 exact write/cache/comparison
receipts. [Full audit](../research/mods/csc-ai-central-economy-20261113.md).
Neither window establishes improved placement or Services.

### First long outcome test

The completed normal Online250 run confirms continued publication and native
consumption, but not the intended placement quality: 26 completed Quarters,
8 currently at +3 or better, 4 at +4 or better, one active Bakers Stage 2 chain
and no Tailors chain. Readiness and architecture coverage are not outcome
closure. The next diagnostic records foundation/completion geometry and the
actual native winning score, separating retained-plan timing from valuation
and later material loss. [Measurements and limitations](../research/mods/csc-ai-economy-250-20261113.md).
