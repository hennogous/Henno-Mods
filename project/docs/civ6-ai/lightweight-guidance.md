# Workshop AI guidance without CE

**[Read the nine-game comparison](lightweight-service-benchmark.md)** for the current default recommendation, outcomes for each Service and turn time. The experiments below record how the candidate evolved.

CSC offers one setup option, **Advanced CSC AI planning**. In a single-player game with compatible CE, its default runs the economic planner alongside Civ's normal AI. Turning it off skips the planner. A game without CE uses the stock AI controls below. Ordinary gameplay adjacencies, transaction payouts and Service requirements use their existing definitions in every mode.

| Decision | Input used by the lightweight candidate |
| --- | --- |
| Place a mapped customer next to a Quarter, in either build order | One private adjacency yield per neighboring partner. The SQL derives both directions from building transactions, sales and provider tags, including district replacements. City settlement and generic Wonder tiles are excluded. |
| Place a Quarter near undeveloped Base materials | Count nearby resource classes that cover a substantial share of the Quarter's gameplay-defined Base catalogue. On standalone CSC each neighboring bonus resource gives Bakers two private units and Tailors one. A modded catalogue can qualify a different class or change its strength. |
| Place a Quarter near working material infrastructure | One private adjacency yield for selected neighboring improvement families. At least one Base must use the improvement. The family qualifies when a third of its mapped resource types are Base or half are Base and Spec together. An improvement which can occupy ordinary terrain or features requires two neighbors. In the standalone catalogue Bakers sees Farms (two), Pastures and Plantations. Tailors sees Pastures. |
| Recruit a Builder | A +10 preference in the stock unit-request list when a mod has not already supplied that Builder row. Civ selects the job, recruiting city, unit and route. |

The material cue deliberately uses an observable feature of the map. A Pasture can hold Cattle, Sheep or Horses. Bakers and Tailors each benefit from one of those resources. A Cotton Plantation can feed Tailors but the family also covers thirteen other resources, so a lone Plantation gives Tailors no private adjacency in the standalone catalogue. The outcome measure counts the actual resource and working improvement.

How good is “any bonus resource” on the actual maps? Counting individual **land** bonus deposits in the turn-one surveys gives Bakers 103/169 and 93/149 matches on the two seeds, or **62% combined**. Tailors matches 50/169 and 38/149, or **28%**. Flax counts for both Quarters. Another 263 bonus deposits were in water and none supplied either Quarter. Cotton supplies Tailors through a different resource class. This helps explain why the broad cue is more informative for a Bakers site, particularly when comparing sites along the coast.

For a possible Dockmaster, we also counted clearable land sites with at least one adjacent empty, featureless, non-lake Coast tile. Of the 358 such sites beside a bonus resource, 103 touched a Tailors Base. Requiring the bonus resource to be on land retained 102 of those 103 sites and reduced the shortlist to 265. Of the 93 coastal sites signalled only by a water bonus, just one had a Tailors Base. These opening-map counts describe terrain potential before city borders and district capacity. They identify a promising filter for a future Tailors trial.

The shipping connector action runs at 800011, after optional material removals, City Lights registrations and CSC's supplier-host reconciliation at 800010. This lets its family counts reflect the loaded resource and improvement catalogue. Regenerating the connector from the completed standalone game's database reproduced all 38 district adjacency rows, including their weights, thresholds and partner types. The benchmark retains its pinned earlier load order; experimental supplier-job rows load after 800010 in that package.

For a release replay, use `lightweight_guidance.py --as-installed` with a fresh label and the expected treatment flags. It checks the installed AI Lua files, connector, settings and manifest against source before starting Civ. The flags select runtime checks; the game loads the installed package directly. Ordinary experimental runs still stage and restore their pinned inputs.

**Installed build verified, 28 November.** Two fresh launches used the regular CSC installation and ran seed 171124601 to turn 50, each with a verified save. Both loaded the same 38 private district adjacency rows and the same Builder preference as their turn-250 benchmark. With only the Firaxis core loaded, the advanced publisher ran zero times. With compatible CE and the default setup option, the full planner ran on all 49 measured turns. The final package ships the resource-class and partner rules tested on both seeds. The city-specific terrain and extra job/building treatments remain research fixtures.

## Research behind the choices

City Lights supplies a local example of stock improvement adjacency. RHAI5 uses the stock unit-request list in `core/Ops/RH_Ops.sql`. AI+ uses the Required City parameter on the Build Unit node of the Build City Improvement tree in `behaviortrees.xml`. Real Strategy's `base/RealStrategy_Anti.sql` illustrates gating a player's preference lists through a Lua strategy condition. That is a candidate for changing broad investment priorities when a shortage is observed.

The Ghidra trace shows that the stock district valuator reads each registered yield, applies the city's weight and also considers eligible competing districts on the same plot. A +1 private adjacency can swing a close location decision. Its final utility depends on both the city and the alternative uses of the land. [Reusable engine trace](https://github.com/hennogous/civ6-ai/blob/8e69bb6/references/engine/modding-controls.md#where-a-registered-adjacency-enters-district-valuation)

## Matched game comparison

The two preselected Continents map seeds are 171124601 and 171124605 on Small/Online. Compare stock CSC, the lightweight guidance and the full planner, always with ordinary AI leaders. The primary outcome is completed Quarters with a working adjacent Base and a completed mapped customer, counted once per Quarter. Track active Service links, Quarter foundations without usable owned Base, loss of the last supplier and popup-free turn times from the same stock automation clock. Retain the final saves for map inspection.

The first no-CE smoke test reached turn 25 and saved successfully. Only the pinned Firaxis XP2 core loaded. Sixteen Quarter-to-customer adjacency links were present while the full planner was absent, and the observer recognized 33 Service attachments. This test preceded the material-family cue. The five AI empires had completed no Quarters by that turn. The full games measure placement quality and Service operation.

In the first stock game the exported database contains the vanilla `UnitPriorityBoosts` list with no Builder entry. Both Build Unit nodes in the Build City Improvement tree (13 and 23) leave Required City unbound. Ghidra shows that XP2 initializes that input to −1 and uses the binding, when available, on the branch with no controlled cities. Writing an explicit −1 there repeats stock behavior. The candidate therefore leaves the tree alone, including any recruitment constraint that another mod has supplied.

### Seed 171124601 at turn 250

| Stock AI across five original AI seats | Bakers | Tailors |
| --- | ---: | ---: |
| Completed Quarters | 17 | 17 |
| With an adjacent working Base | 1 | 2 |
| With a completed mapped customer | 13 | 4 |
| With both working Base and completed customer | 1 (5.9%) | 1 (5.9%) |
| Without an owned Base deposit at the endpoint | 14 | 12 |

Of the 37 observed AI foundations, 26 lacked usable owned Base. Reading all six neighbors showed that 8/18 Bakers and 6/19 Tailors had *any* mapped Base adjacent. Three foundations had Base only outside the owner's borders. The other 23 had none on any neighboring tile. None of the 37 started beside a working Base supplier. That makes undeveloped land an important test for the lightweight guidance.

Six last-working-supplier losses were observed (three per Quarter type), with three losses of the last viable deposit. None of the six working-supplier losses showed a district occupying that supplier at the next turn boundary. The Service observer recorded two Storekeeper links for 50 active chain-turns and one Sacristan link for 23. The 199 observations exclude the five-turn controller handoffs. The stock game averaged 5.43 seconds per popup-free turn and peaked at 16.60 seconds (196 intervals).

### First lightweight treatment on the same opening

Both arms loaded the Firaxis XP2 core and completed 34 Quarters by turn 250. The private adjacency and Builder preference produced more customer neighbors on this seed. The scarce link was an operating material supplier.

| Turn 250 | Stock Bakers | Lightweight Bakers | Stock Tailors | Lightweight Tailors |
| --- | ---: | ---: | ---: | ---: |
| Completed Quarters | 17 | 18 | 17 | 16 |
| With a completed mapped customer | 13 | 17 | 4 | 7 |
| With a working Base | 1 | 2 | 2 | 1 |
| With both | 1 (6%) | 2 (11%) | 1 (6%) | 0 (0%) |

In the lightweight arm both supplied Bakers touched a City Center without a Granary. One had a Wind Mill. The supplied Tailors had its producers but lacked a Harbor. Across the 199 common Service observations, stock recorded 73 active chain-turns and lightweight recorded zero. Foundations without an owned viable Base went from 26/37 to 29/38. Losses of the last working supplier went from six to five, including zero losses in either arm where a district occupied the supplier at the next observation.

Across 194 common popup-free turns, stock averaged 5.42 seconds (maximum 16.60) and lightweight averaged 5.82 seconds (maximum 18.00). These are elapsed turn times for two diverging games. Both recorded zero advanced planner passes.

### Follow-up candidate for undeveloped land

All eleven foundation sites with viable owned Base had at least one neighboring bonus-class resource. The same signal also covered **12 of the 26** sites without viable owned Base. Waiting for adjacent improvements misses many early opportunities, while a bonus-resource cue by itself can attract a Quarter to unrelated resources.

The replay can test an extra stock adjacency rule against the same start (`--deposit-cues`). For each Quarter, a class must include at least two Base types, cover at least half its Base catalogue, and have at least one Base for every six resources in that class. On the standalone catalogue this gives Bakers +2 private yield for a neighboring bonus resource (six of twelve types match) and Tailors +1 (two of twelve). The registered yield has no conversion into Production or Gold. Compare the realized supplies and customers before choosing a shipping default.

**How much does a bonus deposit tell us?** The five independent vanilla-Abundant Continents maps in the map lab contain 4,489 ordinary clearable land sites. This count excludes occupied sites, impassable land, unremovable features other than floodplains, and strategic/luxury footprints. It uses each map's actual Quarter tags and native neighbors. It describes map geometry before city ownership, production or Builder decisions.

| Map condition | Sites | Adjacent Bakers Base | Adjacent Tailors Base |
| --- | ---: | ---: | ---: |
| All clearable sites | 4,489 | 1,693 (38%) | 503 (11%) |
| At least one adjacent bonus resource | 2,571 | 1,693 (66%) | 468 (18%) |
| At least two adjacent bonus resources | 796 | 632 (79%) | 182 (23%) |
| At least one adjacent land bonus resource | 2,375 | 1,693 (71%) | 468 (20%) |

One bonus resource catches 93% of the genuine Tailors sites, but four in five sites it flags lack Sheep, Flax or Cotton. Two bonuses are a stronger Bakers cue. A blanket requirement for two would also discard 63% of the genuine Bakers sites. A prospective vote can scale with the cluster while keeping single-resource sites eligible. Avoid a general coast penalty for Tailors: the Harbor is its Stage 2 customer. [Map survey inputs and definitions](../../tools/map_survey/README.md)

An offline terrain tie-break gave a modest further gain. For each map we used the other four to choose a land terrain, then ranked sites on the held-out map by four points per adjacent bonus resource plus one per two adjacent tiles of that terrain. The target was the share with genuine Base among the top fifth of clearable sites, splitting cutoff ties evenly. For Tailors, all five training folds chose flat tundra. Held-out precision averaged 25.6%, versus 21.7% with bonus resources alone. Even the improved ranking was wrong about three times in four, and the survey assigns no cost to investing in a marginal tundra city. This result favors prioritizing proven improvements and customers before introducing standalone terrain incentives.

For exact raw resources, the stock adjacency row exposes a single resource class. Historical gameplay tests confirm that a combined class string cannot retain bonus membership and also act as a second classification. CSC's earlier exact-resource modifier did correctly highlight mapped plots next to *existing* Quarters. Its transfer to a prospective district score was unverified. The hypothetical requirement compiler also drops some gameplay gates, including the property requirement, and its ordinary PlotAdjacentToOwner handler does not measure the distance between two plots. Reusing that modifier as a site bid needs a candidate-stage readback. [Class test](../research/mods/native-resourceclass-multivalue-probe-20261028.md) · [Exact live-yield experiment](../research/mods/csc-ai-quarter-resource-incentives-20261019.md)

Two other stock controls help explain the boundary. Ghidra traced the `PlotEvaluations` item `Specific Resource` from its index initialization to its sole direct reader, `CitySiteEvaluation::AddSubValue` on the reference XP2 build. That preference informs where to settle a city. In the shipped Build City District tree, Decode Trigger supplies the location already chosen by the district evaluation. Purchase Plot, Reserve Plot and Build Production consume that location. The stock Lua Script Condition node declares a string input and no Map Point output. A separate Use Scripted Command node dispatches commands on units controlled by the tree. Neither supplies a documented site bid here. The current experiment therefore leaves settlement and those trees alone.

