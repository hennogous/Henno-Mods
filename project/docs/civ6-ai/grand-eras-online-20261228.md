# Grand Eras and Lite on Online speed, 28 December 2026

**Lite produced 6,285 Service turns across two maps, up from 108 with guidance off.** All seven original AI players established Services on each Lite map. Mean turn time rose from 9.01 to 13.19 seconds. Both Lite games averaged 13.19 seconds despite differences in how the economies developed.

**Grand Eras alone added 0.17 seconds per turn** in the separate vanilla comparison. The larger performance question is why the CSC games already took so long with guidance off. Measure recurring gameplay work and observer cost before cutting more Lite functionality.

## What ran

Six games through T250 on Standard Continents, Online speed, Prince, Gathering Storm, DX11. The game controller automated seat zero and counted the seven original AI players. Each game seed was its map seed plus one. The same eight leaders played throughout.

- Both CSC pairs ran build `8a806744` with JNR Grand Eras v31 (Workshop 2769967307). Stock disabled the AI connector and Lite guidance. Full and CE were absent. Both sides reloaded the same T1 save per seed after separate timed fresh starts. Stock played first on 261226151 and Lite first on 261226163.
- Two further games on 261226163 ran from fresh starts without CSC, first vanilla and then Grand Eras alone. Their full opening map signatures and all eight starts matched. The CSC pair had different map signatures and starts from the no-CSC games. CSC games also recorded extra placement and Service observations.
- All ten sessions closed and verified the original preferences and installation. The controller verified the six endpoint hashes. No interrupted games or missing Service readings.

The loaded database confirmed Merchant Leagues for the Bakery, Estates for the Tailor, Calendar for the Herbalist, Alchemy for the Apothecary and Printing for the Alchemist. It also confirmed six post-classical Dockmaster modifiers and the two-Textile-Workshop Spinning Wheel boost. Both Lite sessions on each map loaded nine distinct research topics, including all five checked Service gates.

## How much did Lite change each game?

Each cell gives stock followed by Lite. A Service turn counts each active producer–recipient link once per turn, sampled from T2 to T250.

| Metric | 261226151 | 261226163 |
|---|---:|---:|
| First Service turn | 167 / 81 | 233 / 77 |
| Service turns | 90 / 2,944 | 18 / 3,341 |
| Excluding Storekeeper | 0 / 1,568 | 0 / 1,768 |
| Distinct links ever active | 2 / 39 | 1 / 40 |
| Active at T250 | 1 / 21 | 1 / 29 |
| Mean turn, seconds | 8.40 / 13.19 | 9.63 / 13.19 |
| Mean T201–249 | 15.73 / 24.99 | 19.54 / 27.71 |
| Worst matched turn | 25.20 at T249 / 44.99 at T239 | 38.04 at T234 / 50.56 at T224 |
| Fresh load, seconds | 113.52 / 113.52 | 113.91 / 113.38 |
| T1 reload, seconds | 78.86 / 100.06 | 101.53 / 89.59 |

Seed 2 gained 3,323 Service turns for an extra 3.57 seconds per turn (+37%). Seed 1 gained 2,854 for 4.80 seconds (+57%). Late turns cost an extra 8.18 and 9.26 seconds respectively.

## Which chains lasted?

| Service | Stock turns, both maps | Lite 151 | Lite 163 | Lite links ever / active T250 |
|---|---:|---:|---:|---:|
| Storekeeper | 108 | 1,376 | 1,573 | 34 / 21 |
| Innkeeper | 0 | 620 | 467 | 19 / 12 |
| Dockmaster | 0 | 174 | 0 | 3 / 0 |
| Sacristan | 0 | 444 | 620 | 11 / 6 |
| Incense Bearer | 0 | 111 | 558 | 7 / 6 |
| Surgeon | 0 | 219 | 123 | 5 / 5 |
| All Stage 4 Services | 0 | 0 | 0 | 0 / 0 |

Lite earned 3,336 turns outside Storekeeper (53%). Of 79 links, 27 reached 100 cumulative active turns and 29 were inactive at T250. Eleven links resumed after an observed lapse, with 15 resumptions in total. Seed 1 accounted for five, seed 2 for ten. The histories show restored operation without identifying the cause of each return. Stock produced three links, two active at the end, with no resumptions.

## Placement and supply

