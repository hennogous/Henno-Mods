# Food Subsidies and specialist assignment

2 January 2027 · AI-C238 · roadmap 14.3 · feasibility only

In three constructed AI capitals a native +2 Food per specialist changed
which plots citizens worked. The first AI turn with the bonus moved total
district staffing from 4 to 22. If Reyna gets this promotion, count each
eligible district once and test the loss of Food when she moves.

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