### A city-specific alternative

The district valuator has a second route on owned land. Before its competition adjustment it calls the stock adjacency calculator. That calculator also reads the owning city's active dynamic adjacency modifiers for the proposed district and yield. Thus a city could give Tailors an incentive for a particular terrain **only where that city's actual Flax, Cotton or Sheep makes the terrain informative**. This uses the same native effect as the terrain-adjacency pantheons. A change in the exact resource layout could switch off the incentive.

In a preliminary offline survey we sampled every third clearable plot by index as a hypothetical center, searched three tiles out, and required *every* site signaled by a single terrain or feature to touch an actual Base. The maps contained such a cue for 213/1,414 Bakers neighborhoods and 105/749 Tailors neighborhoods that had Base opportunities. These overlapping neighborhoods include land outside eventual borders. This is a selective supplement to the broad fallback.

Terrain counts can distinguish sites even when a single adjacent tile would give a false positive. Across the same five maps, we compared every clearable site within three tiles of each sampled center, excluding the center as both a site and a potential supplier. In 822/1,383 Bakers neighborhoods (59%) and 302/753 Tailors neighborhoods (40%) with a Base opportunity, a terrain found underneath local Base had its highest adjacent count **only** at sites touching actual Base. For example, the cue could favor sites touching three plains hills when every site without a supplier touches at most two. The right terrain and count vary by city. These figures describe the map opportunities before ownership and competing district scores. [Reproduce the terrain-count survey](../../tools/native_ai/late_placement/city_material_coverage.py)

The disposable no-CE `--city-cue-probe --end 50` checks the terrain mechanism separately. It searches the city's legal owned Quarter sites for a terrain count that rewards only sites beside actual owned Base, then reads one such site and its strongest material-free competitor. It tests activation, withdrawal and an unconditional +7 control. A final stock modifier awards one private unit per complete group at the city's chosen threshold. Ghidra shows that Civ rounds each record's terrain contribution down to an integer before adding it to the district score. If no city provides a separating pair by the last checkpoints, the probe reports a terrain-only control. [Native rounding trace](https://github.com/hennogous/civ6-ai/blob/70c90a1/references/engine/findings.md#ai-n167)

**Live result, turn 20 on seed 171124601.** Player 4's city 65536 had eight legal owned Bakers sites. Two touched Plains beside mapped Base, and every material-free candidate had zero neighboring Plains. The native private-yield previews at the material site (2610) and comparison site (2389) started at **0 and 1**. Enabling the city-center **plot** property changed them to **7 and 1**. Clearing it restored **0 and 1**. Setting the property on the city object left the previews at **0 and 1**. An unconditional +7 reproduced the plot-gated result. A one-unit threshold record then added **1 and 0** respectively. All reads used Civ's stock placement preview with CE absent. This establishes a removable, city-specific incentive for an actual mapped supplier. The city-specific rule is still experimental.

The `--local-material-cues` candidate runs this selection from CSC's normal gameplay entry with the Firaxis core. Each original AI reviews at most one city per turn, oldest first, with at least 12 turns between reviews of the same city. A city can select one terrain rule per missing Quarter type. Every rewarded legal owned site must touch a visible, owned Base. Among qualifying rules it prefers an adjacent Stage 2 customer, then a clear coastal footprint for a mapped coastal customer. Within the same customer priority it favors an opportunity with mapped Specialty at that same site, then the rule covering more Base sites. The city switches its center property when the layout changes and withdraws a rule once the Quarter exists or the cue stops distinguishing suppliers. The ordinary district competition determines the final site and construction. Compare this candidate with the same seed's deposit-only arm for realised pairs, last-supplier losses, actual Services and elapsed turn times.

The turn-one map for seed 171124601 had 947 clearable land sites. Of these, 278 touched actual Tailors Base, and 76 touched both a Base and a clear coastal tile, spread across 32 distinct source deposits. Before city ownership, a terrain threshold singled out Base-adjacent sites in 165/287 sampled Tailors neighborhoods with a Base opportunity. This map has room for the local rule to help.

**First fifty turns with the city rule running from CSC.** Across five AI cities on seed 171124601, ordinary gameplay Lua activated nine rules (five Bakers and four Tailors) and withdrew five. It performed 37 city reviews covering 334 legal Quarter-site evaluations. Two Bakers were founded while their city's cue was active. Both landed on rewarded terrain and had a usable owned Base. A third Bakers and one Tailors were founded without an active cue and had no usable owned Base. This short run establishes that the live candidate reaches real placements. The Firaxis gameplay Lua clock returned zero elapsed time for every review. Use the independent popup-free turn clock for performance comparisons.

Player 3's city 131073 gives a matched example. On turn 24 the city rule rewarded one of its six legal Bakers sites. On turn 25 the city founded Bakers on that site (1119). With the broad resource cue alone, the same city founded Bakers on 1047 on turn 25. Both sites touched the same City Center and Flax on 1120. A second city built at the same Base-adjacent site in both games. Across all five AI seats, the first 50 turns produced two Bakers with owned Base in each treatment, among three foundations with the local rule and five with the broad cue alone.

**Full local-material replay on seed 171124601.** The rule was active at nine of 39 foundations. Four of six Bakers and one of three Tailors with an active rule landed on rewarded sites. All five had an owned Base at foundation. Across all placements, 11/21 Bakers and 3/18 Tailors started with owned Base. In the broad-cue game those counts were 12/20 and 3/16.

| Turn 250, common observations | Stock | Broad resource cue | Broad plus city-specific cue |
| --- | ---: | ---: | ---: |
| Working Base and completed customer, Bakers | 1/17 | 7/20 | 2/21 |
| Working Base and completed customer, Tailors | 1/17 | 1/17 | 0/18 |
| Completed mapped customers, Bakers / Tailors (count of Quarters) | 13 / 4 | 18 / 7 | 19 / 8 |
| Service link-turns | 73 | 209 | 50 |
| Last viable deposit losses | 3 | 9 | 12 |
| Mean / maximum turn, seconds | 5.31 / 16.60 | 6.19 / 20.62 | 6.14 / 17.73 |

The local arm recorded one Storekeeper for 50 common link-turns. Six Quarters lost their last deposit to a district and six lost the resource on an otherwise undistricted tile. Three had a matching harvest operation. Joining each covering district to its own Quarter's loaded private adjacency links identified one mapped customer and five unrelated districts. Player 3's alternative Quarter on plot 1119 lost its last working Flax when a Commercial Hub took plot 1120 on turn 163. Its Mill, adjacent Granary and Market were all functioning by turn 250. Protecting suppliers only when siting a mapped customer would still leave the other five district losses.

The local rule made 624 city reviews and evaluated 5,550 legal Quarter sites. All 39 foundations occurred within twelve turns of a review in that city. For the 30 foundations with no active rule, the last review had evaluated legal sites. Increasing review frequency alone has little support on this map. The gameplay Lua clock advanced one whole second on two of the 250 turns and zero on the rest. The elapsed turn comparison uses the independent clock across 188 common popup-free intervals. Service totals cover 199 common observations.

The first city-specific run of seed 171124605 was interrupted after turn 125. Civ logged the five-turn activation and its acknowledgement, but the controller missed the reply. Its last complete census showed 2/10 supplied customer pairs for Bakers and 0/8 for Tailors, with zero Service link-turns so far. At the same turn the broad cue had 3/9 and 0/8 with 66 Storekeeper link-turns. The stock arm had zero supplied pairs. The turn-125 autosave was preserved. The controller now performs a read-only check of the exact finite interval before deciding whether it can safely continue after an activation reply is lost.

The fresh replay on this seed reached turn 250. The treatment reviewed 4,096 legal site candidates across 626 city visits and activated 54 rules. Six of the 35 foundations had a rule active. Four landed on rewarded terrain, with actual owned Base at three of the four. At turn 250, 14/17 Bakers and 9/19 Tailors had a completed customer, yet none had a working Base. One earlier Storekeeper delivered 69 link-turns. Ten Quarters lost their last viable deposit. Stock, broad and local elapsed turns averaged 6.20, 6.38 and 6.25 seconds, with maxima of 17.29, 21.09 and 21.64, over 190 common popup-free intervals.

Across the two completed games, the local rule rewarded nine actual foundations and eight had the intended material. The broad default produced 11 supplied Bakers customer pairs at the endpoints, versus two with the local rule added. Local targeting remains an experimental example of how to guide stock placement toward a specific material. The player-facing lightweight mode uses the broader SQL rules.

### First full game with the undeveloped-deposit cue

All three games on seed 171124601 used the identical turn-one save. These figures use 199 common Service observations and 191 common popup-free intervals.

| At turn 250 | Stock CSC | Lightweight, improvements only | Lightweight, plus raw deposits |
| --- | ---: | ---: | ---: |
| Bakers with working Base and completed mapped customer | 1/17 (6%) | 2/18 (11%) | **7/20 (35%)** |
| Tailors with working Base and completed mapped customer | 1/17 (6%) | 0/16 | **1/17 (6%)** |
| Completed Quarters with any completed mapped customer | 17/34 | 24/34 | 25/37 |
| Foundations without usable owned Base | 26/37 | 29/38 | 21/36 |
| Storekeeper active chain-turns | 50 (2 chains) | 0 | **177 (4 chains)** |
| Other active Services | Sacristan 23 (1) | 0 | Innkeeper 32 (1) |
| Last working supplier losses / last viable deposit losses | 6 / 3 | 5 / 4 | 5 / 9 |
| Mean / maximum elapsed turn, seconds | 5.41 / 16.60 | 5.82 / 18.00 | 6.29 / 20.62 |

The deposit arm ended with eight working-Base Bakers and two working-Base Tailors. No completed Tailors touched a Harbor; seven touched another mapped customer. The 37 endpoint Quarters are current holdings, while the 36 foundations count this cohort's own observed construction. The stock empires held 47 cities and the deposit empires 52.

At the moment of foundation, the deposit rule's gain was concentrated in Bakers. Stock founded 6/18 beside usable owned Base and the deposit treatment founded 12/20. Seven treated Bakers had at least +3 current Production and Gold adjacency and two had both material classes; stock had zero of each. For Tailors, owned Base foundations went from 5/19 to 3/16. None of the treated Tailors started beside a working Base or both material classes. All eight completed, Base-accessible Bakers in the deposit arm ended with a working supplier. Two of the four Base-accessible Tailors did.

The adjacent tiles at foundation show where the bonus-resource cue helped. Counting resources on either side of the border, all 20 treated Bakers touched a bonus resource and 17 touched actual Bakers Base, up from 10 and 8 respectively across 18 stock foundations. Five of those 17 treated sites still needed access to their Base. For Tailors, 13 of 16 treated foundations touched a bonus resource, but only five touched Sheep, Flax or Cotton. Stock already found a bonus at 13 of 19 Tailors foundations and actual Base at six. A larger generic bonus for Tailors would also reward the eight treated sites with bonus resources and no Tailors Base.

**One working chain was lost to its own customer.** At player 3's Bakers on plot 1047, the Storekeeper operated from turn 68 through 127. On 128 a Commercial Hub covered plot 1120, removing its last working Flax. Subsequent censuses identified the completed Hub on that tile and the Storekeeper never returned. Another Hub covered the last raw Bananas at player 4's Bakers on turn 71. The other seven final-deposit losses in this arm had no district on the tile at the next observation. The queued supplier-job treatment also tests a plausible retention mechanism: the district evaluator subtracts the same intact-improvement Value that includes the improvement's own Quarter adjacency. [Improvement loss trace](../research/mods/civ6-district-improvement-loss-20261106.md)

The last viable deposit disappeared on a tile still owned by the same player, with no district present, seven times in the deposit arm and twice in stock. The benchmark now records a Builder starting a harvest on the exact tile so subsequent games can distinguish harvesting from other resource changes. Of the deposit arm's five losses of a *working* supplier, one tile became a district, one improvement was pillaged and three tiles retained their resource but lost their improvement.

### Follow-up candidate for first customer buildings

Across the ten 25-turn censuses of the first lightweight game, two supplied Bakers had a functioning, adjacent City Center missing its Granary. One of those Quarters had also completed a Mill by turn 250. The supplied Tailors lacked a Harbor throughout its observed operating life, so changing Lighthouse construction alone cannot complete that chain.

