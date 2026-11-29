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

## What to check on the new seeds

On the earlier three Online seeds, Lite founded 84 Quarters beside owned Base. The game recorded 30 losing their last Base deposit under the founding owner. District placement accounted for 17 first losses, including six Commercial Hubs. Eight followed a recorded harvest, two followed an ownership change and three had an unresolved resource removal. Seven of the affected producers had already operated a Service. Full lost the last Base on one of 67 initially supplied foundations. These counts show how often an initially good placement lost part of its chain during the observed game.

For Bakers at turn 200, Lite had 18 functioning Quarters with working Base and a mapped Stage 2 customer district. Eleven had both working buildings, five had only the producer and two had only the customer building. Full had 44 such sites, with both buildings at 31. Compare retention and building completion on the new seeds before choosing which part of that shortfall to address first. The Stage 4 comparison additionally requires working Specialty supply and checks the identity of a Wonder customer.

## Timing scope

The 600 responsive callback samples on the earlier three seeds took only two reported values from gameplay Lua’s `os.clock()`. Seeds 037, 041 and 053 recorded 14, 17 and 18 one-second changes respectively. All other samples read zero. Use those readings in aggregate. The stock UI clock (`Automation.GetTime()` on `Events.TurnBegin`) resolved fractional seconds and supplies the matched turn-time metric. It includes game simulation, the effects of changed AI choices and observers running inside the turn. Lite’s extra native-preview observer sampled the first five AI seats in the Large run. The separate Service observer follows all nine original AI seats.
