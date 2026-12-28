# Standalone Lite on Standard speed, 28 December 2026

Lite produced **23,239 active Service turns versus 1,253** with guidance off. All three maps improved. The largest difference was where the AI founded Quarters. It started with adjacent Base on 71% of sites under Lite and 17% under stock. It established 161 working links versus eight, while founding only 14% more Quarters.

The cost was **3.29 seconds per turn** on average. Late in the game that grew to 5.53 seconds, with a large spread between maps. These are whole turn waits including the economy and the passive observers. The shipping build had detailed logging off. This comparison cannot split that cost between the Lua review, Civ's native evaluation, the measurement tools and differences in how the empires developed.

## What ran

Standard Continents, Standard speed, Prince, eight fixed major seats, CSC alone, DX11. The controller automated seat zero and counted the seven original AI players. Each pair reloaded the same stock turn-one save after timing fresh starts in both configurations. The Standard series used the December 26 SDK build with Bakers, Tailors and Apothecaries. Full was absent from the package and CE was off. The control removed the AI connector and Lite actions. Grand Eras is a separate Online series.

| Map seed | Service turns stock / Lite | Active at T500 | Mean seconds | T401–499 seconds |
|---|---:|---:|---:|---:|
| 261226151 | 193 / 7,659 | 0 / 27 | 8.87 / 13.39 | 16.42 / 27.48 |
| 261226163 | 667 / 6,913 | 3 / 25 | 9.35 / 12.21 | 17.57 / 23.33 |
| 261226179 | 393 / 8,667 | 2 / 32 | 10.59 / 13.11 | 19.56 / 19.48 |

Game seeds were map seed plus one. The order of play was stock first, Lite first, stock first. The third Lite game lost the original observer during T388. The controller resumed the verified T375 save with the same 927-file package, retained the earlier readings through T375 and assigned the final return to surviving seat 7. The resumed game ran continuously after T376. Timing excludes T375 and T376. This changed how often the controller handed back control. The first two pairs alone averaged 9.11 versus 12.79 seconds, and 16.99 versus 25.42 seconds late.

## Building and sustaining supply chains

Each active producer–recipient Service link counts once per turn. Two links operating together earn two turns. All six histories have 499 complete readings from T2 through T500.

| Service | Stock turns | Lite turns | Lite links ever / active T500 |
|---|---:|---:|---:|
| Storekeeper | 1,251 | 10,837 | 71 / 32 |
| Innkeeper | 2 | 4,043 | 37 / 17 |
| Groundskeeper | 0 | 104 | 2 / 1 |
| Dockmaster | 0 | 261 | 2 / 1 |
| Sacristan | 0 | 3,795 | 20 / 11 |
| Incense Bearer | 0 | 2,098 | 14 / 10 |
| Surgeon | 0 | 2,101 | 15 / 13 |
| All other Services | 0 | 0 | 0 / 0 |

Lite earned 12,402 turns outside Storekeeper, including 4,199 from Apothecaries. Of 161 links, 97 operated for at least 100 cumulative turns. There were 51 resumptions across 39 links after at least one inactive turn. Stock reached 100 turns on six of eight links and recorded no resumptions. These histories show restoration of operation without identifying the action responsible for every return.

| Placement and supply | Stock | Lite |
|---|---:|---:|
| AI foundations | 206 | 235 |
| With adjacent Base at foundation | 34 | 167 |
| With both material classes | 1 | 12 |
| Lost last Base after starting with one or more | 16 of 34 | 50 of 167 |
| Completed under founding player and district ID | 197 | 227 |
| Median completion delay by map in turns | 13.5 / 12 / 13 | 8 / 7 / 8 |
| Completed Quarters held at T500 | 187 | 246 |
| Intact with an improved, unpillaged Base at T500 | 13 | 103 |
| Intact with both classes working at T500 | 0 | 5 |

Ownership changes make endpoint holdings different from tracked completions. Among Lite's 50 first last-Base losses, districts and Wonders accounted for 30, confirmed harvests for 11, other changed or removed resources for eight, and one still had the resource without its improvement. Counts are per affected foundation. A shared deposit may support more than one. The clearest remaining gaps are protecting these suppliers and reaching Specialty production. Only 104 turns came from Stage 4.

## Performance and economy

| Time in seconds | Stock | Lite |
|---|---:|---:|
| Median fresh load | 123.25 | 124.86 |
| Median T1 reload | 89.38 | 111.22 |
| Mean across 1,175 matched intervals | 9.61 | 12.90 |
| Worst matched interval | 44.67 at T489 | 65.58 at T288 |
| Through T100 | 2.85 | 3.63 |
| T101–200 | 5.55 | 7.17 |
| T201–300 | 8.73 | 12.18 |
| T301–400 | 13.19 | 18.30 |
| T401–499 | 17.86 | 23.40 |

Loads run from the menu request to a playable seat. The extra T375 reload took 217.36 seconds and is separate. Turn waits use the intersection of clean turn-start intervals per pair, excluding observed popup windows, five-turn handoffs and the recovery boundary.

| T500 totals across three games | Stock | Lite |
|---|---:|---:|
| Surviving AI seats | 19 | 20 |
| Cities | 237 | 263 |
| Population | 2,460 | 3,099 |
| Production per turn | 9,316 | 12,010 |
| Gold yield less maintenance | 3,566 | 6,808 |
| Food surplus | 1,048 | 1,514 |

Population and Production were higher with Lite on every map. The largest population gap was 650 versus 1,056 on 261226151. The smallest was 881 versus 925 on 261226163, where Lite held six fewer cities. These totals include the consequences of conquest, survival and different investment decisions.

## Verification

The controller verified all six archived endpoint hashes and restoration receipts. The third stock opening required a post-exit check when a separate art export left an unregistered temporary file. All 927 pinned files matched. The recovery kept that file untouched.

| Seed | T1 SHA-256 prefix | T500 stock | T500 Lite |
|---|---|---|---|
| 261226151 | 37de1acd588b | 4ff891f56778 | e2858fa5c960 |
| 261226163 | 5052f377a116 | cc9558c85320 | 20c7398d5148 |
| 261226179 | 0a4d72984f74 | ead09335854a | 2e15ab74c63c |

Local evidence lives in `Desktop/Codex/csc-standalone-standard-20261226`. Run `python -B paired_results.py --save` there to regenerate `matched-summary.json`. The two raw segments for 261226179 are in `lite` and `lite-resumed`. SHA-256 prefixes are DX11 `080928a2820d`, GameCore `4de40abf7c73`, Lite manifest `1877f9882f3f`, stock manifest `227285751f42`, Lite Lua `49a06dd730f2`, connector SQL `8831ae25096a` and Lite SQL `972facf6a223`.