On the five map-lab maps, 148 of the 4,489 clearable Quarter sites had both Tailors Base and an adjacent empty Coast tile. This conservative Harbor-footprint count requires a tile free of districts, features and resources. Of those 148 opportunities, 144 also had a neighboring bonus resource. However, 602 other clearable sites had both a bonus and an empty Coast tile without any Tailors Base. Even near water the actual source matters. The controller now reports clear-coast footprints at foundation wherever the observer captured terrain, including how many had usable owned Base at the same time.

The diagnostic `--customer-buildings` option adds a stock major-leader Buildings preference for each Stage 2 customer and its unique replacements, read from the gameplay definitions. On the standalone map that selects Granary and Lighthouse. The current stock database had no preference rows for either. The traced native selector doubles the building value on a positive accumulated preference, which makes this a broad investment across the empire. Measure customer construction, actual Services and the cost to competing investments before deciding whether to ship it. Real Strategy offers a narrower alternative if broad investment proves costly: a stock Lua strategy condition can activate the same preference for a player with a ready chain. [Building preference trace](../research/mods/csc-ai-native-production-analysis-20261028.md)

### Can the Quarter guide an ordinary Builder?

The stock Farm beside Korea's Seowon provides a useful reverse direction. Ghidra shows the city values a proposed improvement at the specific plot, follows the improvement's adjacency rows, reads neighboring district identity/completion/pillage state and weights the yield before the ordinary Builder job is selected. This supports a private-yield experiment with no Lua or CE. Each registered Stage 2 Base supplier gets one private unit per neighboring Quarter, or two for a selective resource-only family. The six standalone rows include Tailors Flax Farms and Cotton Plantations even though those families are weak predictors of a good site when placing the Quarter first. Check the actual fraction of owned Base deposits improved and any extra empty Farms before promoting the option. The test control is `--supplier-jobs`.

The first two loads on seeds 171124601 and 171124605 stopped at turn one. The intended Builder rows were absent. The pinned connector action runs at 3001, while the gameplay transaction processor populates `CSC_MaterialTransactionInputHosts` at 800010 to include late Workshop improvements. The corrected candidate runs immediately after that processor. Replaying this order in a copy of the live database produced zero rows before reconciliation and six afterward. Both startup attempts are excluded from play results.

The corrected first-seed game loaded all six rows and the Granary and Lighthouse preferences with CE disabled. Farms receive one private unit for either Quarter, Pastures two for either, and Plantations two for Bakers and one for Tailors.

### Seed 171124605 at turn 250

Stock AI completed 16 Bakers and 14 Tailors across the five original AI empires. One Bakers had both a working Base and a completed customer. No Tailors did. Nine Bakers and six Tailors touched a completed mapped customer. Twelve Bakers and all 14 Tailors had a functioning Stage 2 producer. The game recorded zero active Service links across 249 observations. Popup-free turns averaged 6.22 seconds and peaked at 17.29 across 197 intervals.

Of the 15 Tailors foundations, nine touched a clear coastal tile. Only two also had a usable owned Base. Both available coastal tiles lay outside the empire's borders when the Quarter went down. The turn-83 Quarter (plot 2286) had raw Flax and later a working Textile Workshop and a Theater Square. The Flax still lacked a working improvement at the turn-200 census and became ineligible as a supplier on 215. The turn-112 Quarter (plot 2679) still had both Sheep and a working Textile Workshop at turn 250, but its Sheep remained unimproved. These sites give the native Builder treatment two distinct missed opportunities to compare against.

The no-CE deposit treatment finished with four supplied Bakers beside a customer across 17 completed Bakers, up from one across 16. All four also had a functioning producer and Stage 2 customer building. Six Storekeeper links delivered 289 active chain-turns across the run. Tailors finished at zero supplied pairs across 15 completed Quarters. Seven of its 15 foundations touched a clear coast tile and two had usable owned Base, but the two groups did not overlap. There were ten losses of the last viable deposit, six to district coverage. Three of the other four coincided with a harvest by the same player on that exact tile. A further two working-supplier losses involved pillaged improvements.

### Shipping decision after the two no-CE games

The raw-resource cue is now part of CSC's ordinary AI connector SQL. Across the two seeds, supplied Bakers with a completed customer rose from **2/33 (6%) to 11/37 (30%)**. Tailors finished at **1/31 stock and 1/32 treated**. Total observed Service link-turns rose from **73 to 498**. Stock produced 50 Storekeeper and 23 Sacristan link-turns. The treatment produced 466 Storekeeper and 32 Innkeeper link-turns. On the first seed all five treated AI empires ended with a supplied Bakers beside a customer, compared with one stock empire.

| Turn-250 comparison | Seed 171124601, stock → lightweight | Seed 171124605, stock → lightweight |
| --- | ---: | ---: |
| Completed Quarters with working Base and customer, both types | 2/34 → 8/37 | 1/30 → 4/32 |
| Foundations without usable owned Base | 26/37 → 21/36 | 24/32 → 25/33 |
| Losses of last working supplier / last viable deposit | 6/3 → 5/9 | 2/5 → 6/10 |
| Actual Service link-turns | 73 → 209 | 0 → 289 |
| Mean elapsed turn, seconds | 5.41 → 6.29 | 6.22 → 6.36 |
| Maximum elapsed turn, seconds | 16.60 → 20.62 | 17.29 → 21.09 |

Each column uses the same starting save and the common observations for its two arms. The timed intervals exclude popups (193 and 195 respectively). Total turn time includes the empires' different development. Both games ran with the Firaxis core and zero advanced publications. The source integration reproduced the qualification SQL rows, including adjacency identifiers and weights, when compiled against the game database. Gameplay transaction and modifier values matched. The advanced comparison uses the same resource cue and a CE-enabled opening with the same starting map and roster.

**Weak Quarter foundations.** Both treatments recorded 69 foundations across the five AI seats on each of the two maps combined. Reading the neighbor rows at foundation and matching their undistricted resources to each Quarter's Base tags, regardless of ownership, gives the following counts. This includes resources that could later be bought or acquired through border growth.

| Founded with no mapped Base on any neighbor | Stock CSC | Lightweight CSC |
| --- | ---: | ---: |
| Bakers | 21/35 | 10/38 |
| Tailors | 26/34 | 24/31 |

Of the 34 lightweight sites without any adjacent Base, 23 had an adjacent bonus resource (eight Bakers and fifteen Tailors). Another twelve foundations had mapped Base nearby but none usable and owned at that moment. Keep these acquisition opportunities separate when measuring weak-placement suppression. A proposed stock-only test is a small flat negative private adjacency on the Quarter itself, retaining the existing positive location cues. Check the signed value in Civ's comparison on a bare and a well-supplied site before judging the rule by full-game placements and operating Services.

Every 25 turns the controller counted the mapped suppliers beside each AI Quarter, including Quarters under construction. The table counts a Quarter once per material class at each census across both games. A Quarter that kept its supplier for 100 turns can appear four times. This captures how often the AI had access to a supplier during development.

| Across twenty censuses per treatment | Bakers, stock → lightweight | Tailors, stock → lightweight |
| --- | ---: | ---: |
| Quarter with accessible Base | 30 → 99 | 38 → 23 |
| Quarter with working Base | 9 → 60 | 14 → 14 |
| Quarter with accessible Spec | 9 → 36 | 7 → 6 |
| Quarter with working Spec | 7 → 31 | 7 → 3 |

For Bakers, the treatment improved access to both material classes well before the endpoint. For Tailors, fewer observations had access to Base and the number with a working Base stayed level. This favors testing a more selective Tailors placement cue. More Quarters also had suppliers they could lose. Counts with an accessible Base or Spec nearly doubled across the two Quarters (84 → 164, counting each class separately). Of the treatment's 19 last-deposit losses, 18 involved Base and eight showed a district on the supplier tile.

### What advanced planning adds on seed 171124601

The advanced game used the same SQL as the lightweight game, with the full CE planner enabled in single player. It started with the same terrain, rivers, resources, leaders and starting positions. The CE mod stack required its own turn-one save. The three-way comparison uses 199 common Service observations and 191 common popup-free turns.

| At turn 250 | Stock CSC | Lightweight CSC | Advanced CSC |
| --- | ---: | ---: | ---: |
| Bakers with working Base and completed mapped customer | 1/17 | 7/20 | **19/26** |
| Tailors with working Base and completed mapped customer | 1/17 | 1/17 | **3/6** |
| New foundations with usable owned Base | 11/37 | 15/36 | **31/31** |
| Last viable deposit losses | 3 | 9 | 1 |
| Storekeeper active link-turns | 50 | 177 | 942 |
| Innkeeper active link-turns | 0 | 32 | 139 |
| Sacristan active link-turns | 23 | 0 | 9 |
| Total active Service link-turns | 73 | 209 | **1,090** |
| Mean / maximum turn, seconds | 5.38 / 16.60 | 6.25 / 20.62 | **8.07 / 24.82** |

The advanced run recorded 26 Bakers and five Tailors foundations. All five Tailors began with at least +3 current Production and Gold adjacency; one had a clear coast tile next door. No completed Tailors had a Harbor at the endpoint. Twelve Bakers still had a working Stage 2 chain at the endpoint.

Only one last deposit was lost in the advanced game. The 22 interruptions to a working supplier included 11 pillaged improvements, nine where the resource remained without its improvement, one mixed loss and one covered by a district. The full planner averaged 1.72 seconds of measured processing across 249 turns and peaked at 3.95 seconds. The advanced and lightweight games ended with 59 and 52 cities, respectively.

### Second matched advanced comparison, seed 171124605

The advanced game reached turn 242, when the observer civilisation was eliminated. We preserved its turn-240 map in the Load Game menu and archived the turn-242 autosave. Turn 225 is the last complete Quarter census shared by all three runs. The two no-CE arms also have their ordinary turn-250 results above. Reproduce the three-way comparison with `lightweight_results.py --through 225` and the three arm directories.

| At turn 225 | Stock CSC | Lightweight CSC | Advanced CSC |
| --- | ---: | ---: | ---: |
| Bakers with working Base and completed mapped customer | 0/12 | 2/15 | **22/28** |
| Tailors with working Base and completed mapped customer | 0/15 | 0/13 | **5/6** |
| New foundations with usable owned Base | 5/28 | 7/29 | **30/30** |
| Last viable deposit losses | 4 | 8 | 1 |
| Storekeeper active link-turns | 0 | 230 | 1,538 |
| Innkeeper / Sacristan / Stage 4 Tailors active link-turns | 0 / 0 / 0 | 0 / 0 / 0 | 270 / 21 / 76 |
| Total active Service link-turns | 0 | 230 | **1,905** |
| Mean / maximum turn, seconds | 5.67 / 17.29 | 5.63 / 15.70 | **7.51 / 24.29** |

All three results cover the same 224 Service observations and 175 popup-free intervals. Three of the six completed advanced Tailors had both material classes. The single lost last deposit had a Wonder on its tile. The advanced planner averaged 1.41 seconds per turn and peaked at 3.00 seconds. The stock, lightweight and advanced empires held 47, 42 and 53 cities respectively.

On this seed's turn-one map, 55 of 889 clearable sites touched both a Tailors Base and a clear coastal tile, using 26 distinct sources. A local terrain threshold distinguished Base sites in 105 of 235 sampled neighborhoods with a Base opportunity. These are possible locations before settlement and border growth. They give the no-CE city-specific experiment a second map with relevant layouts.

### Can ordinary Builder and customer preferences complete more chains?

The first turn-250 replay added six stock improvement adjacency rules derived from the material hosts and a major-leader building preference for the Granary and Lighthouse. The live game database contained all eight entries. Each arm used the same starting save on seed 171124601. Working plots count distinct owned, intact suppliers alongside completed Quarters.

| At turn 250 | Stock CSC | Lightweight CSC | Lightweight plus Builder and building preferences |
| --- | ---: | ---: | ---: |
| Bakers with working Base and completed customer | 1/17 | 7/20 | 3/18 |
| Tailors with working Base and completed customer | 1/17 | 1/17 | 0/15 |
| Distinct working / present Base plots, Bakers | 1/4 | 10/11 | 5/5 |
| Distinct working / present Base plots, Tailors | 2/5 | 2/4 | 3/4 |
| Bakers with functioning first customer building | 9 | 12 | 10 |
| Tailors with functioning first customer building | 1 | 0 | 1 |
| Active Service link-turns | 73 | 209 | 31 |
| Last viable deposit losses | 3 | 9 | 8 |
| Mean / maximum seconds per turn | 5.35 / 16.60 | 6.25 / 20.62 | 5.68 / 16.68 |

