# Can stock Civ VI build working CSC supply chains?

**Yes. Dynamic city-specific adjacency and stock investment preferences increased ordinary Service activity on all three maps.** Across nine turn-200 games the lightweight candidate delivered 770 ordinary active chain-turns, against 206 with CSC guidance disabled and 2,332 with full CE. It captured **26.5% of CE's gain over stock**. Its strongest result was putting both Quarter families next to usable materials. Its largest loss came after placement, when a city covered or removed the Quarter's last Base deposit.

**Default recommendation.** Keep full planning on by default in single player when CE is available. The dynamic proxies are the leading candidate for players without CE. Keep the currently shipped lightweight rules as the release fallback until a head-to-head against that build and a check of mode isolation. The benchmark's stock arm disables the existing lightweight connectors too. Astra independently reached the same recommendation.

## Actual Service activity

Each cell gives **stock / dynamic proxies / full CE**. Each turn counts once for each operating producer–customer link. A single chain running for 50 turns contributes 50. The ordinary subtotal excludes Dockmaster and the three Wonder-hosted Services.

| Service | Continents 281126037 | Continents 281126041 | Continents 281126053 | All three |
|---|---:|---:|---:|---:|
| Storekeeper | 0 / 186 / 196 | 24 / 120 / 939 | 182 / 377 / 841 | 206 / 683 / 1,976 |
| Innkeeper | 0 / 0 / 0 | 0 / 25 / 91 | 0 / 0 / 226 | 0 / 25 / 317 |
| Sacristan | 0 / 0 / 0 | 0 / 0 / 39 | 0 / 62 / 0 | 0 / 62 / 39 |
| **Ordinary subtotal** | **0 / 186 / 196** | **24 / 145 / 1,069** | **182 / 439 / 1,067** | **206 / 770 / 2,332** |
| Dockmaster | 0 / 0 / 0 | 0 / 37 / 0 | 0 / 0 / 0 | 0 / 37 / 0 |
| **All Services** | **0 / 186 / 196** | **24 / 182 / 1,069** | **182 / 439 / 1,067** | **206 / 807 / 2,332** |

Groundskeeper, Ride Technician, Stage Manager, Ballet Dancer, Musical Actor and Opera Singer each recorded zero active turns in every game. Seed 037 nearly tied full CE for ordinary Service turns. Seeds 041 and 053 show CE's advantage in bringing multiple Bakers chains online earlier and sustaining them together.

## From placement to a working chain

| Across all three maps | Stock AI | Dynamic proxies | Full CE |
|---|---:|---:|---:|
| Bakers founded beside owned Base / founded | 12/35 | 38/46 | 57/58 |
| Tailors founded beside owned Base / founded | 5/34 | 33/35 | 10/10 |
| Foundations without owned Base | 52 | 10 | 1 |
| Completed Quarters at turn 200 | 66 | 76 | 68 |
| With a working Base improvement | 8 | 34 | 57 |
| With a completed adjacent mapped customer | 35 | 52 | 63 |
| With **both** a working Base and a completed customer | **5** | **23** | **53** |
| Working producer and customer building pairs, stages 2 / 3 / 4 | 10 / 1 / 1 | 17 / 6 / 5 | 35 / 12 / 1 |
| Builders completed in original AI city queues | 180 | 243 | 198 |
| Initially supplied Quarters observed losing their final Base deposit | 3/17 | 28/71 | 1/67 |
| Observed Service interruptions / resumptions | 3 / 0 | 8 / 3 | 8 / 5 |

Working means the mapped improvement or building exists and is operational. Building pairs can exist before the city has the material or unlock needed for a Service. The loss row counts each originally supplied Quarter once under its founding owner through turn 200. Of the 28 first losses with proxies, 17 had a district on the supplier tile, four matched a recorded harvest, six showed resource removal or replacement without a matching harvest record, and one changed owner. Across the games, seven of 258 separate pre-foundation plans with a sole Base deposit saw that deposit harvested.

**Quarter placement.** The AI used the exact suggested tile for 64 of 71 foundations made with an active recommendation. Six alternatives also had owned Base. On seed 037, one of those alternatives added a second Bananas and produced 37 Storekeeper turns. River works as one of several local clues alongside its real economic contribution. The earlier fixed-river trial encouraged a riverside Tailors without Base. The candidate keeps the frontier check and uses the ordinary score when no safe clue can distinguish a supplied site.