| Both maps | Stock | Lite |
|---|---:|---:|
| Quarter foundations | 125 | 147 |
| Adjacent Base at foundation | 21 (17%) | 109 (74%) |
| Both material classes at foundation | 6 | 13 |
| Forecast adjacency of at least +4 including Mill | 2 | 14 |
| Lost last Base after starting supplied | 9 of 21 | 32 of 109 |
| Completed under founding player and district ID | 121 | 140 |
| Median completion delay, 151 / 163, turns | 7 / 4 | 3 / 4 |
| Completed Quarters held at T250 | 116 | 143 |
| Intact with working Base at T250 | 10 | 62 |
| Intact with both classes working at T250 | 2 | 6 |

Lite founded 18% more Quarters and placed five times as many beside Base. The remaining supply gap is substantial. Districts and Wonders accounted for 17 of Lite's 32 first losses of the last Base, including five Aqueducts and four Wonders. Four came from confirmed harvests, ten from other resource changes or removals and one from ownership change. Counts follow each foundation, so a shared deposit can affect several. Working supply requires an improved, unpillaged material. Captures can change endpoint holdings independently of original completions.

## Turn times and economy

Mean seconds use only turn-start intervals clear of observed popup windows and controller handoffs on both sides of each pair. The CSC comparisons share 192 intervals per map, the vanilla comparison 195. Loads measure menu request to a playable seat. The single fresh loads in the vanilla comparison are sensitive to launch order and cache state.

| Seconds | Vanilla | Grand Eras | CSC + Grand Eras stock | CSC + Grand Eras Lite |
|---|---:|---:|---:|---:|
| Fresh load, median | 123.75 | 102.53 | 113.71 | 113.45 |
| T1 reload, median | — | — | 90.20 | 94.83 |
| Mean turn | 4.27 | 4.44 | 9.01 | 13.19 |
| T2–50 | 2.23 | 2.20 | 2.68 | 3.44 |
| T51–100 | 3.11 | 3.03 | 4.90 | 6.74 |
| T101–150 | 4.05 | 4.00 | 8.16 | 11.65 |
| T151–200 | 5.03 | 5.29 | 11.84 | 18.02 |
| T201–249 | 7.00 | 7.77 | 17.63 | 26.35 |
| Worst | 11.96 at T239 | 10.78 at T244 | 38.04 at T234 | 50.56 at T224 |

Restricting all four configurations to the same 188 intervals on seed 2 gives **4.24, 4.42, 9.45 and 12.94 seconds** respectively. The gap between Grand Eras alone and CSC with guidance off deserves investigation even after aligning the turn sample. Different starts, gameplay, observers and empire development prevent assigning that difference to one subsystem.

| T250 AI totals | Cities | Population | Production | Gold less maintenance | Food surplus |
|---|---:|---:|---:|---:|---:|
| 163 vanilla | 74 | 810 | 2,477 | 1,406 | 353 |
| 163 Grand Eras | 77 | 808 | 2,999 | 1,944 | 512 |
| 163 CSC + Grand Eras stock | 69 | 728 | 2,738 | 1,519 | 317 |
| 163 CSC + Grand Eras Lite | 76 | 842 | 2,866 | 2,663 | 431 |
| 151 CSC + Grand Eras stock | 66 | 708 | 2,083 | 650 | 404 |
| 151 CSC + Grand Eras Lite | 73 | 868 | 2,519 | 1,742 | 556 |

All seven AI seats survived each run. Each Lite game finished with seven more cities than its control. Production rose by 21% on 151 and 5% on 163. In the single no-CSC pair, Grand Eras finished with similar population and 21% higher Production. More maps would be needed for balance conclusions.

## Evidence

Local evidence is in `Desktop/Codex/csc-ge-online-20261228`. Run `python -B paired_results.py --save` and `python -B no_csc_results.py` there to regenerate `matched-summary.json` and `no-csc-summary.json`. The [Standard-speed series](standard-lite-20261228.md) used a different build and speed.

| Game | T1 SHA-256 prefix | T250 SHA-256 prefix |
|---|---|---|
| 151 stock / Lite | 1d27373b1e9b | 8d7ea5f2d9d8 / 533c7f9297af |
| 163 stock / Lite | 007558d7a25f | 7e36f94a125e / c269a07bfdd0 |
| 163 vanilla | 4a697ecef00c | 2ab2b2e3f574 |
| 163 Grand Eras only | 04619b610544 | 3c4a0b393fd2 |

Other SHA-256 prefixes are DX11 `080928a2820d`, GameCore `4de40abf7c73`, stock manifest `ee746659f008`, Lite manifest `7cb6fd819b5d`, Lite SQL `972facf6a223` and Lua `49a06dd730f2`.