The extra preferences left eight of nine surviving Base plots working, but the empires retained fewer Bakers suppliers. Six Tailors had customers and three had working Base. Those groups did not overlap. The only active Service was one Storekeeper for 31 turns. This result favors the simpler shipping treatment on this map. Timing uses 189 common popup-free turns and Service totals use 199 common observations. The endpoint is available in the Load menu as `CSC_LIGHT_171124601_JOBS_CUSTOMERS_T250`.

The second map (171124605) repeated the Tailors pattern. Three completed Tailors had working Base, six had mapped customers and none had both. The extra preferences did produce long-lived Bakers Services here.

| Seed 171124605 at turn 250 | Stock CSC | Lightweight CSC | Plus Builder and building preferences |
| --- | ---: | ---: | ---: |
| Bakers with working Base and completed customer | 1/16 | 4/17 | 3/18 |
| Tailors with working Base and completed customer | 0/14 | 0/15 | 0/15 |
| Distinct working / present Base plots, Bakers | 1/2 | 4/7 | 4/6 |
| Distinct working / present Base plots, Tailors | 0/1 | 0/0 | 3/3 |
| Active Service link-turns | 0 | 289 | 530 |
| Last viable deposit losses | 5 | 10 | 7 |
| Mean / maximum seconds per turn | 6.11 / 17.29 | 6.25 / 21.09 | 6.01 / 20.41 |

Four Storekeepers provided 505 link-turns, one Innkeeper 20 and one Groundskeeper five. The comparison uses 249 common Service observations and 190 common popup-free turns. Across both seeds the added preferences produced more operating Tailors Base suppliers and 561 Service link-turns versus 498 with the simpler rules. They also reduced completed Bakers with a working Base and customer from **11 to 6** and yielded **zero supplied Tailors customer pairs**. Keep the simpler default. The useful part to revisit is whether the Builder cue alone can serve Quarters that already have a credible customer.

Of the six supplied Tailors across these two games, three worked Flax and three worked Cotton. Only two had an empty sea-coast footprint recorded beside them at foundation. The first map's plot 2691 bordered unowned coast. On the second map, player 5's Tailors on plot 2375 bordered its own clear coast on 2448, ended with working Cotton and never produced a Dockmaster. That save has a concrete customer follow-through case to inspect.

### Discouraging Quarters in cities without a Base opportunity

This Workshop-compatible experiment checks whether a city has any plausible Quarter footprint within three tiles beside its type of Base. It considers unowned land, district slots and unlocks that could come later, and a supplier just beyond the third ring. A city with unexplored possibilities stays eligible. Reviews share their map reads across all missing Quarter types and visit at most one city per original major AI each turn, oldest first, with at least 12 turns between visits to the same city.

Where the surrounding land is known and no opportunity exists, the city-center property enables a stock negative terrain adjacency for that Quarter. The trial uses −1 private yield per neighboring terrain, ordinarily −6 per footprint. This is a weight in Civ's site comparison. The mod does not issue a production order.

**Seed 171124601, turn 30, Firaxis core only.** In player 2's city 131073, Tailors on plot 1528 read −6 with the natural penalty active, 0 when withdrawn and −6 when restored, all on the same turn. In player 3's supplied city 65536, the legal Tailors site on plot 675 read +3 throughout. This measures the prospective adjacency input. Compare actual foundations, submitted jobs and supplied customer pairs in the matched games to judge the production decision.

Two turn-250 runs started from the same save with the same city review. The control only recorded the classification. Both ran the shipping lightweight rules with CE absent.

| Seed 171124601 | Review only | Review with city penalty |
| --- | ---: | ---: |
| Foundations in cities last assessed as lacking any Base opportunity | 5 | 2 |
| Bakers founded without any mapped Base next door | 5/20 | 4/20 |
| Tailors founded without any mapped Base next door | 12/18 | 11/16 |
| Weak foundations in cities where a supplier layout existed elsewhere | 12 | 12 |
| Completed Bakers with working Base and customer | 4/21 | 3/19 |
| Completed Tailors with working Base and customer | 1/20 | 1/14 |
| Storekeeper link-turns | 269 | 285 |
| Losses of last viable deposit | 10 | 12 |
| Mean / maximum popup-free turn, seconds | 6.71 / 19.55 | 6.06 / 17.92 |

The penalty reached 204 city/Quarter reviews across this game. The two remaining no-opportunity foundations were Tailors on turns 170 and 178, following active penalties since turns 126 and 165 respectively. Another weak Tailors was in a partly explored city. The counts use 249 common Service observations and 194 common timed turns. On turn 67, Stavanger submitted Tailors for 486 production bid points in the control game and a Preserve for 368 in the treatment game. Its control turn-64 save was retained for a same-state replay.

**Isolated Stavanger decision.** Both replays loaded the same archived autosave (`25fa828c49fd`), attached the same dormant terrain rules, and changed only Stavanger's Tailors property. The gameplay entry set it at core turn 63 as the turn-64 autosave resumed. With the property off, the native AI again submitted the 486-point Tailors bid on 67 and put production into Tailors on 69. With the property on, the log contained no district submission for Stavanger on 67, and on 69 the city put production into a Monument. The Settler (379) and Walls (42) submissions on turn 66 matched in both replays. The local penalty can therefore change an actual production decision in the Firaxis-only game. Which alternative wins depends on the other options in that particular game. [Replay tool](../../tools/native_ai/late_placement/no_base_bid_replay.py)

| Seed 171124605, same opening, turn 250 | Earlier lightweight run | With city penalty |
| --- | ---: | ---: |
| Bakers founded without Base next door | 7/18 | 6/19 |
| Tailors founded without Base next door | 12/15 | 11/16 |
| Completed Bakers with working Base and customer | 4/17 | 1/16 |
| Completed Tailors with working Base and customer | 0/15 | 1/16 |
| Storekeeper link-turns | 285 | 211 |
| Losses of last viable deposit | 10 | 11 |
| Mean / maximum popup-free turn, seconds | 6.31 / 21.09 | 6.67 / 40.19 |

This second control used the established lightweight deposit rules and the same opening save. It predates the diagnostic city review. Of the treatment's 17 weak foundations, 11 occurred in cities with a recorded Base opportunity, four in cities assessed as lacking one, and two with incomplete visibility. Both games reached 250. The trial preserved the turn-250 autosave and physical census. Its final UI clock and Service observation were at 249, leaving 248 common Service observations and 194 common timed turns.

Across both maps, the city penalty reduced weak foundations from 36/71 to 32/71. Completed Quarters with a working Base and customer fell from nine to six. With 23 of the 32 weak foundations in cities that had identified an alternative, the next experiment should distinguish the sites *within* those cities. Keep the broader city penalty outside the shipping default pending better chain outcomes.

### Can an unbuilt improvement mark the right deposit?

A disposable improvement for each Quarter accepted the Base resources in the loaded gameplay tags. The stock database registered six valid resource types for Bakers and three for Tailors. A standard Builder could construct the probe improvement. Two cold loads of the same turn-50 save varied one setting, the private yield for placing a Quarter beside that improvement. Player 3 could place Tailors on plot 754 beside owned, unimproved Flax on plot 827. The stock Builder eligibility check accepted the proposed improvement on that Flax.

| State of the same Flax tile | Zero-weight control | +12 private adjacency rule |
| --- | ---: | ---: |
| Unimproved, marker legal | +1 | +1 |
| Marker present | +1 | +13 |
| Marker removed | +1 | +1 |

The proposed improvement contributes to the prospective district adjacency while it physically occupies the supplier tile. Its resource restrictions alone give the untouched deposit no signal through this rule. A scripted replacement with the ordinary Farm would retire the marker bonus. The probe ran with the Firaxis core and used a diagnostic placement on a disposable save. It measured the input to district siting on an AI-owned plot. Human action hiding, automatic replacement and overall construction outcomes were outside this test. Keep the probe outside the player build. [Probe SQL](../../tools/native_ai/late_placement/possible_supplier.sql) and [matched replay](../../tools/native_ai/late_placement/possible_supplier.py).

### Using two stock cues to distinguish sites inside a city

An offline survey searched both opening maps for signed counts of neighboring terrain and features. In each sampled radius-three neighborhood, at least one clearable site touched a mapped Base and at least one missed. A rule succeeded if its highest-scoring Base site strictly beat every site without Base. The city-specific choice used the real resource tags as its answer key. The counts include overlapping hypothetical cities and land outside future borders. A successful rule can change one component of Civ's ranking.

| Map neighborhoods distinguished | Bakers, out of 565 | Tailors, out of 522 |
| --- | ---: | ---: |
| One signed terrain count | 464 (82%) | 366 (70%) |
| Up to two signed terrain counts | 541 (96%) | 455 (87%) |
| Up to two signed terrain or feature counts | 557 (99%) | 514 (98%) |

Start with the terrain-only option because both signs have reached live stock previews. A bounded city review can read the underlying private adjacency, choose up to two small offsets, and re-read the strongest qualifying site and strongest unsuitable rival. Prefer sites where the supplier can be retained and a customer can fit. Clear stale rules when borders, deposits or districts change. The decision test is whether weak foundations move to supplied sites in the same city while sound investments elsewhere continue. [Reproduce the map calculation](../../tools/native_ai/late_placement/city_pair_coverage.py)

Two early control decisions provide replay targets on seed 171124601. Nidaros had a Bakers opportunity on turn 15 and founded on plot 935 without adjacent Base on 16. Tenochtitlan had a Tailors opportunity on turn 26 and founded on plot 750 without adjacent Base on 37. For each, first verify that an alternative supplier layout was visible, owned and legal at the native decision. The city review includes future purchasable land.

### Live trial of signed city-specific terrain cues

The experimental no-CE policy compares owned, legal Quarter footprints in one city, using visible, owned Base deposits from the gameplay tags. It favors an existing Stage 2 customer, then a possible coast footprint for a coastal customer, Specialty and multiple Base deposits. River crossings and the Wind Mill's own-tile Hills bonus break ties according to the loaded Production rules. It takes the better Mill alternative on a hill by a river. A clear coast tile is an opportunity to investigate when planning the Harbor.

For a city with both supplied and unsupplied candidates, the policy first looks for one terrain rule that places a best-layout site strictly above every site without Base on that component. If one cannot distinguish them, it tries signed sums of two different terrain counts. Each matching neighbor adds or subtracts two private yield units. Different cities and Quarter types can choose different rules. The scheduler checks one city per original major AI per turn, at least 12 turns apart for each city. Ineligible or no-longer-useful rules switch off. Quarter foundation and city transfer also withdraw the affected rules. [Site selector and switches](../../tools/native_ai/late_placement/paired_material_layout.lua)

On seed 171124601, three turn-50 replays used the same turn-one save, ordinary CSC and the Firaxis core. The dynamic arm and fixed river arm are independent. The fixed arm adds one private yield for a riverbank to Quarters that receive river Production directly. In the loaded catalogue this qualified Tailors. It leaves the Water and Wind Mill choice in Bakers untouched.

* Nidaros founded Bakers on plot 935 on turn 16 with and without the dynamic rules. The turn-15 review found four legal owned sites and zero beside owned Base.
* In player 3's second city, the turn-24 review picked plot 1119 from six legal Bakers sites. Two had Base. The next turn Civ founded on 1119 instead of control plot 1047. Both adjoined the same Flax.
* Tenochtitlan had seven legal Tailors sites on turn 26. Only plot 675 touched owned Base. The city activated a positive Tundra rule, submitted a 249-point Tailors bid on turn 30 and built on material-free plot 750 on turn 37. Its cue was withdrawn on foundation.
* In player 4's city 65536 at turn 50, the policy naturally combined negative Coast with positive Plains for Bakers. Switching both rules off and on moved the private site previews from 4 to 2 and back to 4 on plot 2611 and from −6 to 0 and back to −6 on 2685. Another city's Bakers site stayed at 2 throughout. At turn 25 a separate check had already left a different AI player's site unchanged. The score belongs to the city, district and active rules. [Paused stock preview](../../tools/native_ai/late_placement/paired_material_preview.py)

