# Automated gameplay QA

See the [31 December gameplay coverage record](gameplay-qa-20261231.md)
for the five-city comparison, Rural Crafts fix, Storekeeper growth drift,
and results across supply loss, repair and reload.

> **Historical terrain review (15 October 2026):** Henno observed test
> placements in ocean areas. The old fixed-coordinate/terrain-forcing fixtures
> are not valid gameplay acceptance evidence. Do not resume an old run as a
> terrain-validated test. The regression runner below was deferred at that time.

## Material plot returns

**Use a tile acquired through settlement or normal purchase.** A direct
`WorldBuilder.CityManager():SetPlotOwner` grant can leave a worked improvement
without a target for its Production and Gold bonuses. This can happen on a
resource generated with the map. Conversely, Rice added with
`ResourceBuilder.SetResourceType` on a normally purchased plot paid both
bonuses. Check how the city acquired the tile before changing gameplay SQL.

1. Pick a legal improvement and an adjacent legal Quarter site. For outer
   plots, use `CityManager.RequestCommand` in the UI with
   `CityCommandTypes.PURCHASE`, `PARAM_PLOT_PURCHASE=true`, `PARAM_X` and
   `PARAM_Y`. Check `CanStartCommand` first and verify the purchase in a
   separate read. Let any natural wonder popup finish before reading the UI.
2. Record the acquisition method. Ownership, a working Citizen, a supplied
   building and an active attachment can all coexist with zero plot returns.
   In gameplay, iterate `city:GetOwnedPlots()` with `pairs`. The table can
   skip keys between rings, so `ipairs` can miss purchased plots too.
   Both purchase and WorldBuilder tiles appeared with `pairs` in this test.
3. In `PlotInfo`, compare `Plot:GetYield` for Production and Gold with the
   producer absent, present and removed again. Keep the improvement in place.
   Inspect `GameEffects.GetModifierSubjects` on each **child** with type
   `MODIFIER_SINGLE_PLOT_ADJUST_PLOT_YIELDS`. The building's attachment
   selects the improvement. The child needs a plot yield object to pay it.
   [Earlier engine investigation](../research/mods/csc-material-transaction-catalogue-20261116.md)
   explains why direct grants can skip that object.
4. For city income, check workers and city yields in gameplay separately.
   Gameplay plot reads can omit modifier yields, and UI worker counts can
   lag a purchase. City totals can also reflect amenities and local exchanges.
   Isolate the material bonus with the UI plot comparison.

### Matched test on 31 December 2026

DX11 FireTuner, Gathering Storm, CSC `c3a769f3` and BBG 7.5.1, Tiny
Continents, game seed 18122601 and map seed 18122602. Native settlements
and purchases with accelerated unlocks, improvements and construction.
Plot numbers identify this run only. Revalidate each site on a new map.

| Producer | Quarter plot | Settlement or purchase | WorldBuilder grant, then purchase |
| --- | ---: | --- | --- |
| Wind Mill | 1301 | Rice 1300 | Bananas 1242 |
| Water Mill | 1903 | Rice 1843 | Rice 1844 |
| Textile Workshop | 1870 | Flax 1930 | Flax 1871 |
| Herbalist | 953 | Cocoa 1013 | Coffee 1014 |
| Café | 439 | Wine 500 | Wine 440 |
| Fashion House | 1328 | Silk 1267 | Dyes 1329 |
| Alchemist | 128 | Copper 188 | Copper 129 |

With the producer added, all seven normally acquired plots gained **+1
Production and +1 Gold**. All seven direct grants gained zero despite
workers on all 14 tiles. Each child was active, with one subject on a
normal tile and zero on a direct grant.

In the disposable game, releasing the seven grants and purchasing the same
tiles preserved their resources and improvements. All 28 children then
had one subject each. Removing and restoring the producers gave the exact
+1/+1 difference on all 14 plots. Compare against the purchased baseline
because acquisition can change other tile yields too. With both tiles worked,
all seven cities' gameplay Production and Gold returned to their original
post-purchase values after a second removal and restoration.

This tests ordinary improvements on turn one. Capture, save/reload and
Industry or Corporation scaling were outside this comparison.

### Putting-Out System and policy attribution, 1 January 2027

DX11, Gathering Storm, the same Tiny Continents seeds as above and 18
enabled mods including Grand Eras, City Lights and Sukritact's Simple UI
Adjustments. FireTuner supplied civics, population, Gold, resources,
improvements and buildings. Use normal city purchases for the outer plots.
The first demo used direct grants and all six distant payment effects had
zero subjects. No seller SQL change was needed.

In the fresh game Rio settled at 1157. Its Bakers' Quarter at 1218 had a Wind
Mill and Cafe. Wheat 1217 came with settlement. Purchase 1277 and 1278,
then Wheat 1337 and 1339 and Cocoa 1159. Before Liang established, only 1217
received payment, even with both policies. On turn six all four improvements
were worked and all eight payment effects had one subject apiece. Each distant
improvement gained 1 Production and 1 Gold. Each entry below reports gross
yields. The ledger includes the internal Mill-to-Cafe sale.

