# Food Subsidies and specialist assignment

2 January 2027 · AI-C238 and AI-C239 · roadmap 14.3

## Implemented promotion with real Services

Both AI capitals worked more Holy Site slots with the subsidy. The return
is district-wide. Every worker earns +1 Food per active profession, capped
at +2. It remains worth checking the tiles workers leave and the city's
Food reserves before moving Reyna.

The follow-up used the same DX11 ruleset and seeds as the initial study,
with a temporary CSC package based on ccce3e04 plus the Food Subsidies
changes and Sukritact’s Simple UI Adjustments. The package used the installed
cooked assets. The separate Quarter construction changes were outside this
test. Local evidence lives in
`Desktop/Codex/CSC-Food-Subsidies-Implementation-20270102/suk02`.
The gameplay SQL and ArtProperties Lua SHA256 prefixes were
`B646B08B8E7C123C` and `65EDFE886D69D62A`.

### Citizen assignment

Requests 01–02 built a Holy Site, Shrine, Temple, supplied Herbalist and
supplied Tailor in each AI capital at players 1 and 3. Their Holy Sites
were plots 1421 and 430. Player 2 was too close to the test cities.
Both native Service observers and both grants were present. FireTuner
switched the promotion's city property on and off for these two AIs.
The game's regular citizen allocation saw the actual CSC specialist yields.
No orders or locks were placed. Governor selection and placement remain untested.

* **Two Services, requests 05–07.** Zero Holy Site workers on T2 became
  four per city on T3 and T4. Withdrawing the property took effect on
  the turn refresh. By T5 both sites were empty. Player 1 dropped from
  11 population to 10 after holding just 1.27 Food on T4. Player 3 stayed
  at 10 with 103 stored. Its earlier decline from 11 to 10 preceded treatment.
* **One Service, requests 10–16.** Pillage the Herbalist and keep the
  Sacristan. From zero each on T7 the sites reached 0 and 2 workers on
  T8, then 3 and 2 on T9. Withdrawal and a gameplay refresh immediately
  reduced Food by 3 and 2. By T10 both were empty and populations held.
  A flood paused UI playback on T8. Use gameplay observations for T9
  until the popup was dismissed before request 15.

**Matched T14 check, request 17.** Raise population by one and return it
to 12 and 10 respectively to trigger fresh assignment. Repeat without
the subsidy after each treatment. Both baselines reproduced exactly.

| Active Services | Workers before → during → after | Combined Food before → during | Combined Production before → during |
| --- | --- | --- | --- |
| Sacristan | 0 → 5 → 0 | 53 → 47 | 46.5 → 41.9 |
| Sacristan and Incense Bearer | 0 → 8 → 0 | 53 → 55 | 49.9 → 36.9 |

The second comparison follows Herbalist repair. Compare each treatment
with its own baseline. At +1 the five specialists collectively received
5 Food, yet the cities lost 6 net Food through reassignment. At +2 the
eight workers earned 16 gross Food for a net gain of 2. These are small
constructed cases. They establish responsiveness and a potential cost.

### Governor and interface checks

The human capital used the actual promotion in place on T6. One Holy
Site worker and three Commercial Hub workers added 5 Food, raising the
city from 23.32 to 28.32. Request 08 showed 2 and 3 Food on the respective
plots. The city, overview and report retained 14 buildings. Worked Tiles
went from a native 24 to a displayed 19 plus 5 from Food Subsidies.
Suk's FoodGrid parsed both rows before consumption, Amenities and Housing.
Unknown localized breakdowns retain their original total.

Request 09 tested two, one and zero live Holy Site Services as well as
Market pillage and repair. An open panel could miss a removal. The
CityPanel event refresh was loaded live in request 12. On T9, after
the flood, request 15 verified the open FoodGrid changed from +6 to +3
on Herbalist pillage, back to +6 on repair and cleared on reassignment.
The original city lost both subsidies immediately. The destination gained
+3 for its three Commercial Hub workers only on T14 (request 16).
The first launch had failed to create the internal buildings until the
temporary SQL column received an explicit alias. Use only suk02 for results.
The controller verified a clean exit, removal of the temporary package,
all 145 mod preferences and restoration of the six original autosave files.

## Earlier feasibility study