**Customer placement.** Across 47 distinct site suggestions, 39 had no later submission for that customer district in that city. Five had a later submission after the cue had changed. Three remained the latest recommendation at submission. Madrid built a Commercial Hub on a different tile with +2 real Gold from the river. Stavanger finished a Builder and an Amphitheater and left its proposed Hub out of the queue. Hamar built its Water Park on the exact suggested tile beside Bakers. Hamar had already proposed the district before receiving the site clue. Broadening the number of genuine customer investments would give site guidance more opportunities to matter.

**Does the extra customer clue reach Civ?** A zero-turn replay loaded the second lightweight endpoint and toggled the seven customer cues saved in seven cities. Across 50 legal owned sites, every intended tile gained exactly **one private adjacency** and all 43 alternatives held their previous value. Real Gold stayed constant on every tile. Re-enabling each cue restored all original previews. Five targets already received one private unit from other rules and reached two with the city cue. This directly verifies that the two layers add together. The seven cases covered six Commercial Hubs and one Entertainment Complex, including terrain, feature and improvement clues. [Saved-game diagnostic](../../tools/native_ai/late_placement/customer_gate_preview.py)

**Two Tailors examples.** On seed 041 the AI completed both district orders. El-Kurru placed Tailors first and delivered 13 Dockmaster turns before an Aqueduct covered its final Sheep. Napata built its Harbor first, then placed Tailors beside improved Cotton and delivered 24 Dockmaster turns. On seed 053 Nubia founded Tailors beside Cotton and a Holy Site, then sustained a Sacristan for the final 62 turns. The other common Services account for the primary benchmark independently of the coastal cases.

## Time per turn

Elapsed seconds on the same popup-free turn numbers in each arm. Each seed contributes 150, 150 or 152 matched observations respectively. The late average uses turns 151–200 in that matched sample. The pooled percentiles use individual turns across all three maps.

| All 452 matched turn numbers | Stock AI | Dynamic proxies | Full CE |
|---|---:|---:|---:|
| Mean | 4.19 | 4.87 | 6.04 |
| Median | 3.66 | 4.19 | 5.37 |
| 95th percentile | 9.31 | 11.12 | 14.41 |
| Maximum | 26.81 | 18.85 | 28.09 |
| Late mean | 7.20 | 8.42 | 10.78 |

| Map seed | Mean, stock / proxy / CE | Late mean, stock / proxy / CE |
|---|---:|---:|
| 281126037 | 4.00 / 4.19 / 4.92 | 6.48 / 6.97 / 8.20 |
| 281126041 | 4.14 / 5.40 / 6.56 | 6.84 / 9.45 / 11.31 |
| 281126053 | 4.43 / 5.02 / 6.63 | 8.24 / 8.76 / 12.70 |

Lightweight games averaged **0.68 seconds longer per turn** than stock, rising to **1.22 seconds** in the final 50 turns. Full CE added 1.85 seconds on average and 3.58 late. These are player-facing costs, including changes in the empires Civ has to simulate. On seed 041, for example, the proxy game ended with nine more AI cities than stock. The lightweight Lua timer had whole-second resolution on this build. The full CE publisher's own timer averaged 0.81, 1.34 and 1.21 seconds per turn on the three seeds.

## What ran and what to do next

The game controller ran three preselected Small Continents openings on Online speed, with the same roster and five original AI seats, standalone CSC and 199 shared Service observations per seed. The proxy package used stock Civ VI at runtime. Cities chose native adjacency clues from their visible geography. Separate stock preferences encouraged supply jobs, Builders and available producer or customer buildings when a chain could benefit. The CE arm used the normal full planner. The independently generated CE openings matched the stock openings' map signatures, starting locations and rosters.

The controller retained a turn-200 archive and a matching Load Game copy for all nine games. All nine pairs matched their recorded hashes, and every arm closed with verified settings restoration. On Shadow the receipts and saves are under `Desktop/Codex/csc-service-proxies-20261128/<seed>/<arm>/`. The nine games used the same frozen candidate. An additional correction withdraws the city penalty when visibility prevents an owned-site survey. All 2,517 Quarter reviews in the three proxy games completed that survey.

For the next improvement, protect the last Base deposit of a working or credible chain, starting with districts covering the tile. Use the 28 observed losses to choose a matched case. For customers, prioritize opportunities where the AI will actually invest in the district and the adjacent site is competitive on its own terms. Hamar is a useful successful reference, and Madrid is a reference for preserving better native sites.

[Implementation, Workshop patterns and matched decision traces](lightweight-guidance.md) · [Comparison calculation](../../tools/native_ai/late_placement/service_proxy_results.py) · [Numbered roadmap](roadmap.md)