The Lua selector took an average of 0.32 ms, a 95th percentile of 0.99 ms and a maximum of 2.70 ms over 1,087 mixed neighborhoods on the two opening maps. These are per-neighborhood medians of five choices in standalone Lua 5.1, using the saved terrain and Base distributions. The benchmark excludes Civ API reads, modifier updates and city scheduling. [Reproduce the offline timing](../../tools/native_ai/late_placement/paired_material_cost.py)

| At turn 50, seed 171124601 | Lightweight control | Dynamic city cues | Fixed river cue only |
| --- | ---: | ---: | ---: |
| Bakers foundations with owned Base / all | 2/4 | 1/2 | 2/4 |
| Tailors foundations with owned Base / all | 0/1 | 0/1 | 0/1 |
| Tailors foundations on a river | 0 | 0 | 1 |
| Completed Quarters with working Base and a completed customer | 1 | 1 | 1 |
| Mean / maximum popup-free turn, seconds | 2.10 / 3.78 | 2.07 / 3.34 | 2.06 / 3.16 |

The comparison uses 39 common popup-free turn intervals. In the dynamic game there were 68 city/Quarter reviews, 25 with a useful cue. Thirteen switches activated one rule, eight activated a pair and four withdrew all rules. The only Tailors founded with the fixed river cue was in player 3's city 196610 on turn 36 (river plot 1121, zero owned Base). The control's Tailors was in a different city. These results leave the river cue experimental.

Each review selected rules for one city/Quarter combination. At turn 50 player 4's city 65536 had both Bakers rules active, and its city 131073 had neither. Reloading the named turn-50 save with the same candidate reproduced the active rule IDs, both preview values, the other-city control and the withdrawal/restoration sequence exactly. Offline regression fixtures also verified that the Quarter-foundation callback clears both slots only in the affected city and that city transfer withdraws its old rules. [Cold-load replay](../../tools/native_ai/late_placement/paired_layout_reload.py) and [lifecycle tests](../../tools/native_ai/late_placement/test_paired_material_layout.py)

**Mature comparison through turn 200.** Shadow interrupted the dynamic game at turn 215. At Henno's request the analysis ends at the last complete pre-interruption census, turn 200. All three columns use the same opening save and the same 199 Service observations and 153 popup-free turn intervals. The first two controls are earlier runs of lightweight deposit and partner guidance. The second also recorded city opportunities with its penalty disabled. This comparison excludes the interrupted continuation.

| Seed 171124601, five original AI seats | Lightweight | Lightweight with observation only | Dynamic city cues |
| --- | ---: | ---: | ---: |
| Foundations beside usable owned Base / all | 13/30 | 12/28 | 12/31 |
| Completed Quarters with a working Base and completed customer | 6 | 7 | 5 |
| Storekeeper link-turns | 182 | 244 | 171 |
| Mean / maximum popup-free turn, seconds | 5.09 / 19.70 | 5.38 / 19.55 | 5.31 / 16.96 |

The dynamic policy produced 9/17 Bakers and 3/14 Tailors foundations beside usable owned Base. Of 19 foundations without it, 14 followed a city review that found **zero legal owned candidates with its own adjacent Base**. Three followed a review that chose a pattern, and two followed a review with Base possibilities but no active pattern. In Tenochtitlan both candidate sites were owned by the city and legal on turns 26, 30 and 36. With the Tundra cue active, Civ's private adjacency preview was **5 on supplied tile 675 and 2 on tile 750** on each turn. Civ still founded on 750. That case distinguishes a signal that reached the site preview from an investment whose total value was high enough to change construction.

Keep the lightweight release default. The strongest reason to revisit the experiment is its ability to distinguish sites locally. For the larger set of weak placements, first separate cities that could acquire a suitable tile from those that should defer the Quarter. Increasing terrain weights in cities that already have eligible sites reaches a smaller part of the problem.

### Starting with a penalty and earning it back

Three stock-engine runs loaded the same turn-one save on Continents seed 171124601. The experimental penalty counted every neighboring terrain hex at −1 private placement yield. The correction could restore an entirely supplied set of legal sites or activate a +6 terrain cue when the chosen supplied footprint recovered its value and every known legal owned alternative without Base stayed below its ordinary value. Cities reviewed their land every twelve turns at most once per major player per turn. The fixed river cue was off.

| Five original AI players through turn 50 | Ordinary lightweight | Penalty alone | Penalty plus correction |
| --- | ---: | ---: | ---: |
| Bakers beside owned Base / all foundations | 2/4 | 3/3 | 5/5 |
| Tailors beside owned Base / all foundations | 0/1 | 0/0 | 1/2 |
| Foundations without owned Base | 3 | 0 | 1 |
| Completed Quarters with working Base and a completed customer | 1 | 2 | 2 |
| Mean / maximum popup-free turn, seconds (39 common turns) | 2.10 / 3.78 | 2.02 / 2.89 | 2.06 / 3.58 |

**Nidaros.** Ordinary guidance put Bakers on plot 935 on turn 16 with zero owned Base. With the penalty alone the city put production into a Builder on turn 17, submitted a 403-point Bakers bid on turn 25, and founded on supplied plot 1009 on turn 26.

**Tenochtitlan.** With the penalty alone, the turn-30 private previews were −3 on supplied plot 675 and −4 on 750. The city worked on the Oracle. With the correction, the turn-26 review found one supplied site among seven eligible sites. The Tundra rule restored 675 to +3 and kept 750 at −4. The city submitted a 326-point Tailors bid on turn 32, finished the Oracle, and founded Tailors on plot **599** on turn 38. This riverside hill had an owned Silk specialty deposit and zero owned Base. It had two adjacent flat Tundra tiles against one at 675. At the turn-38 review the selector withdrew the rule. The alternate footprint matters when judging the terrain proxy's accuracy or deciding whether to increase its weight.

**When 599 entered the competition.** A cold replay from the original turn-27 autosave reproduced the Tailors on 599. Through turn 31, 599 was unowned, its placement query passed and Civ showed **+7** when asked for this city's Tailors adjacency. Ownership changed to player 3 by turn 32, the original bid turn. The preview remained +7 through turn 37 while 675 read +3 and 750 read −4. The scheduled review withdrew the Tundra cue on turn 38, six turns after the bid. By turn 39 the replay showed Tailors physically on 599. The means of acquisition (gold or border growth) was unrecorded.

The six supplied foundations warrant further work. The next candidate should check revealed, plausible acquisitions when selecting its proxy and reconsider the rule when a competing footprint enters the city. A larger Tundra weight would give twice the extra reward to 599. Keep the current lightweight default and hold fresh-seed qualification until the supplied site wins this decision. [Replay driver](../../tools/native_ai/late_placement/lightweight_guidance.py), [saved-game observations](../../tools/native_ai/late_placement/layout_city_locations.py) and [experimental city policy](../../tools/native_ai/late_placement/layout_floor.lua)

**What extra land could have bought in the previous turn-200 game.** Fourteen weak foundations followed a review with legal owned sites and zero owned Base layouts. All fourteen cities were identified in their own archived save. The survey combines their fixed centers, the starting resource map, and the actual neighboring plots recorded when each Quarter was founded.

| Land opportunity | Cases | Cities |
| --- | ---: | --- |
| The Quarter was already beside an unclaimed mapped Base within three tiles of its city. Securing just the deposit could supply that placement. | 3 | Roxburgh (two deposits), Shaat Bakers, Cempoala |
| A different footprint could reach a mapped starting Base within three tiles. Ownership of the alternate pair at the decision was unrecorded. | 6 | Nidaros, Malinalco, Skedsmo, Kerma, Faras, Dundee |
| The only possible Base was in the fourth ring, reachable by a third-ring Quarter. | 1 | Shaat Tailors |
| The opening map offered no Base that any third-ring-or-closer footprint could touch. | 4 | Bergen Tailors, Avaldsnes Tailors, Scone Tailors, Avaldsnes Bakers |

Roxburgh and Shaat Bakers also had pairs where both the alternate footprint and the deposit were observed unclaimed. Their actual foundations made acquiring just the deposit sufficient. The six wider opportunities count land geometry. Prices, the AI's visibility, and changes to harvestable deposits can affect whether a purchase was possible on the relevant turn. A useful future diagnostic would retain the city assignment, owner and purchase quote for both ends at the last pre-bid review. [Offline land audit](../../tools/native_ai/late_placement/layout_land_audit.py)

### Checking the terrain reward against the frontier

The experimental selector checks every revealed, unowned land tile within three hexes where the native placement query passes. A footprint without a visible owned Base can veto any terrain reward that would bring it back to its ordinary score or higher. Unseen neighbors count as possible terrain matches when checking this limit. Rewards still originate from supplied sites the city already owns. Acquiring land brings the city forward for a review within the existing budget of one city per original AI player per turn.

**Tenochtitlan replay, seed 171124601.** On turn 25 the city evaluated fourteen weak frontier footprints and rejected both terrain cues that had passed the owned-site check. On turn 30 the private previews were −5 for the unclaimed Silk-side footprint 599, −3 for the supplied footprint 675 and −4 for 750. Previously 599 had scored +7, beaten 675 at +3 and become a Tailors Quarter. This time 599 stayed unclaimed through turn 37. The city finished the Oracle and put production into a Builder on 39. Across the five AI players, the revised candidate founded three Bakers beside Base and zero Tailors by turn 50. The previous candidate had founded five supplied Bakers and two Tailors, one supplied.

**Fresh Continents comparison.** Both games reached turn 200 on Online speed with five original AI players, CSC and the Firaxis core. They shared the same turn-one save on map seed 281126037 and game seed 281126038 (save hash prefix `1b1a24932963`). The control used the installed lightweight guidance. Service totals cover 199 common observations and timing covers 155 common popup-free turn intervals.

| Metric | Ordinary lightweight | With frontier checks and penalty |
| --- | ---: | ---: |
| Bakers foundations beside owned Base / all | 8/13 | 6/11 |
| Tailors foundations beside owned Base / all | 1/10 | 1/5 |
| Total foundations beside owned Base | 9 (39%) | 7 (44%) |
| Total foundations without owned Base | 14 | 9 |
| Foundations with at least +3 current adjacency | 5 | 1 |
| Completed Quarters with working Base and a completed customer at turn 200 | 2 | 2 |
| Storekeepers / active Service turns | 1 / 60 | 1 / 10 |
| Dockmasters | 0 | 0 |
| Mean / maximum turn time, seconds | 3.86 / 10.24 | 3.77 / 10.08 |

The candidate issued 978 city/Quarter reviews. In 622 reviews the city had legal sites but none beside an owned Base. In 323 it had an owned supplied option but found no safe cue. Four reviews returned no eligible owned sites. The remaining 29 chose a site to reward. The frontier check rejected at least one otherwise acceptable terrain in 40 reviews. Three foundations followed reviews that had selected a target and all three had Base. The nine foundations without Base followed five reviews with no supplied site and four with no safe cue.

**Decision.** Keep ordinary lightweight guidance as the default. The frontier check caught the exact false incentive in Tenochtitlan, and the full candidate removed five weak placements on the fresh map. It also lost two supplied Bakers and 50 Storekeeper turns. The next isolated comparison should keep the frontier check and lift the blanket penalty in cities that have a supplied legal site but no safe terrain cue. This targets the 323 reviews where the candidate penalised good land along with poor land. [Selector and test driver](../../tools/native_ai/late_placement/lightweight_guidance.py) and [outcome analysis](../../tools/native_ai/late_placement/lightweight_results.py)

### Lifting the penalty when a supplied site has no safe cue

The third run loaded the same turn-one save on Continents seed 281126037 and reached turn 200 on Online speed. It retained the frontier veto, the six-point terrain reward and the general penalty in cities lacking a known supplied site. When the city had a legal owned site beside owned Base but no terrain rule could distinguish it safely, the city cleared both the penalty and the terrain reward. A later review could reapply either. This comparison uses the five original AI players, 199 common Service observations and 152 common popup-free turns.

