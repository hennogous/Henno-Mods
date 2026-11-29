# AI Lite responsive candidate on Continents

Three matched Online games, through turn 200. Stock played CSC with guidance disabled. AI Lite used stock city events, site clues, supplier protection and city building values. AI Full used the CE-assisted planner. The pre-growth trial runs separately.

## Service turns and cost

| Seed | Stock | AI Lite | AI Full | Halfway target | Extra Service turns earned | Extra turn time used | Halfway time target |
|---|---:|---:|---:|---:|---:|---:|---:|
| 037 | 0 | 271 | 196 | 98.0 | 138.3% | 25.7% | 4.44 s |
| 041 | 24 | 357 | 1,069 | 546.5 | 31.9% | 42.6% | 5.32 s |
| 053 | 182 | 691 | 1,067 | 624.5 | 57.5% | 39.9% | 5.59 s |
| Pooled | 206 | 1,319 | 2,332 | 1,269.0 | 52.4% | 38.8% | 5.12 s |

The percentage columns use the difference between AI Full and stock on the same seed. Pooled Service turns sum over the three games. Pooled turn time gives each matched interval equal weight.

The pooled candidate earned **52.4% of Full’s incremental Service turns for 38.8% of its added time**. The 80:20 stretch would require 1,906.8 Service turns at 4.57 seconds per turn. Its 1,302 turns excluding Dockmaster and Wonder hosts also cleared the 1,269 halfway target.

Compared with the preceding supplier-protection build, 037 gained 204 turns, 041 lost 66 and 053 gained 66. On 041 the four Storekeeper chains earned 17 more turns. Its previous 42 Innkeeper turns disappeared, and Dockmaster fell from 56 to 15 when an Aqueduct covered its Sheep. At turn 200 on that seed, 12 operating Bakers still had Base, seven also had an adjacent Stage 2 customer district, six had working Base and two had both buildings. The clearest remaining opportunities are retaining the last input and finishing the second building beside an existing partner.

Across the three games, 84 of 98 founded Quarters had an owned Base at foundation. Thirty of those 84 lost their final deposit under the founding owner, including seven that had already operated a Service. At the endpoint 28 completed Quarters had both a working Base and a mapped customer. [Examples and protection work](ai-lite-roadmap-review.md#where-chains-spent-their-time)

## Services by type

Each cell lists Stock / AI Lite / AI Full. A turn counts once per operating producer–customer pair.

| Service | 037 | 041 | 053 | Pooled |
|---|---:|---:|---:|---:|
| Storekeeper | 0 / 263 / 196 | 24 / 342 / 939 | 182 / 630 / 841 | 206 / 1235 / 1976 |
| Innkeeper | 0 / 6 / 0 | 0 / 0 / 91 | 0 / 38 / 226 | 0 / 44 / 317 |
| Groundskeeper | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Ride Technician | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Dockmaster | 0 / 2 / 0 | 0 / 15 / 0 | 0 / 0 / 0 | 0 / 17 / 0 |
| Sacristan | 0 / 0 / 0 | 0 / 0 / 39 | 0 / 23 / 0 | 0 / 23 / 39 |
| Stage Manager | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Ballet Dancer | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Musical Actor | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Opera Singer | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Excluding Dockmaster and Wonder-hosted Services | 0 / 269 / 196 | 24 / 342 / 1069 | 182 / 691 / 1067 | 206 / 1302 / 2332 |

## Popup-free turn times

Seconds per turn over the intervals available in all three variants on each seed. Late-game mean covers turns 151–200.

| Seed | Mode | Turns | Mean | Median | p95 | Max | Late-game mean |
|---|---|---:|---:|---:|---:|---:|---:|
| 037 | Stock | 148 | 4.00 | 3.60 | 8.70 | 13.10 | 6.44 |
| 037 | AI Lite | 148 | 4.23 | 3.63 | 9.23 | 11.65 | 7.26 |
| 037 | AI Full | 148 | 4.89 | 4.34 | 10.09 | 14.12 | 8.15 |
| 041 | Stock | 151 | 4.13 | 3.67 | 9.31 | 20.72 | 6.87 |
| 041 | AI Lite | 151 | 5.15 | 4.33 | 13.62 | 18.51 | 9.60 |
| 041 | AI Full | 151 | 6.51 | 5.90 | 14.75 | 19.38 | 11.18 |
| 053 | Stock | 152 | 4.46 | 3.68 | 10.49 | 26.81 | 8.18 |
| 053 | AI Lite | 152 | 5.36 | 4.69 | 12.59 | 24.30 | 9.61 |
| 053 | AI Full | 152 | 6.71 | 5.89 | 15.76 | 28.09 | 12.65 |
| Pooled | Stock | 451 | 4.20 | 3.67 | 9.31 | 26.81 | 7.19 |
| Pooled | AI Lite | 451 | 4.92 | 4.16 | 11.43 | 24.30 | 8.87 |
| Pooled | AI Full | 451 | 6.05 | 5.35 | 14.41 | 28.09 | 10.75 |

## Reproducing the comparison

The study is `csc-service-proxies-20261128`, with the candidate labelled `lite-responsive-trade-repeat-t200`. Each seed has its own shared opening, original AI seats, verified end save and settings restoration receipt.

| Seed | Inspectable AI Lite save | SHA-256 prefix |
|---|---|---|
| 281126037 | CSC_LIGHT_281126037_NATIVE_T200_1a99ec4da6ef | `630c3b669da9b035` |
| 281126041 | CSC_LIGHT_281126041_NATIVE_T200_bf765a851557 | `f4978db0d04bbb5c` |
| 281126053 | CSC_LIGHT_281126053_NATIVE_T200_f7e09f7b5062 | `ca751bf6c50c301f` |
