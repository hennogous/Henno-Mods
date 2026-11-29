# AI Lite benchmarks for the 80:20 target

AI Lite earned 52.4% of AI Full’s additional Service turns at 38.8% of its added turn time across three Small Continents openings on Online speed. The current target is 80% and 20%, respectively. [Earlier nine-game results](ai-lite-responsive-benchmark.md)

## Matched games

| Map seed | Game seed | Continents setup | Original AI seats | Endpoint |
|---|---|---|---:|---:|
| 291126073 | 291126074 | Large, Standard speed | 9 | 500 |
| 301126083 | 301126084 | Small, Online speed | 5 | 200 |

The Small seed and roster were recorded before map generation. Each trio runs stock AI, qualified responsive AI Lite, then AI Full. All three play CSC on Prince. Stock and Lite share the same opening save. Full loads CE and must reproduce the opening map signature, leaders and starting plots. The game controller verifies the loaded guidance in each game. The benchmark uses standalone CSC with its ordinary gameplay rules.

Count each active producer–customer Service link once per observed turn. Compare elapsed seconds on turns with a usable clock in every arm, excluding popups, controller handoffs and the interval across any reload. For each metric calculate Lite’s incremental share as `(Lite − stock) / (Full − stock)`. Keep each speed separate and report absolute differences when the denominator is small or negative.

## Large Standard progress

Stock reached turn 500 with 122 active Service turns. Lite resumed from its turn-175 autosave after the original host command session exited. Its original Service record ends at 175 and the restored observer starts at 176. An offline comparison through turn 250 counted 712 active Service turns for Lite and 37 for stock across 249 matched observations. Mean times were 7.52 and 6.65 seconds respectively on 199 matched popup-free turns. AI Full supplies the third value needed to assess the target.