In three constructed AI capitals a native +2 Food per specialist changed
which plots citizens worked. The first AI turn with the bonus moved total
district staffing from 4 to 22. The later implementation above counts
distinct active Services within each eligible district.

## What was measured

Steam 26595377, DX11 Gathering Storm, Continents Tiny, game seed 18122601,
map seed 18122602. Official content with one temporary SQL diagnostic
only. CSC source reference 81ee8c8d. No gameplay or AI edits shipped.
The installed XP2 FinalRelease DLL had SHA256
`4de40abf7c739f53c1f3f825863ace84dc220e5a42d87620e56fceaf3fbd4dc8`.
This was a FireTuner observation, without tracing the loaded binary.

On turn 1 found the capitals at the starting Settlers for AI players 1–3.
Give each the two inner rings, a Campus, Commercial Hub, Holy Site and
Entertainment Complex, with two ordinary buildings each. Simulate an
active Service with a one-slot internal building in each. Add or remove
a separate zero-slot internal building at the host with a
`Building_CitizenYieldChanges` Food row. No worker orders or locks.
Read plot worker counts and city yields in gameplay, specialist rates
in PlotInfo. See [native specialist accounting](../research/mods/csc-observed-specialists-20261116.md).

On unchanged assignments of 0, 1 and 3 workers the city gained 0, 2 and
6 Food respectively, then returned to baseline on removal. An additional
Cathedral allowed four workers in each Holy Site. Removing +2 immediately
cost 8 Food apiece. A simulated +4 rate doubled the gross benefit to 16.
This models the risk of paying twice. It did not activate two real Services.

## Fixed-turn comparisons

Add a Granary, Sewer, Farms and Mines, with Apprenticeship and Feudalism.
Set population one higher then return to the target to trigger automatic
assignment under each rate. In order, use 0, 1, 2, 4 and 0. Both baselines
matched. Numbers are assigned workers across all three cities.

| Population per city | No bonus | +1 | +2 | +4 |
| --- | ---: | ---: | ---: | ---: |
| 9 | 0 | 6 | 13 | 27 |
| 13 | 4 | 10 | 23 | 29 |

At 13 with +2 the city counts were 8, 6 and 9. Combined displayed Production
fell from about 55 to 40. Total Food rose from 92 to 96 despite 46 gross
Food from subsidies, as citizens stopped working other tiles. At +2 the
Entertainment Complex attracted no workers. The other three types did.

## Ordinary AI turns

Without changing population or forcing reassignment, switch on +2 on T2.
T3 and T4 staffing was 8, 6 and 8. Removal immediately lowered Food to
14, 22 and 16 against consumption of 26. By T5 the first city had fallen
to 12 population and staffing was 0, 0 and 3. Stored Food was not recorded
before withdrawal. This is a risk case, not an estimate of starvation frequency.

Restore the first city to 13. A later +1 trial went from 3 to 9 specialists
on T6. Removing +1 left all three at or above consumption. With just the
Campus subsidised at +2, staffing there went from 0 to 3 per city on T8.
Removal cost 6 Food per city and all three remained above consumption.
These later turns have different tile and city conditions.

## Application and limits

Keep the Food visible to the native assignment decision even when a district
is empty. An after-the-fact payment based on worker count needs separate
AI testing. One marker per eligible district avoids multiplying the rate
by professions or suppliers. Clear it on loss of the last Service or governor.
Check pillage, repairs, replacements, save/load, locked workers, low Food
reserves and City Lights before adoption. The trial does not measure AI
promotion choice, governor placement or organic Service establishment.

Local evidence in `Desktop/Codex/CSC-Food-Subsidies-20270102`. Diagnostic
`stage/Workers.sql` SHA256
`d3b36ea70313167d66ac9cdd4bada7d8fe3cd84d1e529599fcdecf8fa596be54`.
See `test01/request-03` through `09`, `11` through `14` and `16` JSON and
replies. Request 10 used a UI-only reader in gameplay. Request 15 could
not place an unrelated slot in a Holy Site. Neither supplied the results.
The controller verified exit, package retirement and 145 preferences.
The one-turn autosave guard stopped on turns 2–9. After checking session
timestamps and rotated files, the nine-turn restore matched all six
original files by size and SHA256.
