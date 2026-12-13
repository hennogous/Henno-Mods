# First standalone Lite game with Apothecaries

12 December 2026. Small Continents, Online, map 121226117, game 121226118.
Five original AI players, four surviving at T250. The installed Apothecaries
build used CSC alone with the `exchange19` Lua and SQL. The standalone
profile registered all three Quarters. No CE, City Lights or RHAI5.

## What worked

The AI completed all 43 foundations. Across the 249 readings from T2
through T250, 18 owner-specific links delivered 1,621 Service turns.
Apothecaries accounted for 474, including 209 from Surgeons. One Norwegian
Quarter on plot 2009 ran Incense Bearer from T69 and Surgeon from T115,
both through T250. It contributed 318 turns of that total.

| Quarter | Built | Base at foundation | Working Base T250 | Service turns | Active T250 |
|---|---:|---:|---:|---:|---:|
| Bakers | 18 | 15 | 8 | 949 | 7 |
| Tailors | 14 | 11 | 6 | 198 | 1 |
| Apothecaries | 11 | 6 | 4 | 474 | 3 |

| Service | First turn | Turns | Active T250 |
|---|---:|---:|---:|
| Storekeeper | 68 | 821 | 6 |
| Incense Bearer | 69 | 265 | 1 |
| Surgeon | 115 | 209 | 2 |
| Sacristan | 109 | 198 | 1 |
| Innkeeper | 123 | 128 | 1 |

Dockmaster and all Stage 4 Services recorded zero. The observer counts
live benefit links once per producer, customer, owner, Service and turn.
On 1499 the Surgeon ran under Spain through T195 and Norway from T196.

## Why Apothecaries stalled

Five sites started without Base. All six that started with Base had
working supply at a census. On T232 the only Coffee plantations for
2076 and 2529 were pillaged and on T235 both deposits disappeared.
The Incense Bearer at 2076 ended on T231. All four sites retaining
Base had working improvements at T250. Nine Herbalists, eight Apothecaries
and three Alchemists were operational across the eleven Quarters.

There were just seven Tea and seven Coffee deposits among the eight
mapped Base types. No Apothecaries foundation touched Specialty.
On the opening map only two empty, passable land tiles outside natural
Wonders touched both classes, versus 25 for Bakers and 41 for Tailors.
They were 1010 (Coffee and Copper) and 1535 (Coffee and Iron). Neither
was within two tiles of an actual Apothecaries foundation. This map
screen ignores ownership, technology and district legality. Four of the
eleven Quarters ended beside Campuses, but no site could support a
Pharmacologist. The useful distinction here is scarce double-material
geometry versus five starts without even a Base.

## When the last working supplier went down

The [supply history reader](../../tools/native_ai/late_placement/lite_supply_history.py)
finds 23 interruptions to working Base supply. Sixteen involved pillage,
five left the resource without its improvement and two covered the tile
with a district. Eight coincided with an operating Service stopping.
The [Service history](../../tools/native_ai/late_placement/lightweight_results.py)
tracks the same owner, producer, customer and Service through T250.

| Supplier | Service | First inactive turn | Same link resumed |
|---|---|---:|---:|
| 1424 | Storekeeper | 104 | 121 |
| 1770 | Storekeeper | 166 | 167 |
| 1770 | Storekeeper | 168 | — |
| 2437 | Sacristan | 178 | 179 |
| 1989 | Storekeeper | 184 | — |
| 2437 | Sacristan | 213 | — |
| 757 | Storekeeper | 221 | — |
| 2075 | Incense Bearer | 232 | — |

For Bananas 1770 and Sheep 2437 the final Service interruption preceded
the observed disappearance of the deposit on T169 and T217 respectively.
For 2437 the Pasture was already pillaged on T213. A strategy that
protects only currently operating Services would miss the later harvest.

Of 32 foundations with Base, eight lost their last deposit to a recorded
harvest or district (25%). This is the pool of decisions to examine for
alternatives. Four other deposits disappeared without either receipt.
Twenty-five foundations with Base had 100 turns available on the game
clock. Four lost their last Base to a recorded decision within that
window (16%). Two changed owners before a loss could be observed.
Only five foundations started with Specialty, and all five kept it
through their observed ownership. Use the fixed gameplay build for
new comparisons. The original game predates the supplier return log.

### T150 replay of competing improvement jobs

13 December 2026. Both arms reloaded the same T150 save with the
policy fix. The [job experiment](../../tools/native_ai/late_placement/lite_job_edges.py)
removed the civic-gated +2 Farm edge for Bakers and Tailors while
leaving the ordinary +1 in place. The live database comparison found
exactly these two changes. Values below come from Build City Improvement
and its immediately following reservation on the named tile.

| Choice | Existing Lite | Without the extra Farm bonus |
|---|---:|---:|
| Atzcapotzalco Farm on Bananas 1770, T155 | 411 | 361 |
| Plantation on 1770, T156 | 206 | 206 |
| Tenayuca Farm on Sheep 2067, T154 | 187 | 86 |
| Tenayuca on 2067, T157 | Farm 439, harvested | Pasture 340, working T158 |
| Malinalco on Sheep 2437, T154 | Pasture 265 | Pasture 265 |
| Sheep 2437 by T172 | Harvested T163 | Working again T156, retained |
| All Service turns T151–172 | 254 | 251 |