| Policies with Liang | Food from Mill / Cafe | City Food | Worked tile Production / Gold | Ledger transactions, Food / Production / Gold |
| --- | --- | ---: | --- | --- |
| Neither | 3 / 2 | 28 | 16 / 9 | 5 / 5 / 5 |
| Rural Crafts | 3 / 2 | 28 | 20 / 9 | 5 / 9 / 5 |
| Industrial Schools | 6 / 3 | 32 | 16 / 9 | 9 / 5 / 5 |
| Both | 6 / 3 | 32 | 20 / 9 | 9 / 9 / 5 |

Removing each policy reversed its effect. Sukritact's district panel reads
the native building yields and computes Other Bonuses as district yield
minus adjacency. The Quarter showed zero district Food throughout. Each
policy payment now targets the purchasing building. The ledger reads the
same active building effects once and invalidates its cached effects on a
policy change.

Check timing separately. Immediately after establishment the native building
totals still read 1 / 1 while the ledger had all four purchases. They caught
up on the policy recalculation. Direct FireTuner policy changes with City
Details already open also left stale rows. Reselecting the city after the
swap showed the correct values. Normal government-screen navigation was
not tested for that refresh delay.

## Industry and Corporation scaling

On 31 December 2026 a second DX11 game used the same seeds, CSC `4dad3b99`,
BBG 7.5.1, Monopolies & Corporations and the default removal of passive
M&C city bonuses. All five eligible producers passed. Each number below is
the increase **in each of three yields**. The worked plot gains Production
and Gold, and the building gains the listed yield.

| Producer | Material and plot | Building yield | Ordinary | Industry | Corporation |
| --- | --- | --- | ---: | ---: | ---: |
| Café | Wine 500 | Food | +1 | +2 | +3 |
| Textile Workshop | Cotton 1660 | Culture | +1 | +2 | +3 |
| Fashion House | Silk 1267 | Culture | +1 | +2 | +3 |
| Herbalist | Cocoa 1013 | Science | +1 | +2 | +3 |
| Alchemist | Silver 370 | Science | +1 | +2 | +3 |

The loaded database had no Bakers' base material among the valid Industry
resources. The Wind Mill and Water Mill stayed at +1 in each yield on Rice
Farms 1300 and 1843 throughout. Both failed the Industry eligibility check
as expected. This run gives no evidence for modded luxury mill inputs.

To repeat the check, buy the test plots normally. Record the building yield
with the resource unimproved. Use a Mine for Silver and Plantations for the
other four luxuries. Improve two additional copies of each luxury away from
the Quarters. Check `ImprovementBuilder.CanHaveImprovement` before using
`ImprovementBuilder.SetImprovementType` to upgrade each original plot in
place, first to an Industry and then a Corporation.

* At each tier, hold the improvement fixed and remove and restore the
  producer. Use the difference in UI plot yields to exclude the improvement's
  own output. Verify the worker in gameplay.
* In `PlotInfo`, compare `city:GetBuildingYield(buildingIndex, yieldType)`
  with the unimproved baseline. Stage 4 buildings already had one yield.
  For instance, the Café showed 1, 2, 3 and 4 Food across the four states.
* All seven producers recovered their exact payouts after each restoration.
  Clearing the improvements at the end restored every original plot and
  building value with the resources still present.

This turn-one test accelerated unlocks, population, construction and
improvement placement. It checked the transactions, leaving unit build
actions, Great Merchant consumption, capture and save/reload untested.

## October regression runner

The live QA runner is `project/tools/qa/smoke.py`. It drives Civ through the native
FireTuner bridge. On Shadow, leave any required desktop interaction to Henno.
Tests run in disposable games. They do not change Quarter acceptance gates.

**15 October 2026 trial:** native auto-start and material stacking passed. A real
tile-purchase event reproduced a stale adjacency bonus; gameplay fixes were
explicitly deferred by Henno. The full save/reload pipeline is not yet verified.
See [the bug report](gameplay-qa-findings-20261015.md).

## First regression slice

Start Civ VI at the main menu with a current installed CSC build, then run from
the repository root:

```powershell
python project/tools/qa/smoke.py --disposable-game --output "C:\Users\Shadow\Desktop\Codex\csc-qa-new-run"
```

Use a fresh output directory for a fresh run. The pipeline captures mod
preferences before selecting CSC alone, starts a new Gathering Storm game,
creates a Tailors district and three adjacent material sites, and asserts native
district Production changes of 0, 1, 2 and 3. It then removes/restores a resource
and purchases a prepared unowned resource tile through the native city command.
Repeated refresh must be idempotent. WorldBuilder ownership writes are silent;
they prepare the purchase test and are not treated as normal ownership events.
The fixture and its baseline are saved as game properties. Save/reload checks
reconstruct test helpers from source and read the persisted fixture; they do not
recreate it or explicitly refresh CSC before asserting the result.