| Outcome | Ordinary lightweight | Frontier with penalty | Frontier with fallback |
| --- | ---: | ---: | ---: |
| Bakers founded beside owned Base / all | 8/13 | 6/11 | 7/12 |
| Tailors founded beside owned Base / all | 1/10 | 1/5 | 2/8 |
| Supplied foundations / all | 9/23 (39%) | 7/16 (44%) | 9/20 (45%) |
| Foundations without owned Base | 14 | 9 | 11 |
| Foundations beside both Base and Specialty | 0 | 0 | 1 |
| Foundations at +3 current adjacency or better | 5 | 1 | 2 |
| Completed Quarters with working Base and a completed customer at turn 200 | 2 | 2 | 2 |
| Storekeepers / active Service turns | 1 / 60 | 1 / 10 | 1 / 26 |
| Dockmasters | 0 | 0 | 0 |
| Mean / maximum turn time, seconds | 3.84 / 10.24 | 3.78 / 10.08 | 3.93 / 10.70 |

The fallback released the penalty in all 326 eligible reviews. Forty reviews rejected at least one otherwise acceptable terrain because of a frontier rival. Thirty-two reviews selected a safe positive target. Twelve foundations followed a review that used the fallback, and seven of those landed beside Base.

The fallback recovered the ordinary run's count of nine supplied foundations while removing three weak ones. It also produced the only Quarter beside both material classes, a Bakers. Ordinary guidance still led on +3 placements and Storekeeper activity. The first Storekeeper appeared on turn 127 with ordinary guidance, 188 with the earlier frontier candidate and 175 with the fallback. The fallback chain stayed active through turn 200. Of the two supplied Tailors foundations in the fallback run, neither had working Base at foundation, and no completed Tailors had a working Base at the endpoint. Carry the fallback forward as the experimental candidate. The ordinary configuration remains the release default.

**Where the signal reached a foundation.** Joining each foundation to its most recent city/Quarter review gives the following breakdown for the fallback run. Reviews can recur many times before a production decision.

| Most recent review | Reviews | Bakers beside Base / founded | Tailors beside Base / founded |
| --- | ---: | ---: | ---: |
| Positive terrain cue selected | 32 | 2/2 | 0/0 |
| Supplied site, ordinary scoring | 326 | 5/6 | 2/6 |
| No supplied legal owned site identified | 593 | 0/4 | 0/2 |

The 32 positive reviews nominated twelve distinct city/Quarter/plot combinations. One of the two subsequent Bakers foundations matched the nominated tile exactly (2339 on turn 82). The other founded on supplied plot 1933 on turn 166 after a review targeted 2008. For Tailors, 14 positive reviews produced four distinct targets. In Stirling the Desert cue for plot 870 stayed active from turn 80 until withdrawal on 114. The city spent production on military units, a defense repair, a Theater Square, a Castle and a Holy Site during that window. Its native city-build log recorded no Tailors submission. Stirling is a useful same-state test of whether a better-valued Tailors site can enter production competition. The comparison should record rival site previews, district submissions and the project that receives production.

### Distinguishing supplied layouts with two smaller terrain cues

The benchmark is the saved Continents opening on map seed 281126037. The experimental policy keeps the existing +6 signal where it can distinguish a supplied site. Otherwise it tests two +3 terrain signals under the existing six-neighbor penalty. For example, three combined matches yield +3 over ordinary on a six-neighbor site. Every weak owned or revealed legal frontier site must stay below its ordinary score. Each unseen hex can match at most one rewarded terrain. Ambiguous cities with a known supplied site retain ordinary scoring.

In an offline survey of this opening, 470 hypothetical city/Quarter layouts had both supplied and weak footprints. A single +6 cue distinguished a supplied site in 76. Two +3 cues distinguished 38 more, including 10 where the supplied site rose above its ordinary score. The other 28 regained ordinary score while weak rivals retained a penalty. This survey uses opening-map geography and potential ownership. The Stirling diagnostic captures actual city ownership, placement legality and visibility at each review for comparison.

The actual replay through turn 80 gave a different answer. Of 244 complete reviews across 17 cities, 99 had an owned supplied site, across 12 cities and 18 city/Quarter combinations. The single cue nominated three distinct sites in four reviews. Two positive cues added zero. A mixed pair, +3 per neighbor of one terrain and −3 per neighbor of another, added **three distinct Bakers sites and two distinct Tailors sites** in nine reviews. Here the blanket floor is withdrawn. Each new target gains over ordinary, and every weak alternative, including the worst case for hidden frontier neighbors, scores at most ordinary. One truncated geometry record was excluded. The target counts describe opportunities found offline at real city reviews. Construction is measured in a separate natural replay. [Offline comparison](../../tools/native_ai/late_placement/floor_coverage.py)

The saved turn-80 reconstruction reproduced Stirling's three supplied Tailors choices among nine legal owned sites and its original Desert cue on plot 870. The plot touches Flax and one Desert hex. The earlier game's build log records a Holy Site contract submitted on turn 79 at 977 and accepted on turn 80. The city's early production during the cue window went to military units. The same-state test compares desert rewards of +6, +9 and +12 and records the district slots, production eligibility and legal rival previews alongside each contract.

At the turn-80 boundary, Stirling had population 8 and had zoned all three available specialty districts. Civ's production check explicitly required population 10 to build Tailors. The site query still admitted plot 870, which already led the private-yield previews at +1 against −4 on the strongest rival, plot 797. The city reached population 9 on turn 82. The fourth slot opened on turn 100, and the Desert cue stayed active through turn 113. Site preview and current construction eligibility are separate measurements in this case.

**Adding a third terrain when two cannot distinguish the site.** The new fallback tries one reward and two deductions, or two rewards and one deduction. It uses the same ±3 rules and the same city scan. A supplied target must gain, and every weak owned or frontier site must stay at or below ordinary even if an unseen hex matches a rewarded terrain. Through turn 80 this increased qualifying reviews from 13 to 25, distinct cities from four to six, and distinct Quarter/plot targets from eight to thirteen. The twelve additional reviews covered three Bakers targets and three Tailors targets. One Bakers target had also qualified with two cues on a different turn.

Across 95 recorded reviews that reached the fallback, replaying the actual Lua selector took **0.026 ms mean / 0.075 ms peak** with two cues and **0.051 ms mean / 0.462 ms peak** with three. These are timings of the selector alone, using the median of seven evaluations per city review on Shadow. Full-game comparisons measure popup-free turn time separately. [Selector timing harness](../../tools/native_ai/late_placement/split_relief_cost.py)

Qualification is at least 10 supplied foundations, including 3 Tailors, and at most 13 weak foundations by turn 200. Map seed 281126041 with game seed 281126042 is reserved for a fresh-seed comparison if the candidate passes.

**Stirling strength result.** Three games loaded the same turn-80 save (SHA-256 prefix `dfbcbf4ca62a`) on the Firaxis core. Only Stirling received the extra Desert weight, under its original city gate. At +6, +9 and +12 the private preview on supplied plot 870 was **+1, +4 and +7**. The leading rival, plot 797, stayed at **−4**. None of the three runs submitted Tailors. All three repeated the same city production through turn 114. After the fourth slot opened on turn 100, Stirling finished its Trebuchet, put production into the Theater Square on 107, the Castle on 108–109 and the Holy Site on 110–113. The district submissions had values 5,578 for the Theater Square on 104, 1,870 for the Holy Site on 108 and 865 for the Industrial Zone on 114. These are contract values in the city-build log, distinct from private adjacency units.

Stirling had already accepted its Holy Site contract when the cue first appeared. The stock logs expose the contracts; they do not identify a hidden reservation owner for plot 870. The plot continued to pass the placement check throughout the cue. The planner found zero supplied sites on its turn-114 review and withdrew the cue. On both stronger replays the UI still showed the Flax at 114 and showed no resource on its plot by 115. This left fourteen observed turns with an open slot, a supplied site, and an active cue. The qualification candidate keeps the +6 single-terrain reward and expands coverage to other cities. [Replay and read-only comparison](../../tools/native_ai/late_placement/stirling_strength.py)

**Tenochtitlan regression.** The three-cue candidate replayed seed 171124601 through turn 50. At turn 25 the city found one supplied Tailors option among seven owned sites and returned to ordinary scoring. On turn 30 the private previews were +3 on supplied plot 675, +2 on 750, and +1 on unclaimed 599. The historical unsafe cue had lifted 599 to +7. The city acquired 599 by turn 37 and founded no Tailors there through turn 50. All four original-AI Quarter foundations in this replay were Bakers beside owned Base.

### How selectively can a city reward one supplied site?

All three runs below finished the same Continents opening (281126037) to turn 200. Counts cover the five original AI players. Services cover 199 common samples; times cover 155 common popup-free turn intervals. The three-cue endpoint save and verified settings-restoration receipt are in the study's `split-three-t200` arm.

| Outcome | Ordinary lightweight | Previous fallback | Up to three cues |
|---|---:|---:|---:|
| Supplied Bakers / Tailors at foundation | 8 / 1 | 7 / 2 | 3 / 3 |
| Weak foundations | 14 | 11 | 6 |
| Foundations with at least +3 actual starting adjacency | 5 | 2 | 1 |
| Completed Quarters with working Base and completed customer | 2 | 2 | 0 |
| Storekeepers / active turns | 1 / 60 | 1 / 26 | 0 / 0 |
| Other Services / active turns | 0 / 0 | 0 / 0 | 0 / 0 |
| Mean / max popup-free turn, seconds | 3.88 / 10.24 | 3.96 / 10.70 | 3.79 / 12.01 |

For a separate offline test, use the 99 complete turn-1–80 reviews from the Stirling source replay that offered supplied and weak sites. Give up to three terrain types unequal weights of ±3 or ±6, optionally retaining the one-point-per-neighbor penalty. Require every recorded weak site to stay at or below ordinary, allow for unseen frontier neighbors, and keep all modeled changes within ±12 private units. For each review ask whether a top-ranked supplied site can receive the largest unique increase among the recorded footprints. Using the ordinary land terrain types, this worked at +6 or higher in 8 reviews and at +12 in 1. Including neighboring water and mountain terrain, it worked in 16 and 5 respectively. In 15 of the 99 reviews, every top-ranked supplied choice had a fully observed weak site with identical terrain counts across all terrain types. Further weighting of terrain counts alone cannot distinguish either member of those pairs.

These are predicted *changes* to private site previews. The recording includes owned candidates and weak frontier candidates; it omits supplied unowned sites. A future isolation test should record those too, plus adjacent features and the ordinary preview on every rival. The live Stirling trials above show why a city with an upcoming district decision is a better strength-calibration fixture. [Offline pattern search](../../tools/native_ai/late_placement/weighted_site_patterns.py)

### Giving each city a wider adjacency vocabulary

In the experimental Firaxis-only setup, each missing Quarter has its own city-center switches for terrain (including Coast and mountains), individual features, individual improvements, river access and any adjacent district. The installed XP2 gameplay database registers a city adjacency effect for each of these five families. It supplies a named type argument for terrain, feature and improvement. The district effect counts neighboring districts generically. The shipping static rules continue to cover specific customer districts and raw resource classes. The static adjacency table also has columns for sea resources, Wonders, self and technology/civic gates; those columns do not by themselves register a city-switchable effect. A named natural wonder can participate through its feature type.

Lua ranks owned legal sites beside an owned Base, then tests combinations of positive clues present on the target. It can deduct clues found on rivals and absent at the target. Every weak owned or revealed legal frontier site must stay at or below its ordinary value. Other supplied footprints, including frontier ones, also enter the comparison. An unseen neighbor could be both an improvement and a feature; it can match only one terrain. One cue contributes six private units per match. The implementation seeks a unique lift of twelve units, accepts six to eighteen, and uses fewer switches when the result is equivalent. The number of useful deductions depends on the map. Production still uses the native district and city decision.

In the initial turn-25 switch check, a floodplains cue changed the stock preview by +18 and −18 on a site with three matching neighbors. One adjacent Pasture, river access and one adjacent district each applied ±6. All four restored their starting value when withdrawn. Grass and Coast showed the correct initial boost, but turning the pair of signed effects off also changed the existing separate −1 terrain floor on those sites. On five Grass neighbors the final preview was five higher than its starting value. The revised writer encodes the floor and the signed cue as one effective terrain amount (−7, −6, −1, +5 or +6) and disables an old switch before enabling its replacement. [Switch definitions](../../tools/native_ai/late_placement/city_vocabulary_rules.sql) · [City planner and writer](../../tools/native_ai/late_placement/city_vocabulary.lua)