Bananas had one completed Bakers nearby for the first Farm job.
Both Sheep plots touched a completed Bakers and Tailors. The same
rule that [protected Wheat from Broadway](lite-supplier-lifecycle.md#meroë-kept-three-services-when-broadway-lost)
also increased the value of replacing a different improvement. The
Farm value fell by 50 beside one Quarter and 101 beside two. These
are separate reservations, with the first values observed on different
turns. Treat them as examples of stacking, not a universal exchange rate.

In the matched control, Builders removed and rebuilt the Plantation
twice and it survived T172. With the extra Farm edge removed there
were three such interruptions. In the original continuous game the
Bananas were harvested on T168. Reloading T150 preserved the opening
Farm and Plantation reservations but changed the eventual harvest.
Use the matched comparison for job prices and fresh games for outcomes.

**Teayo.** Both arms reported Rice 1989 as the only legal Aqueduct
site at T150, before the original Commercial Hub foundation on T158.
The city already had fresh water, 16 population and 17 housing.
The original game had used sites 1915 for Bakers, 1991 for a Dam
and 2064 for an Industrial Zone by T126. Treat the later Aqueduct
as a competing city investment. There was no second legal site to
reward at T150.

### T200 replay of the threatened Pasture

The original continuous game harvested Sheep 2437 on T216 for a
Mine. Both replays from save `ee11722929b0` instead reserved a Farm
at 48 on T208 and T209. With the ordinary Lite rules, the Farm
reservation was 27 on T210, the Pasture disappeared on T211 and
a Pasture order at 283 restored supply on T212. The Sacristan at
Tailors 2436 worked 19 of the 20 observed turns.

Removing the three Specialty-only Mine bonuses left that plot open
to a Farm order at 395. Builder 5832719 harvested Sheep on T210.
The Farm was in place on T212. The same Sacristan delivered nine
turns. Across the map, the treatment gained eight Storekeeper turns
and lost ten Sacristan turns, moving from 246 to 244. Keep the Mine
signal. Target the wider risk of a Builder clearing a working or
repairable input for a different improvement.

## Run record

The 199 popup-free turns averaged 8.15 seconds, median 6.49, maximum
77.84. The final 50 averaged 13.66 seconds. These are whole turn times.
The four remaining AI players had 42 cities, 508 population, 1,620
Production, 639 net Gold and 186 Food surplus per turn in aggregate.

Shadow archive under `Desktop/Codex/csc-apothecaries-lite-121226117/121226117`.
Use `opening-map.json.gz` for geometry, and the `lite-standalone-apothecaries-t250`
folder for the Lua observations, censuses, measured clocks and endpoint.
Session closure, preferences, installed package and the native T250 save
hash were verified. This is a single map with no matched control.

## What took 77.84 seconds on turn 181?

World Congress granted a wildcard slot on T161 and removed it on T181.
In the original Firaxis `GameEffects.log`, the interval from detaching
`78804:GOVT_ADD_WILDCARD_SLOT` at 1811844.984 to the next Congress
modifier at 1811912.047 spans **67.063 seconds**. Civ removed the slot
player by player and reapplied policy cards. The final player finished
their normal turn at 21:42:54 and the next turn update began at 21:44:02
in `net_message_debug.log`. All controller popup checks returned without
dismissing anything.

Of 74,120 effect log lines in that interval, 73,897 reference CSC policy
adjacencies. Tailors accounted for 34,365, Apothecaries 32,769 and Bakers
6,763. Economic Union alone accounted for 30,424. All ten bit positions
from 1 through 512 appeared for the generated rules. There were 150
failed removal messages among those lines. No line contained `CSC_AI_`.

The first performance suspect is the shared gameplay policy attachment
in `Lua_UI/Adjacencies/CSC_AdjacencyModifiers.sql`, which applies across
a player's districts. The elapsed time covers the whole slot change,
including native policy work and logging. A matched comparison would
be needed to isolate the seconds attributable to CSC.

## Replaying the fix

13 December 2026. Replayed the T175 autosave `e64a13fc5e3a` through
T185 with the same Lite pin and the game controller. The
[new policy bindings](../integrations/csc-adjacencies.md) read the
ordinary customer return count directly on the receiving plot.

| Same T175 opening | T181 duration | Wildcard removal | CSC policy log lines |
|---|---:|---:|---:|
| Old bindings | 57.530 s | 46.911 s | 73,897 |
| Direct steps with save compatibility | 13.242 s | 3.520 s | 25,121 |
| Repeat, same files | 12.867 s | 3.813 s | 25,121 |

Use the replay control for timing. The original uninterrupted game took
77.84 seconds for the same turn. The two corrected runs saved 44–45 seconds
each against the replay control. Both reproduced the same 50 T181 policy
selections. All 1,224 paired rule and native yield readings through T184
matched, including those immediately after the wildcard expired. Norway
switched to Fascism on T184 in both corrected runs. Eight of the 150
T185 readings differed, all in Norwegian Holy Sites and Campuses.
Do not assume identical policy valuations or later game trajectories.

The original save contains active old effects. It still logged 150
failed removals during the switch, all on the old bindings. No new
direct step reported that failure. An earlier discarded trial removed
legacy definitions and loaded incorrect yields, including 3,069
Production on a Harbor. Keep the compatibility definitions even though
new cards no longer attach them.

After timing the second corrected run, the controller held the ordinary
Food return of Hub 1614 steady at one and varied the count read by
Economic Union through 0, 1, 2, 3, 4, 5, 6, 0. Native Food was
1, 2, 3, 4, 5, 6, 7, 1. Restoring count one restored two Food.
This was a disposable probe with no saved changes.

The [replay](../../tools/native_ai/late_placement/policy_expiry_replay.py)
expects the original installed package, the archived run directory and
its Lite pin. Supply a distinct variant name and pass the new adjacency
directory via `--replacement` for treatment. Only use `--probe` on this
fixture. The [comparison reader](../../tools/native_ai/late_placement/policy_expiry_results.py)
takes the two folders under `policy-expiry`. Use `control` against
`compatible` or `steps`. Exclude the discarded `direct` trial.