The runner saves the fixture, returns to the menu, reloads it, repeats the native
assertion, captures logs, returns to the menu and restores mod/auto-start
preferences. The installed test package is retained. It uses the normal native
`Automation.SetAutoStartEnabled(true)` path, whose load-screen consumer runs after
the engine's load-complete event. It does not use the old environment-controlled
15-second LoadScreen patch.

`pipeline.json` records progress. A readiness timeout exits with code 20 and
records the missing state. Successful stages can be resumed with the same
command/output directory. An interrupted or failed action retains `in_flight`:
inspect its evidence before clearing that field. Mutations are never blindly
retried. A completed pipeline is a no-op when resumed; use a new directory for a
new regression run.

## Evidence and limits

- `results.json` records command outcomes; each command has a unique completion
  token and its own raw evidence file. Missing output cannot pass an assertion.
- `pipeline.json` must say `passed` to claim the full slice completed. Individual
  passing commands do not establish an end-to-end pass.
- The expected resource yields are literal design values, independent of CSC's
  count functions, generated modifiers and property bit values.
- Setup may force content into existence and explicitly refresh once. Subsequent
  mutations rely on normal engine events, with assertions in separate commands.
- The persisted baseline isolates district Production from fixed river bonuses.
  It does not establish correct delivery for building, plot, city or route yields.
- `save.json` records the original save path and SHA-256; the completed save is
  copied into the evidence directory. Dispatching a save alone is insufficient.
- Preserve `Database.log`, `Modding.log` and `Lua.log`. Classify known official
  frontend localization errors separately from CSC gameplay errors.
- The first slice covers material adjacency stacking and lifecycle only. It does
  not establish gameplay acceptance for an entire Quarter, visual quality,
  construction eligibility, compatibility mods, trade, Services or AI behaviour.

The gameplay/UI review package can be prepared using the existing
`project/tools/adjacencies/build_test_package.py` and
`install_test_package.py` tools. Use explicit Desktop/Codex output paths. The
installer preserves a full backup. Record its file hashes with the run; it reuses
installed cooked art, so it does not validate a new art cook.

## Expansion order

1. Customer population boundaries: 4/5/9/10/55, unequal producer/customer
   population, rounding each customer before summing, same-city transactions,
   multiple customers and suppliers, stale bit clearing.
2. Stage 2/3/4 local and bilateral building transactions, specialists, local and
   regional Amenities, service AND gates and persistent service structures.
3. Native trade-route lifecycle and Stage 3 + Stage 4 stacking; compare actual
   delivery with preview and supported UI breakdowns separately.
4. Wonder exact-plot placement, source stacking, removal/restoration, multiple
   Wonder construction orders and save/reload.
5. Unique replacements, M&C improvement tiers, settings and supported mod
   combinations. Record an explicit configuration matrix; unrun combinations
   remain untested.

Trace each case to the public design and contracted `runtime_scenarios`. Retain
offline Lua/SQL tests for fast feedback; native scenarios verify engine delivery
and normal event wiring. Force-refresh probes are diagnostic evidence, not
substitutes for normal event tests.


## Reload boundaries and native operations

After changing package action wiring, fully exit Civ before installing and
restarting it. A menu round trip can retain the previous manifest while reading
new SQL, producing a mixed configuration. Verify the expected current modifier
IDs and Database.log before accepting results.

Debug `CreateBuilding`/`RemoveBuilding` mutations are useful fixture operations,
but a failure that also reproduces on unchanged Bakers requires a normal native
purchase control before classifying a new gameplay defect. Use the
`producer_returns_native` group for material-return acceptance. Preserve failed
fixture observations separately; do not count them as passing native tests.

## Terrain-aware candidate planning (draft, not yet validated)

The read-only `project/tools/qa/plan_materials.py` searches existing owned cities
and the actual map. It does not terraform or place resources. Requirements name
the Quarter, material classes (or exact resources), and allowed improvements.
The planner checks passable land, native district eligibility, preserved
features, ownership and owning city, distance within three tiles, adjacency,
matching existing resources, and native improvement eligibility. It uses
backtracking to allocate distinct sites, so a flexible slot cannot consume the
only candidate for a more restrictive slot. The result includes coordinates,
terrain/features, river status, ownership, resource/improvement state and
rejection counts. It rechecks selected layouts before returning them.

The initial planner deliberately searches existing owned cities; it does not
claim to solve native city founding, native Builder operations, Wonder-specific
placement, or legal Industry/Corporation founding. No suitable arrangement means
an explicit blocked scenario, not permission to change the coastline. Candidate
feasibility is not a passing gameplay test.

The fixed-coordinate Tailors world and debug city creation are retired. Shared
helpers reject unaudited historical fixtures, water/impassable material sites,
illegal districts and improvements, and resource changes that do not fit the
existing terrain/features. The small material fixtures now request candidate
layouts. The old end-to-end smoke/full matrix still needs integration and native
validation before automated use resumes; do not treat it as ready to run.

**Execution status:** implementation draft saved; no offline or native tests of
these new planner/guard changes have run. Henno requested that automated testing
wait while he runs his own tests. Previously reported test counts refer to the
source before this terrain-planning draft.