The corrected turn-25 replay passed all six checks. Five Grass neighbors gave +30 or −30 relative to neutral. Three Coast or three Grassland Floodplains neighbors gave ±18. A Pasture, a district and river access each gave ±6. All six returned to their original native preview, including the two sites with an existing terrain penalty. The live database registered 614 rules across Bakers and Tailors. Each city only attaches the ones it uses. Numeric plot flags survive between reviews. An in-memory list handles ordinary updates, and the first review after loading a save can reconstruct the list from those flags. The earlier attempt to persist a comma-separated list returned a number on readback and stopped reviews at turn 12. [Preview diagnostic](../../tools/native_ai/late_placement/vocabulary_preview.py)

#### Turn-200 placement and timing

Five original AI players, identical Continents start 281126037, no CE. “Supplied” means an adjacent owned Base deposit at foundation. The figures include 199 common Service samples and 153 common popup-free turn intervals, omitting controller handoffs. All four games use CSC.

| Outcome | Ordinary lightweight | Terrain fallback | Up to three terrain clues | Wider vocabulary |
|---|---:|---:|---:|---:|
| Supplied Bakers / all Bakers | 8/13 | 7/12 | 3/6 | 8/11 |
| Supplied Tailors / all Tailors | 1/10 | 2/8 | 3/6 | 7/9 |
| Foundations without owned Base | 14 | 11 | 6 | 5 |
| Foundations with +3 or higher starting adjacency | 5 | 2 | 1 | 4 |
| Completed Quarters with improved Base and a completed customer | 2 | 2 | 0 | 2 |
| Storekeepers / active chain-turns | 1/60 | 1/26 | 0/0 | 2/72 |
| Mean / median turn (s) | 3.89 / 3.40 | 3.97 / 3.51 | 3.79 / 3.41 | 4.05 / 3.47 |
| 95th percentile / maximum turn (s) | 8.17 / 10.24 | 8.79 / 10.70 | 7.57 / 12.01 | 9.25 / 12.37 |

The planner issued 269 targeted site reviews covering 57 Quarter/plot combinations. In 133 reviews it used three to six clues. The stock private preview put the target above its closest modeled rival in 266 of 269 reviews. The city could produce that Quarter in 134 reviews; 15 review windows contained a native submission for that Quarter. Of 20 foundations, 15 had an active target and 13 used it. Four of the five weak foundations had no active target. Average matched turn times in successive 50-turn blocks were 1.95, 3.11, 4.41 and 6.69 seconds, compared with 1.85, 3.16, 4.22 and 6.29 for ordinary lightweight. These timings include each game's evolving city and unit workload and the candidate's read-only preview observer. [Review and placement analysis](../../tools/native_ai/late_placement/vocabulary_outcomes.py)

- **Oslo and Shaat.** Oslo placed Tailors on the exact target on turn 125 beside two Sheep deposits, one already improved. Shaat placed Bakers on its target on turn 117 beside Maize and Sugar, supplying both material classes.
- **Kerma.** The target was 2165 and Tailors landed on 2167. Both tiles touched the same Cotton at 2166. Count this as a successful material placement.
- **El-Kurru.** On turns 77 and 80 the planner favored Bakers tile 2537. The city submitted its Bakers contract on turn 78. On turn 81 its Builder harvested Cattle at 2463, the original site's only mapped Base. On turn 84 the planner switched to 2685 and the native private preview favored the new site 10 to 2. On turn 85 the city used the turn-78 contract and founded on 2537. This is a concrete case for protecting suppliers between nomination and foundation.
- **Tailors follow-through.** Two of the nine Tailors foundations had both owned Base and a clear coastal neighbor. At turn 200, seven of eight completed Tailors had their Stage 2 producer, two had a working Base, and none had an adjacent Stage 2 customer district. The next placement audit should follow those two coastal opportunities through the Harbor choice. Storekeeper was the only active Service on this seed.

The game controller retained the turn-200 save, closed Civ and verified restoration of the player's mod preferences. Keep this as the leading stock-only experimental candidate and check a fresh seed before changing the release default.

### Connecting the supplied Quarter to its customer and workforce

The two clear-water opportunities in the wider-vocabulary game had different histories. At Napata's Tailors foundation on turn 98, plot 1860 was an unowned lake. The city's log records no Harbor submission. It later built a Campus and an Industrial Zone. At Mumbai's turn-184 foundation, plot 1419 was owned sea coast. The Quarter finished on turn 193. Mumbai put one turn into the Textile Workshop, then started Train Athletes. Its 1,061-point Harbor submission arrived on turn 196 while the project occupied the queue. The contract log does not give the Harbor tile. In the new candidate an owned, native-legal water footprint improves the Quarter's ranking relative to a similar layout with an unowned possibility. A river still has its authored value and can be one signed spatial clue.

The Firaxis XP2 reference binary in Ghidra (SHA-256 beginning 324c51e9, October capture) separates resource harvest value from individual Quarter demand. At RVA 529530 the evaluator reads the resource definition's harvest terms, discounts the lump sum and a worker-charge cost, and compares income streams. Its three direct callers are native net-value evaluators. This routine alone cannot explain a particular Builder's decision. In the running November database the Māori harvest restriction is an owner-wide effect with no resource argument. An empire-wide ban would change unrelated jobs. Instead the trial strengthens ordinary supplier improvement requests and tracks last-deposit harvests separately.

The downstream candidate uses four native modding patterns.

- RHAI5's `core/Ops/RH_Ops.sql` uses the stock unit priority list. Keep CSC's existing +10 Builder preference and test a second +10 Units strategy while a city has a missing or pillaged input, a built or available buyer, and no charged Builder within six tiles. A nearby worker can still have a different reservation.
- AI+'s `behaviortrees.xml` sets the two Build Unit nodes' required city to −1. Stock already defaults to that value on this branch, so retain its normal recruiting cities.
- City Lights uses improvement adjacency; the base game's Farm–Seowon row demonstrates the same shape. Generate private improvement-to-Quarter adjacencies from reconciled transaction hosts for both Base and Specialty. They improve the bid of a compatible improvement type beside a standing Quarter. On common terrain an empty Farm can benefit too.
- Real Strategy's `StrategyConditions` and gameplay callbacks switch ordinary preference lists per player. Test a separate Buildings list for each mapped producer or ordinary customer building, including replacements. A supplied Quarter with an improved input can request its available producer. A mapped neighboring customer district can request its available building. Stage 4 requires both material classes. The positive preference applies across that player's eligible cities and expires unless a qualifying city renews it. Native contracts, queues and completion remain separately observable.

On the customer side, a city can add one extra private unit for one missing, producible district. The spatial clue must match an owned legal site beside a supplied Quarter or its current planned footprint. Every matching owned or revealed frontier rival must itself be a desired site, and no site can gain more than one unit. Existing customers retain the ordinary SQL edge. Current and prospective material deposits, other planned Quarter tiles, and stronger rivals without the matching clue receive no extra credit. [Experimental stock strategy definitions](../../tools/native_ai/late_placement/service_investment_rules.sql) · [City demand and customer cues](../../tools/native_ai/late_placement/service_investments.lua)

Astra's pre-qualification review tightened two demand gates. A new improvement needs its unlocks and legal placement on the deposit, or an existing compatible improvement must need repair. A customer's matching producer stage must already exist or be available to build. Cities with two neighboring customer districts of the same type evaluate both. Distinct planned-site/sole-deposit intervals now have a harvest count before foundation; standing-Quarter losses remain separate. The historical direct Pasture trial suggests a future matched test of a private reward on the compatible improvement at that exact marked deposit. The benchmark candidate uses ordinary improvement competition and leaves harvest eligibility intact. [Historical improvement trial](../research/mods/csc-ai-pasture-forecast75-results-20261024.md)

The first downstream diagnostic (`service-smoke-t100`) reached turn 100, but its planner stopped on turn 6 in Madrid because the gameplay-context build queue threw “Not Implemented” on `CanProduce`. Exclude that run from outcome comparisons. Eligibility now goes through CSC's existing read-only stock UI bridge, and the controller checks the Lua log during handoffs so a disabled candidate can be corrected promptly.

The corrected matched replay (`service-readback-t100`) finished without a city-review fault. Over 99 common samples the new treatment delivered 16 active Storekeeper turns, the previous wider-vocabulary treatment zero and stock zero. Both placement treatments had five supplied Bakers out of seven and five supplied Tailors out of five. Stock had one supplied Bakers out of one and zero supplied Tailors out of three. The native AI queried 20 registered strategy conditions for each of the five AI players. It read a positive condition for six building types on 221 player/item/turn combinations, including 19 for Granary and 44 for Textile Workshop. Five city reviews identified a customer site eligible for the extra private unit (four Commercial Hub and one Harbor). No extra Builder recruitment request qualified in this short run. The full games measure realized Services and production competition.

Both placement treatments founded Bakers for player 3 on plot 1457 on turn 37. In the earlier game a Campus covered its sole Flax at 1458 on turn 63. In the downstream replay the city (Chalco) finished its Granary on turn 56 and Wind Mill on turn 84. The native Service observer saw Storekeeper on turns 85–100; the turn-100 census confirms the Flax was improved. This paired case shows why a good foundation count alone misses the principal difference between the two games. The condition queries and the queue confirm the AI had distinct opportunities to act; both the job incentives and city production diverged in the bundled treatment.

### First downstream full game, Continents 281126037

The five AI players began from the same turn-one save and played through turn 200 on Online speed. We observed Services on 199 common turns. Three distinct Storekeeper chains operated for 186 chain-turns in the lightweight treatment. One chain went offline and resumed. Every other Service recorded zero turns in both games.

| Measure | CSC with stock AI | Dynamic proxies and investment guidance |
|---|---:|---:|
| Bakers founded beside owned Base / all founded | 3 / 8 | 11 / 15 |
| Tailors founded beside owned Base / all founded | 0 / 8 | 10 / 10 |
| Foundations without owned Base | 13 | 4 |
| Completed Bakers with working Base and completed mapped customer | 1 | 3 |
| Completed Tailors with working Base and completed mapped customer | 0 | 1 |
| Completed Tailors with working Base / total completed | 0 / 8 | 7 / 9 |
| Adjacent completed Harbors at completed Tailors | 0 | 0 |
| Builders completed in original AI city queues | 57 | 70 |
| Storekeeper chain-turns | 0 | 186 |
| Mean / median turn, seconds | 4.03 / 3.60 | 4.22 / 3.53 |
| 95th percentile / maximum turn, seconds | 8.70 / 13.10 | 9.85 / 12.09 |
| Mean turn over turns 151–200, seconds | 6.48 | 6.97 |

Timings use the 153 turn numbers with popup-free observations in both games. Average elapsed turn time rose by 0.19 seconds (4.6%). The games developed different cities, units and districts. The lightweight game built on the exact target in 20 of the 22 Quarter foundations with an active suggestion. Of the other two, one landed next to two Base deposits and one next to none.

**Customer decisions.** There were 23 positive city reviews covering eight distinct Commercial Hub sites and three Harbor sites. No later 25-turn census found a corresponding district on one of those exact sites beside a mapped Quarter. Nine of the eleven city/site cases had no subsequent submission for that customer district in that city. Toledo first highlighted a possible Harbor on turn 86 and submitted one on turn 166. Madrid is the best matched replay opportunity: on turn 142 the existing Tailors on plot 2859 had a supplied Commercial Hub site at 2932. The city submitted a 1,959-point Commercial Hub contract that turn and completed the contract on turn 148. Censuses on turns 150, 175 and 200 still showed the Theater Square as its only ordinary mapped neighbor. This separates a case where the city actually invested in the intended district from cases where the site guidance had no matching investment to steer.

**Workforce and retention.** The stock AI completed 73 Builder contracts in each game. The light strategy's extra Builder preference was read on 92 distinct player-turns. At the endpoint, 16 of 21 Base deposits beside completed Quarters were improved across the two families, compared with one of six in stock (counted separately per family). There were no matching pre-foundation harvests in the 62 tracked sole-Base plan intervals. The treatment still recorded four losses of the last deposit at standing Quarters and twelve losses of the last working supplier. The saved games and per-turn receipts are in the `csc-service-proxies-20261128/281126037` study on Shadow. [Comparison and outcome definitions](../../tools/native_ai/late_placement/service_proxy_results.py)

**Where Madrid actually built.** The turn-200 save puts Madrid's Commercial Hub on plot **3082**, a river tile three hexes from its City Center. Its construction used 57 production on turn 147 and finished on turn 148. CSC suggested **2932**, an inland hill beside Tailors. The built site earns the stock Commercial Hub's **+2 Gold from a river**. Both sites border two districts at the endpoint. The district mix could have changed since turn 142. The river advantage was present throughout. Madrid therefore provides a concrete reason to keep the customer cue modest. A case with comparable real Gold adjacency on both sites would be more informative for tuning its strength. Toledo's later Harbor submission never reached its production queue.

