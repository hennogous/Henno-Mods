# Standalone Lite customer investment

13 December 2026 · Problems 2.1, 14.1 and 14.2

In the three [supplier games](standalone-lite-supply.md), the AI founded
30 of the 55 customer districts that Lite suggested repeatedly beside
working supply. Of those 30, it completed 29. Fourteen were founded on
a suggested plot. Investigate both the investment decision and the choice
of tile. Finishing a foundation looks like a smaller opportunity here.

| Customer | Repeated suggestions | Founded anywhere in city | Founded on a suggested plot | Completed anywhere in city |
| --- | ---: | ---: | ---: | ---: |
| Commercial Hub | 20 | 14 | 5 | 13 |
| Holy Site | 19 | 7 | 1 | 7 |
| Harbor | 7 | 4 | 3 | 4 |
| Encampment | 4 | 3 | 3 | 3 |
| Theater Square | 3 | 2 | 2 | 2 |
| Entertainment Complex | 2 | 0 | 0 | 0 |

The [reader](../../tools/native_ai/late_placement/lite_customer_investment_results.py)
counts each player, city and district type once. Require two different
turns with available, working-supply suggestions and the first by T220.
An exact placement matches any suggested tile up to foundation. A different
plot may still link another Quarter or yield more Faith, Gold or Science.
Compare ordinary yields and supplier loss before judging the placement.
In 19 of the 25 unfounded cases the city submitted another district and
no matching district from first suggestion through 12 turns after the last.
Two city names could not be joined to the contract log.

## Sarpsborg on 131226127

In the earlier `exchange19` game, the AI also had a Holy Site request from
Manage Great Person on T75. The ordinary Holy Site was founded on T96
and completed on T102. The Shrine finished on T107 and Incense Bearer
worked from T108. The Stave Church finished later. Compare the same
`supply1` save against itself to isolate an investment change.

In `supply1`, while Chichen Itza occupied the production queue, the AI
submitted Campus contracts on T97, T100 and T103 and Tailors on T106.
Its first choice after the Wonder was a Water Mill repair, followed by
Tailors. A city can nominate a different district while it builds a Wonder.

## What to test

The Windows Steam XP2 GameCore `4de40abf` at RVA `0x3df7a0` matches the
earlier Ghidra reference `324c51e9` at `0x3dfee0` for the relevant steps
in CalculateDistrictValues. The current pass checks the city's missing or
pillaged prerequisite district, accumulates positive building contributions
by district type, then adds a common value to positive plot entries
(`0x3dfb07`–`0x3dfb1a`, with special handling for row zero). A future
Shrine could make a Holy Site competitive across this city. Choosing a
specific tile still depends on the district's site comparison.

Keep the placement clues fixed. Record each owned legal alternative's
ordinary yields separately from CSC's private signals. Use native Faith
adjacency for mountains, woods, natural wonders and civilization-specific
rules. Count neighboring terrain to explain those totals without adding it
again. Retain the protection of critical suppliers.
