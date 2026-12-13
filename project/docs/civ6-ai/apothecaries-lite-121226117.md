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