The [offline site reader](../../tools/native_ai/late_placement/saved_customer_site.py) matches coordinates, city ID and loaded district type in a retained save. It verifies the result against the game's physical census and a separate saved owner record. Both first-seed endpoints passed: all 44 distinct censused district plots in the treatment and all 28 in stock. The opening map supplies stable river geometry. This gives us an inexpensive way to audit completed customer placements while another game runs.

**How the three Storekeepers earned their 186 turns.** Chalco operated for 110 turns between turns 85 and 200. Its sole Flax improvement was pillaged on turn 145. The same producer/customer link resumed on turn 151 after six inactive turns. Another chain operated for 39 turns. The last 37 came from Zitlaltepec, where the AI chose an excellent alternative to CSC's suggested footprint. Its Bakers on 1690 touched the same Bananas as the target on 1614 plus a second Bananas, and was adjacent to the City Center. Both inputs were improved at turn 200. Count this as a successful placement. Across the 22 foundations with an active suggestion, 20 followed the exact tile, Zitlaltepec delivered this viable alternative, and Seville built on an unsupplied hill.

Eight of the twelve last-working-supplier losses happened because of pillage. The four last-deposit losses came from two Wonders, one Preserve and a change of ownership. No last-deposit loss matched a harvest on this run.

#### Comparison with the full CE planner

| Continents 281126037 through turn 200 | Stock AI | Dynamic proxies | Full CE |
|---|---:|---:|---:|
| Distinct Storekeeper chains | 0 | 3 | 6 |
| Active Storekeeper chain-turns | 0 | 186 | 196 |
| All other Service chain-turns | 0 | 0 | 0 |
| Supplied Bakers / founded | 3/8 | 11/15 | 16/16 |
| Supplied Tailors / founded | 0/8 | 10/10 | 1/1 |
| Completed Quarters with both improved Base and a completed customer | 1 | 4 | 13 |
| Mean / median turn, seconds | 4.00 / 3.60 | 4.19 / 3.53 | 4.92 / 4.25 |
| 95th percentile / maximum turn, seconds | 8.70 / 13.10 | 9.85 / 12.09 | 10.09 / 14.12 |
| Mean over turns 151–200, seconds | 6.48 | 6.97 | 8.20 |

The three arms have 199 common Service observations and 150 common popup-free turn numbers. On this opening the lightweight treatment captured 95% of the full planner's additional active Service turns at 20% of its extra mean elapsed turn time. The full planner established twice as many distinct Storekeeper chains and ended with substantially more supplied customer pairs. The proxies distinguished substantially more Tailors sites. Both active treatments produced Storekeepers exclusively. The CE opening was generated separately and matched the stock opening's map signature, starting locations and roster. The controller retained all three endpoint saves and verified restoration of preferences.

CE opened the first Service on turn 69 and reached 82 active chain-turns by turn 150. The lightweight treatment opened on turn 85 and had 60 by turn 150. Its three chains contributed 126 turns in the final 50, against 114 for CE, narrowing the final gap. On turn 200 there were three active links with the proxies and five with CE.

**The missing Innkeeper.** At turn 200 the lightweight game had five working Bakeries, one operating Bakery–Market pair and zero Innkeepers. Edinburgh's Bakers went down on turn 84 at plot 1089 with no adjacent Base material. Its owner already had Medieval Faires on turn 82. Its Bakery and adjacent Market both worked at the endpoint, but the Quarter still had no Base deposit. The opening map also contains no Bakers Base within reach of a land footprint adjacent to this particular Market. More Builder or Market priority in Edinburgh could not have supplied this placement.

#### Release review

Astra found a distinction the test implementation had lost. When a legal owned tile touched an unrevealed neighbor, the search returned an empty list. The selector interpreted that as a completed search with no Base opportunity and could lower every Quarter site in the city. In the first proxy game, all 718 owned Quarter surveys reached the frontier check, so this condition occurred **zero times**. The experimental comparison still uses its original build on every seed.

A [separate correction](https://github.com/hennogous/civsupplychains/commit/d55c1307) closes the city's existing placement flags when its survey is incomplete. A completed survey with zero supplied sites still activates the penalty. Both regression cases failed before the correction and passed afterward, along with the other 13 placement checks. The next live check should include an ordinary save/reload and a newly acquired tile at the frontier.

For release packaging, the current ordinary connector action also loads in advanced CE games. The trial's supplier-improvement SQL binds directly to normal improvements. Keep those rows exclusive to the intended lightweight mode, and start its Lua only in the eligible single-player branch. Check advanced CE, ordinary single player, old saves and a captured city for mode isolation and withdrawal of persistent city gates. Keep trial logging and preview observers in the research tools.

### Second downstream full game, Continents 281126041

| Turn 200 | Stock AI | Dynamic proxies |
|---|---:|---:|
| Storekeeper chains / active turns | 2 / 24 | 5 / 120 |
| Innkeeper chains / active turns | 0 / 0 | 2 / 25 |
| Dockmaster chains / active turns | 0 / 0 | 2 / 37 |
| Ordinary Service turns, excluding Dockmaster and Wonder hosts | 24 | 145 |
| Total active Service turns | 24 | 182 |
| Supplied Bakers / founded | 4/13 | 14/16 |
| Supplied Tailors / founded | 3/14 | 12/12 |
| Completed Quarters with improved Base and a completed mapped customer | 3 | 13 |
| Mean / median turn, seconds | 4.17 / 3.68 | 5.43 / 4.72 |
| 95th percentile / maximum turn, seconds | 9.31 / 20.72 | 12.49 / 18.85 |
| Mean over turns 151–200, seconds | 6.89 | 9.48 |

All remaining Service types produced zero active turns. The first lightweight Dockmaster appeared on turn 86, Storekeeper on 142 and Innkeeper on 179. At the endpoint four Storekeepers, two Innkeepers and one Dockmaster were active. Stock opened its first Storekeeper on turn 181. In the stock game, Bilbao built both districts for a Dockmaster. Tailors finished on 159 and its Harbor on 190. The Textile Workshop and Lighthouse were operating at the endpoint. None of the land footprints alongside that Harbor had a Tailors Base next to it on the opening map.

The lightweight game founded 22 Quarters on their exact active target. Four other active targets led to alternative sites with owned Base, and two foundations without an active target lacked Base. All 952 owned surveys completed the frontier check. The 51 customer clue windows covered 21 distinct sites. No later census found an exact suggested customer placement beside a mapped Quarter, even though the empire outcomes included operating Markets and Lighthouses. Four of 104 tracked sole-Base planning intervals saw a harvest. Standing Quarters lost their last deposit ten times, including seven district placements and two confirmed harvests.

The 154 matched popup-free turns averaged 1.27 seconds longer with the treatment. At turn 200 the same five AI players controlled 46 cities and 492 population in the treatment, versus 37 cities and 377 population under stock AI. The elapsed time includes the cost of simulating those nine additional cities. The stock and treated AI queues completed 51 and 86 Builders respectively.

**Both district orders produced a Dockmaster.** In El-Kurru, Tailors went down on its exact target on turn 32, beside Sheep. By turn 75 a Harbor stood on plot 2527 and a pasture worked one of the two neighboring Sheep. Dockmaster ran from turns 86–98. On turn 99 an Aqueduct covered the final Sheep deposit and the link went offline. In Napata, the Harbor already existed when Tailors followed the target on turn 140, beside improved Cotton. Dockmaster ran on turns 177–200. Neither Harbor was one of the extra dynamic customer cue's two suggested Harbor tiles.

**Two different routes to an Innkeeper.** In Meroë the AI founded Bakers on 2605 instead of 2606, touching three Base deposits and the City Center. It later used 2606 for a Commercial Hub. That pair accounted for 22 Innkeeper turns, from 179 to 200. In Teayo, Bakers followed the exact target on turn 118 beside Wheat and Rice. A Commercial Hub covered the Rice, but the Wheat was working again by the endpoint. The other adjacent Hub was operating and the chain produced three Innkeeper turns, from 198 to 200. These cities illustrate the benefit of aiming for multiple suppliers and accepting comparably productive alternative layouts.

#### Full CE on the second seed

| Continents 281126041 through turn 200 | Stock AI | Dynamic proxies | Full CE |
|---|---:|---:|---:|
| Storekeeper turns | 24 | 120 | 939 |
| Innkeeper turns | 0 | 25 | 91 |
| Sacristan turns | 0 | 0 | 39 |
| Dockmaster turns | 0 | 37 | 0 |
| Ordinary Service turns | 24 | 145 | 1,069 |
| Supplied Bakers / founded | 4/13 | 14/16 | 23/23 |
| Supplied Tailors / founded | 3/14 | 12/12 | 5/5 |
| Completed Quarters with improved Base and a completed mapped customer | 3 | 13 | 20 |
| Mean / median turn, seconds | 4.14 / 3.67 | 5.40 / 4.67 | 6.56 / 5.90 |
| 95th percentile / maximum turn, seconds | 9.31 / 20.72 | 12.49 / 18.85 | 14.76 / 19.38 |
| Mean over turns 151–200, seconds | 6.84 | 9.45 | 11.31 |

All three games shared 199 Service samples and 150 popup-free timing intervals. CE opened its first Storekeeper on turn 75, compared with turn 142 for the proxies. It sustained 14 distinct Storekeeper chains across the game, with 13 active at the endpoint. Earlier starts and more concurrent chains account for the much larger result. Across the first two matched seeds, the lightweight treatment delivered 307 additional ordinary Service turns over stock, versus 1,241 additional turns with CE. It captured 25% of the added ordinary Service activity at 43% of the extra mean turn time. The third seed remains part of the qualification.

Across the first two proxy games, 32 city/customer/site combinations received the extra +1 cue. In 25 cases the city never submitted that district after the first suggestion. In five cases it submitted the district after the site clue had changed or cleared. Only two proposed investments coincided with that site's latest city review through the submission turn. Madrid chose its river Commercial Hub. Stavanger submitted a 1,484-point Hub on turn 152, finished a Builder that turn, and spent the next seven turns on an Amphitheater. Its Hub never entered the local queue by turn 200. This gives one executed site choice to study from these 32 suggestions. Increasing the private adjacency alone would leave most of these cities waiting for a customer investment.

### Third lightweight game, Continents 281126053

Stock AI sustained two Storekeepers for 182 turns. Both Bakers started with a working supplier. The Aztec chain ran for 108 turns, then a Builder harvested its only Wheat on turn 196. The Nubian chain ran for 74 turns and lost its working Maize improvement on turn 200. The two districts, plot IDs 1238 and 2742, match the producer identities in the Service receipts.

With dynamic proxies, six Storekeepers contributed 377 turns, and a Sacristan contributed another 62. Nubia placed Tailors at 2672 on turn 46, alongside a Holy Site and Cotton. The Cotton was working by turn 100. Sacristan operated continuously from turn 139 through 200. Supplied foundations rose from 7/26 to 24/28, including 11/13 Tailors. The AI used 22 of 23 active Quarter targets exactly. Its alternative also had owned Base. Of the 847 Quarter reviews, all 847 completed the frontier check.

**One customer clue and a real placement coincided.** Hamar submitted a Water Park on turn 168. On turns 169 and 174, CSC identified plot 2195 next to its existing Bakers, using nearby jungle as the private clue. Hamar submitted the Water Park again on turn 174 and completed that contract on turn 182. The physical census confirms the Water Park on 2195 beside the Bakers on 2121. Hamar already wanted this district before the first clue, which makes this an opportunity for siting guidance. Determining whether the +1 changed the selected tile would need a same-decision replay. Across all three maps, this was the only exact suggested customer site later observed beside a mapped Quarter. The extra clue covered 47 city/customer/site combinations. Only three coincided with a submission for that district while the site remained the latest recommendation.

The two games shared 155 popup-free turn numbers, averaging 4.45 seconds for stock and 5.09 for the proxies. Mean times over turns 151–200 were 8.16 and 8.91 seconds respectively. Stock queues completed 72 Builders and proxy queues completed 87. The lightweight game recorded three harvests during 92 sole-Base planning intervals and fourteen losses of a standing Quarter's final deposit. Placement is the more repeatable improvement here.
