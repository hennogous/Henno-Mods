# Standalone Lite investment benchmarks

## Integrated standalone Lite, sea1

The [pinned candidate](https://github.com/hennogous/civsupplychains/commit/34588f49)
combines weighted prices, earlier terrain previews, the two-site rule,
the lake check and the revised survey and terrain publication paths.
All comparisons below use the same T1 opening within the native profiles
and verified matching geography and starts for the CE-enabled Full arm.
Use `lite_investment_results.py` with the 15 December study's matrix
folder and `--arms stock current restore5 sea1 full`.

### Next integrated comparison, 17 December

The [links1 pin](https://github.com/hennogous/civsupplychains/commit/fe7d229e)
combines earlier buyer forecasts, the consolidated player demand reader
and lean1's grouped recovery prices. SQL and Lua are in the main mod.
Keep the T250 controls, opening saves and the six-yield UI preview.
Compare 131226137 first, then 121226117, 131226127 and 141226147.
Only the first two have both intermediate controls. Report the same
matched timing sample within each comparison.

The [customer reader](../../tools/native_ai/late_placement/lite_customer_investment_results.py)
groups the first buyer-before-seller forecast by the producer's city.
Use one opportunity per buyer city and district type, including missed
orders. The main comparison includes single offers. Count a Service
only when the original proposed seller supplied the actual customer.
Separately check the last available suggestion before the winning bid.
An early offer can be superseded, or arrive after the AI committed.

Keep the standard Farm preference and the ordinary single-site price
schedule. The earlier shared-input trial, the extra +18 preference for
redundant materials and the deduction on competing improvements are
separate experiments. No RHAI5, CE or plot analysis logging in links1.

### Four-map result, 16 December

All 20 games reached T250 on Small Continents at Online speed. The new
Lite improved both total and non-Storekeeper turns on three maps. Its
largest gain was Tailors Stage 3, up from 515 to 1,159. Bakers Stage 2
fell by 271 and Stage 3 fell by 236. The new mix brought more variety
and a modest overall gain. Full recorded no Apothecaries turns here.
On the two older Quarters, Lite and Full finished within 31 turns.

| Across four games per profile | Stock | Previous Lite | restore5 | sea1 | Full |
|---|---:|---:|---:|---:|---:|
| Service turns | 132 | 7,628 | 7,153 | 7,766 | 6,492 |
| Outside Storekeeper | 2 | 3,147 | 2,621 | 3,556 | 716 |
| Bakers and Tailors | 132 | 6,493 | 6,224 | 6,523 | 6,492 |
| Active Services at T250 | 1 | 59 | 62 | 63 | 55 |
| Owned viable Base at foundation / starts | 21/168 | 142/201 | 153/194 | 151/199 | 114/182 |
| Last Base lost to later decisions | 8 | 26 | 33 | 29 | 2 |
| T250 cities | 189 | 201 | 200 | 204 | 193 |
| T250 population | 2,015 | 2,307 | 2,376 | 2,405 | 2,216 |
| T250 Production per turn | 6,093 | 7,416 | 7,245 | 8,036 | 7,275 |
| T250 net Gold per turn | 1,581 | 2,283 | 3,444 | 3,521 | 1,808 |
| Mean seconds, 743 matched popup-free turns | 5.65 | 7.59 | 8.20 | 7.86 | 7.86 |
| T201–250 mean seconds | 10.24 | 13.99 | 15.68 | 14.76 | 14.06 |
| Maximum seconds | 22.80 | 28.51 | 28.39 | 29.11 | 26.89 |

| Seed | sea1 total | Change vs previous | Outside Storekeeper | Change vs previous | Mean seconds |
|---|---:|---:|---:|---:|---:|
| 131226127 | 2,619 | +111 | 1,386 | +176 | 7.43 |
| 121226117 | 1,175 | +105 | 594 | +391 | 7.41 |
| 131226137 | 2,152 | −190 | 1,039 | −249 | 8.93 |
| 141226147 | 1,820 | +112 | 537 | +91 | 7.69 |

Exact early customer placements rose from 13 to 22. The intended sellers
served 20/50 early opportunities for 1,828 turns, up from 15/48 for
1,392. Of 156 Quarters founded by T200, 145 finished within ten turns
and 155 by T250. Supplier survival deserves attention before adding more
pressure to finish foundations. Four Commercial Hubs removed the sole
Base within 20 turns of founding. Dams cost three links, other districts
seven, Wonders seven and harvesting eight. One harvest affected two
links. Eleven of the 29 affected Quarters had already operated.

The mean is 2.20 seconds above stock, 0.70 seconds beyond the initial
budget. These games include the cost of supporting different empires.
Compare late turns from the same save with tracing reduced and with
reviews skipped before choosing where to cut work. Test supplier
protection against actual alternatives and check customer placements
alongside losses.

### How much time passes between autoplay handoffs?

The original popup-free comparison keeps every interval except visible
interruptions, recovery boundaries and the interval beginning at each
five-turn controller stop. The interval **ending** at the stop can also
be slow. All ten longest intervals of the four-map `sea1` comparison
ended at a stop. The same was true for stock, previous Lite and Full.
Keep the original mean and peak. The additional `handoff_timing` field
in the [comparison](../../tools/native_ai/late_placement/lite_investment_results.py)
shows both portions of that same sample.

| Seconds across four maps | Stock | Previous Lite | restore5 | sea1 | Full |
|---|---:|---:|---:|---:|---:|
| Original 743 intervals | 5.65 | 7.59 | 8.20 | 7.86 | 7.86 |
| 563 interior intervals | 4.86 | 6.66 | 7.26 | 6.89 | 6.96 |
| 180 ending at a stop | 8.14 | 10.48 | 11.11 | 10.87 | 10.68 |
| Maximum interior | 16.42 | 21.03 | 27.01 | 20.22 | 18.53 |

On 131226137 the original `sea1` game took 22.53, 23.87 and 23.16
seconds for the intervals ending at T230, T235 and T240. In the
continuous T225–240 replay from its own save (`late-clock-trace`),
the corresponding intervals took 12.23, 13.67 and 22.51 seconds.
Only the last one ended at a stop. Some production rows differed after
the reload. Use the pooled split to judge ordinary play rather than
subtracting a fixed amount per stop. The gap over stock still exceeds
the initial 1.5-second budget in both portions.

### Which investment is missing outside the City Center?

Across the four complete maps, 37 of the 38 supplied Quarters with
a suitable completed customer beyond the City Center had both buildings
by T250. An additional 24 already had both buildings but lacked working
Base. Eleven of those 24 lost their final deposit to a district, Wonder
or harvest. Keeping an existing layout supplied can therefore preserve
both sides of a substantial investment.

| T250 census, operational Quarters | Previous Lite | sea1 | Full |
|---|---:|---:|---:|
| Operational | 187 | 188 | 168 |
| Working Base | 86 | 94 | 90 |
| Working Base and a completed mapped customer beyond City Center | 36 | 44 | 46 |
| Also supplied for the customer's stage | 28 | 38 | 29 |
| Also equipped with the paired buildings | 27 | 37 | 12 |

This is a stock of completed buildings at one turn. At T150, only
22 of 26 supplied opportunities in `sea1` had both buildings. Investing
earlier can still add turns. The [Base census](../../tools/native_ai/late_placement/lite_supply_history.py)
checks each functioning Quarter once. It requires the pair to match by
stage, enforces Specialty for Stage 4 and ignores research. Keep these
physical counts separate from the observed Service turns.

| Where the Base is missing in sea1 at T250 | Quarters | Both buildings for a customer beyond the City Center |
|---|---:|---:|
| Absent at foundation and now, no recorded last-deposit loss | 42 | 8 |
| Last deposit used for an ordinary district | 13 | 6 |
| Last deposit used for a Wonder | 6 | 2 |
| Last deposit harvested | 7 | 3 |
| Deposit still present, no working supplier | 16 | 1 |
| Other losses or no matching ownership history | 10 | 4 |

Of the 94 with working Base, 21 had a mapped district founded elsewhere
in the city after the Quarter, seven had one only earlier and 21 had
no such local start. One had an unfinished or damaged neighbor. The
remaining 44 had a suitable completed neighbor, including six that
needed Specialty. Continue testing early customer investment and
supplier protection before broadly increasing building prices.

### When does the first Builder job arrive?

In the four `sea1` games, 127 Quarters founded by T200 with viable
owned Base completed and remained with the founder through the tenth
turn after completion. Of these, **56 already had working Base when
they opened and 20 gained it within ten turns**. Six lost access and
45 waited longer. Of the 45, 31 eventually gained supply, 14 had no
observed return and 15 ultimately ran a Service for the founding owner.

The [Builder audit](../../tools/native_ai/late_placement/lite_builder_delays.py)
reads the four completed game directories as arguments. It follows
original owned, mapped Base plots from foundation through that tenth
turn. A reservation can be for a competing improvement on that tile.
Count each delayed Quarter once even when several jobs ran there.

| What the native Builder history shows on those plots | Delayed Quarters |
|---|---:|
| No reservation in the window | 23 |
| Found a Builder on every recorded lookup | 7 |
| Failed to find one on every recorded lookup | 7 |
| Both successful and unsuccessful lookups | 8 |

Ten of the 22 with reservations had one by completion. Lite had a
review during construction for 40 of the 45 delayed Quarters. In 31
of those the player never followed the Lite Builder preference during
construction. The preference affects the entire player, so test its
timing only on a real job where a worker is missing.

On 121226117 Valencia founded Apothecaries 1571 on T139 beside
pillaged Tea 1572. Madrid reserved that shared tile on T144, failed
to find a Builder and requested one at 298. Valencia took the contract
on T150, the same turn the Quarter completed. The supplier returned
on T197. Compare the T125 opening with an earlier Builder request on
the Valencia foundation.

**17 December, Valencia control and earlier Builder request.** Both
T125–158 games loaded save `ee71a8fcf56a`. The control used
`valencia125-retry` after the original attempt stalled before
advancing a turn. In the trial, Spain followed the Builder strategy
on T140 while Apothecaries 1571 was under construction. No Builder
was close enough on T140. Both arms had one nearby on T141.
Madrid reserved the Plantation on Tea 1572 at 297 and found a Builder
on T145. The improvement supplied Valencia on T150 in both runs.

The city production log and build queues were byte-identical across
the two replays. Both had 122 Service turns in total. The original
full-game delay to T197 did not recur in the control. Keep the existing
Builder timing and investigate cases where labor stays unavailable.

**Choose a case where moving the job could start a Service earlier.**
Qasr Ibrim on 131226127 finished Bakers 1690 on T82. The first Maize
reservation at 1764 after foundation came on T118 and supply began
on T125. The Mill only finished on T137. In Sarpsborg on 131226137
the Water Mill request arrived on T105, the Mill finished on T113,
the Plantation reservation followed on T117 and the first Storekeeper
reading came on T119. [Test the job separately](../../tools/native_ai/late_placement/lite_builder_window.py)
in Sarpsborg starting from T100. Compare the same native preference
when the producer can enter production, provided the Service research
and buyer are already in place. Keep the existing Builder weight.

### Sarpsborg prepared the Plantation while the Mill was pending

On 17 December, `sarps100-normal` and `sarps100-prepare` reloaded
the same T100 save `15bad0cd55d8` on 131226137 and ran to T122.
The trial advanced the existing improvement preference for Bakers
1501 while a Mill could be built and a working Granary was next door.
Norway adopted it on T100 and stopped on T117.

| Observed event | Control | Earlier job |
|---|---:|---:|
| First Plantation reservation on Bananas 1502 | T117, value 192 | T107, value 332 |
| Builder found on first reservation | No | Yes |
| Water Mill request | T112, value 498 | T112, value 492 |
| Mill complete and Plantation supplying Bakers | Pending at T122 | T117 |
| Storekeeper turns from this pair through T122 | 0 | 5 |
| All Service turns through the replay | 151 | 156 |

The trial found a Builder again on T109 and T112. The pair operated
on T118–122 and accounts for the entire difference. The original
continuous game had its first reading on T119. The five-turn gain is
relative to the reloaded control. The Mill itself also finished earlier
in the trial, so the exact contribution of Builder timing remains open.

The follow-up to `links1` extends this to authored single-Base exchanges
with known Service research, a complete healthy Quarter, a working buyer,
a missing producer the city can build now and a legal job. Working pairs
get first choice of a shared improvement signal. Track preparation
separately in [the strategy history](../../tools/native_ai/late_placement/lite_recovery_history.py)
and check subsequent cooldowns, repairs and actual supply in full games.

### Where a second Base paid off

Across all four maps, the 20 integrated Lite foundations with multiple
owned Base deposits produced 2,335 Service turns for their founding
players. That is 30% of total output from 10% of starts. Compare early
foundations separately so that every site has at least 100 turns to
develop. A producer can supply more than one operating link per turn.

| Owned viable Base at foundation | Founded by T150 | Ever operated by T250 | Service turns from those starts |
|---|---:|---:|---:|
| None | 15 | 0 | 0 |
| One | 77 | 38 | 4,785 |
| Two or more | 16 | 15 | 2,278 |

The [comparison tool](../../tools/native_ai/late_placement/lite_investment_results.py)
reports this under `foundation_mix`. Previous Lite converted 15/17 early
multi-Base starts for 1,778 turns. Full converted 17/29 for 2,176.
Keep single-Base sites viable. Most output still comes from those sites.
Of 48 integrated Lite starts lacking owned Base across the entire game,
45 had no adjacent Base deposit, two had an unclaimed one and one had
only foreign supply. None subsequently operated for its founding player.

Dumfries on 131226137 is a useful test of competing industries.
Lite repeatedly suggested Tailors on 1578 from T94, including T149
with a projected +12 private points. The T149 Apothecaries request
at 2,038 won, and on T154 the city used that very tile for Apothecaries.
The six neighbors included two owned Cotton Plantations and no
Apothecaries Base. Of the five unsupplied starts with two or more
Base deposits for a different industry, four already had that other
Quarter in town. Only Dumfries presents this direct choice. Check its
actual private yields, legal alternatives and contract from T125.

The [multi-Base experiment](../../tools/native_ai/late_placement/lite_redundant_site.py)
uses the original vocabulary. It prefers an existing +18 expression
for an eligible site with two or more owned Base deposits if the lead
is at least 12 and the expression uses at most five flags in the solver
(the blanket penalty counts as one). Other supplied sites can then earn
at most +6. The ordinary solver still rejects any reward on a weak site.
The control's preference for +12 remains for single-input sites. Cache
the second-input threshold separately because an already improved
deposit can tie the local rank of two raw ones. The saved-turn comparison
is restricted to Dumfries and runs only if the control reproduces the
Apothecaries foundation on 1578.

### When the wait grows

The same five profiles and 743 shared intervals as the four-map table.
Each time is a mean in seconds. City and population counts are means
across maps for the original AI seats at the end of the band.

| Turns | Intervals | Stock | Previous Lite | sea1 | Full | Cities, stock / sea1 | Population, stock / sea1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–50 | 156 | 2.19 | 2.57 | 2.82 | 2.57 | 12 / 10.75 | 57 / 50 |
| 51–100 | 151 | 3.52 | 4.54 | 4.69 | 5.24 | 23.5 / 22.25 | 165.5 / 168.75 |
| 101–150 | 145 | 5.20 | 6.99 | 7.06 | 7.49 | 31.5 / 31.25 | 279.25 / 291.75 |
| 151–200 | 147 | 7.46 | 10.35 | 10.47 | 10.46 | 38.5 / 41 | 402 / 449.75 |
| 201–250 | 144 | 10.24 | 13.99 | 14.76 | 14.06 | 47.25 / 51 | 503.75 / 601.25 |

The delay already reached 0.63 seconds in the first band with fewer
cities and citizens. By the middle band sea1 cost 1.86 seconds extra
at nearly equal city counts. Late turns include larger empires,
so keep stock play fixed when testing the cost of 15 additional yield
columns. Compare decision records before using that result to choose
a smaller signalling scheme.

### How often can an earlier producer forecast help?

Across all four `sea1` games, Lite found **59 supplied openings by
T150** with a strong site signal and no recorded second building
offer. In 31 cases that city never founded the proposed industry.
Nineteen of those cities submitted a different district type within
the next twelve turns. Tailors accounts for 18 of the 31 misses.

| Industry | Early openings | Founded in that city | On the first site | Operated any Service | Operated on first site |
|---|---:|---:|---:|---:|---:|
| Bakers | 19 | 10 | 7 | 9 | 7 |
| Tailors | 27 | 9 | 7 | 4 | 3 |
| Apothecaries | 13 | 9 | 6 | 3 | 2 |
| Total | 59 | 28 | 20 | 16 | 12 |

The [opening screen](../../tools/native_ai/late_placement/lite_opening_window.py)
counts the first qualifying review per owner, city and Quarter type.
Require a post-arbitration offer of at least +12, a margin of six
or more and a chosen layout or existing customer. The recorded plan
score must exceed the maximum attainable without working supply.
These are candidates for the local queue check. Some producers can
still be locked. Service counts include any of that Quarter's buyers
for the original owner through T250.

For a separate Tailors check, use `audit` through T175, limiting
the industry to `DISTRICT_CSC_TAILORS_QUARTER` and the technology
to `TECH_CONSTRUCTION`, the Textile Workshop's prerequisite in the
pinned gameplay definition. The first qualifying review after the
player owned Construction yielded 22 opportunities. Six cities
started Tailors, four on the proposed site, and two ran a Service.
Only one operated on the initially proposed site.

**Test in Teotihuacan.** On 121226117 the AI proposed Tailors at
1917 on T102 and T112 beside the Cotton Plantation at 1843. It had
already requested Apothecaries on T100. A new Apothecaries contract
arrived on T112 and won that tile on T118 with neither material.
Replay T100–120 with the same +12 site price in both arms. Let the
earlier Textile Workshop forecast renew at the T112 review only if
the city still meets the site and supply tests.

**17 December, Textile Workshop result.** `teoti100-normal` and
`teoti100-seller` loaded save `7026d0c902c5`. The test passed the
working-input and site checks on T102 and T112. The ordinary +48
forecast altered 352 Tailors rows and 16 Workshop rows out of 3,700
matched readings. Every other captured value agreed. The change
reached all 22 Tailors sites on each turn from T102 through T117.

| T112 decision | Normal | Earlier Workshop |
|---|---:|---:|
| Tailors on Cotton-adjacent 1917 | 680.32 | 988.73 |
| Next owned Tailors site, 1991 | 551.20 | 859.61 |
| Apothecaries on 1917 | 1,293.02 | 1,293.02 |

Both trees decoded Apothecaries and reserved 1917 at T112. Both
submitted contract 1828 at 1,293. The city completed Mont St. Michel
on T118 and selected a Builder for the district task. Neither replay
recorded a new Quarter foundation through the T120 endpoint. The T118
Apothecaries placement above belongs to the continuous game.

Test the existing +144 grade in this replay only. The T112 price
gap after the first offer was 304.29. The stronger seller forecast
also benefits other sites. Check the winning type, actual plot and
whether production moves beyond requesting a Builder before using
this approach in a candidate.

### Which half of the proposed pair comes first?

Across the four sea1 maps, 54 two-site plans got their Quarter on
the proposed plot first. **Only one got the customer there first.**
The [layout reader](../../tools/native_ai/late_placement/lite_exchange_results.py)
follows each plan while its two footprints remain current. A revised
plan starts a new observation. This is a narrower question than
counting every adjacent district in a completed game.

| What happened after those 54 Quarter starts | Plans |
|---|---:|
| Kept the same two footprints into the customer review | 35 |
| Also issued a customer cue for that plan | 19 |
| Both founded during that continuous plan | 6 |
| Later operated a Service on that exact handoff | 5 |

Following the original Quarter even after replanning, 16 received
the intended district type next door. Ten used the originally proposed
plot and six used alternatives. Twelve went on to operate an exchange
for 882 Service turns. Allowing a customer to move to a good adjacent
alternative matters.

**The reverse order still has a weak signal.** All 347
`CSC_LITE_CUSTOMER_INVESTMENT` records with basis `layout` used
one raw point and no weight upgrade. These represent 86 different
map, player, city and customer-type combinations. Of the 347 reviews,
301 reported the host available and 46 anticipated an opening slot.
The existing upgrade requires an established Quarter with working
supply. A customer in a proposed layout cannot qualify under that rule.

On six customer-first starts the last spatial review strictly before
the winning request proposed that customer as part of a two-site plan
within 12 turns. Only Ålesund's Encampment matched the proposal.
In Meroë on 121226117 the AI received the same Holy Site cue at 1614
on T39 and T43 alongside Tailors 1540. Contract submission came on T45.
The AI founded the Holy Site at 1763 on T47. The same choice appeared
in balanced1 and lean1. In Antananarivo on 141226147 the T146 plan
was Tailors 1990 and Holy Site 2064. The T147 Holy Site request won
2212. The AI then built the suggested Tailors on 1990 beside a working
supplier. Check the T147 review and reservation before attributing
this miss to price.

The [Meroë diagnostic](../../tools/native_ai/late_placement/lite_customer_price_trial.py)
compares T25–49. Reuse the solver's one-point expression at weight
six only for an actual working input and the selected local layout
with no better owned site on *any* ordinary yield. Preserve native
rounding and frontier checks. Keep sales, production priorities and
the established seller's top weight out of the treatment. This
experiment is separate from the pinned links1 games.

### What happened to the 54 Quarter-first layouts?

The [follow-through audit](../../tools/native_ai/late_placement/lite_pair_followthrough.py)
follows each physical Quarter after replanning. Count the intended
district type on any adjacent plot of the founding empire, even across
city borders. Otherwise check the original planning city's production
log. A neighboring city can own a future footprint. A missing request
in the planning city therefore warrants a look at ownership and capacity.

| Outcome on four sea1 maps | Layouts |
|---|---:|
| Intended customer founded next door | 16 |
| Planning city already had that district elsewhere | 2 |
| Planning city built it elsewhere later | 5 |
| Planning city requested it but never founded it | 2 |
| No new local district request after Quarter foundation | 28 |
| Ambiguous city name | 1 |

Twelve of the 16 adjacent pairs operated for 882 Service turns. Of
the 28 without a new local request, 13 Quarters started by T150 and
19 had a working Base at some point. Eleven produced a Service with
another buyer. Follow the intended buyer separately from the total
return on that Quarter.

Of these 28, 17 received a signed site cue next door. Eleven got one
for an available host with working supply from the planned Quarter.
Five passed the higher confidence test at least once. Each of those
five also had the empire's native district preference active at the
end of a qualifying turn. Only Iken had a matching future buyer forecast.
Compare this group against links1 before adding more placement weight.
The [Tenochtitlan example](#tenochtitlan-already-preferred-the-intended-hub-site)
shows why the original district reservation matters as well.

### How often would another spatial clue help?

The [miss audit](../../tools/native_ai/late_placement/lite_customer_misses.py)
counts one case per map, player, city and district type with at least
one unsuccessful signed search. The two balanced1 maps logged 150
misses on 62 different targets in 50 cases. Of these, 24 never founded
the district and 18 received another site offer in the same or a later
review before the winning request. Four last misses were over 12 turns
old, one came too late, and one target lost to a naturally better site
on a subsequent review. Two nearby decisions merit inspection.

* Tenochtitlan on 131226137 missed an Entertainment Complex on 2058
  on T102. It requested that district on T103 and used 2130.
* Chalco on the same map missed an Encampment on 1466 on T147.
  The request came on T157 and the city used 1540.

This screen measures potentially missed placements. Another clue
could also attract a request where none existed. The same screen
leaves two of 79 cases on four sea1 maps and four of 49 on two
lean1 maps for inspection. Keep the current search budget while
testing customer-first pricing. Record Appeal in detailed short
surveys only. It can change with nearby construction or clearing,
making a signed pattern less reliable between reviews.

### Where the unsupplied starts came from

The [contract audit](../../tools/native_ai/late_placement/lite_supplier_contracts.py)
with `--unsupplied` joins each of the 48 `sea1` starts without an owned
viable Base to the first submission of its winning request. A survey
on the same turn can be too late. Keep the strictly earlier window
alongside the most recent one.

| Latest survey up to and including submission | Starts | Same category on an earlier turn |
|---|---:|---:|
| Strong no-Base penalty | 24 | 17 |
| Ordinary penalty | 8 | 4 |
| Solver identified a supplied site | 10 | 7 |
| Layout rejected | 3 | 3 |
| No usable pattern | 2 | 1 |
| No survey yet | 1 | 0 |

**All 16 without a strictly earlier review were in cities founded one
turn before submission.** Fifteen of them had a review on the request
turn itself. Test whether a stronger price changes that first contract
before adding a new settlement callback. A faster periodic scan could
still miss the city's entire first production window.

**First request replay.** On 131226127 Huexotla settled T126. On T127
the plan priced Bakers at +12 private units on 2545 beside a Wheat
Farm at 2619. The city submitted contract 2461 for Tailors at 807 and
founded it on 2545 on T128. That Quarter had no Base or Specialty.
The [timing trial](../../tools/native_ai/late_placement/lite_first_request.py)
uses the same T125 save (`d1ed6ae2522c`) and surveys both districts.
The normal replay and a second with an extra publication at the end
of T126 both produced the same Tailors request at 807 and the same
foundation. The early replay logged the requested Bakers pattern on
both turns. At T127 the preview at 2545 read +15 private units for
Bakers and −5 for Tailors. The normal customer, building and supply
checks stayed in place.

The third replay withheld only the T127 Quarter placement signals.
The Bakers preview fell from +15 to +3. Tailors rose from −5 to +1
and its submitted value rose **from 807 to 921**. The same city still
founded Tailors on 2545. The ordinary pass had therefore already
affected the first bid by 114. Leave the extra founding callback in
the diagnostic tool. The replay makes a stronger case for testing
how competing industries price a good site than for running the same
survey twice.

**17 December, Huexotla plot prices.** With the ordinary review
the city analysed the same site, 2545, on three consecutive turns.
The [native plot log](#reading-native-scores-in-short-replays) shows
the price gap directly.

| Turn | Bakers | Tailors | Decision |
|---|---:|---:|---|
| 126 | 432.93 | 791.40 | City founded |
| 127 | 654.50 | 807.28 | Contract 2461 for Tailors |
| 128 | 1,095.20 | 891.96 | Tailors selected and founded |

In the matched replay with only the T127 placement signals omitted,
the T126 values matched. On T127 Bakers scored 551.87 and Tailors
921.23. The normal publication raised Bakers by 102.63 and lowered
Tailors by 113.95. That closed **216.58 of 369.36 points (59%)**
on the first decision. On T128 without the publication, Tailors still
led 1,015.96 to 924.38. The difference between turns in the normal
game includes changes unrelated to the publication.

The city had a working Wheat Farm at 2619 and the Bakers pattern
gave 2545 a six-point margin over its closest predicted alternative.
The Tailors strategy was never active for that player. The Bakers
strategy started on T127. Across all four maps, 18 of 48 unsupplied
starts had a matching player preference active before their winning
submission. Two of 48 had both the ordinary terrain deduction and
a different supplied Quarter proposed on that exact site. Neither
had the unsupported Quarter's preference active beforehand.

Test a spare Stage 2 building forecast on the T127 proposal. Use
the chosen layout's observed working input, the seller's normal
unlock tests and the existing city forecast slot. Keep other
investments ahead of this offer. Confirm the physical winning plot
because the forecast can help that Quarter anywhere in the city.

**Result, 17 December.** `plot-first125-seller` issued the Water Mill
forecast on T127. All 333 matched Quarter plot rows, including invalid
sites, were identical to `plot-first125-normal`. The two independent
producer rows on 2545 were both unavailable at −9,999. Both games
submitted Tailors at 807 and founded it on 2545 on T128. Keep this
separate from the positive Shrine and Market forecasts on vanilla hosts.

The [next site trial](../../tools/native_ai/late_placement/lite_first_request.py)
uses a spare threshold on the intended Quarter itself. On T127 only
2545 among four owned and five frontier options had Woods next door.
One whole unit at weight 18 tests whether the observed gap of 152.78
can close through that exact site. The previous +12 raised Bakers by
102.63. A proportional response would add 153.95, close enough to test
directly. The screen uses the selected layout and working supply, rejects
an unknown neighbor or matching rival, and leaves the original signs in
place. Teotihuacan's recorded T112 field of 22 sites had no such unique
terrain or feature threshold. No extra rule goes into the pinned series.

Across the four `sea1` games, the [winning-request audit](../../tools/native_ai/late_placement/lite_supplier_contracts.py)
found another Quarter's published supply plan in the same city for
18 of 48 unsupplied starts. Six chose the very tile proposed for that other
industry. Tailors had the alternative plan in four cases, Bakers
and Apothecaries in one each. In the two `balanced1` games seven of
25 unsupplied starts had another proposal and two used its exact
tile. Use the latest post-arbitration plan in the 12 turns ending at
submission. A withdrawn plan does not count. Five of the six matches
in `sea1` were on the submission turn, so only the replay above
establishes how much one such signal changed a bid.

**Where a first review could land.** REA identified the installed
XP2 binary as `4de40abf`. Ghidra's reference `City::Placement::Set`
(144c50) maps to installed 144c40. On the founding path it calls
SetDistrictType, ChangePopulation, Culture and Citizens setup, then
CityBuild::DoFoundCity (call at 145097) before StartingBuildings
(1450bc). The AI function (reference 3e2030, installed 3e18f0)
calls DoOffTurn, WaitForJobs and AnalyzeTerrain in sequence at
3e1ca8, 3e1cbb and 3e1cc3. DoOffTurn (3e1e50) can submit City
Analysis at 3e1f6e after its readiness checks. All numbers are RVAs.
The installed calls occur in the same order as in the reference.
This identifies an earlier opportunity for plot analysis. The game
can deliver Lua events later. Check the first callback that actually
sees a usable City Center, population and starting ring before
considering another scheduled review.

Eight of the ten solver targets had an associated supply plan.
Six of those eight went to other sites, including Zaragoza on 131226137
(Tailors 2339 instead of 2563). The other two illustrate why counting
exact site matches alone can be misleading.

* Malinalco, 131226127. The T38 plan linked Tailors 2690 to Sheep
  2691. A Wonder occupied 2691 on T40, the turn of the Tailors request.
  The Quarter eventually went to 2690 on T56.
* Selkirk, 121226117. The T221 plan linked Bakers 2782 to plot 2856.
  The opening map had Flax on Plains there. The T222 foundation census
  reported empty Coast on 2856.

#### Losing the sole Base before a Quarter exists

The [supplier audit](../../tools/native_ai/late_placement/lite_supplier_contracts.py)
with `--prospective` follows a current plan only when the same survey
identified its *sole* Base. Stop at withdrawal, a new plan or any
foundation on the Quarter site. Count same-player harvests or district
placements on the input within 12 turns, including neighboring cities.
After a loss, look for the proposed industry in the selling city.

| Build | Maps | Plans losing sole Base | By T150 | Same industry later founded | On original plot |
|---|---:|---:|---:|---:|---:|
| sea1 | 4 | 28 | 9 | 2 | 1 |
| balanced1 | 2 | 12 | 2 | 0 | 0 |
| lean1 | 2 | 8 | 3 | 1 | 0 |

Malinalco was the only case where the original Quarter followed
through on the now unsupplied plot. The greater cost may be viable
plans that never got another chance. Of the nine early sea1 losses,
three went to Wonders, two to other Quarters, two to Hubs, one to a
Campus and one to an Encampment. Prioritize a specific competitive
alternative when a useful buyer can go beside its proposed supplier.
Avoid tying up every provisional deposit as a standing reservation.

### Which district actually took the last Base?

The [contract audit](../../tools/native_ai/late_placement/lite_supplier_contracts.py)
joins the plot that changed to the district owner's city, the selected
contract on its foundation turn and the first submission of that contract.
Run it on each `lite-standalone-sea1-t250` directory. All 14 district
losses had a completed spatial review strictly after the Quarter appeared
and before submission. This leaves an opportunity to change the decision
without running more reviews. A review alone cannot show whether a
specific district was eligible yet.

| City and seed | Lost tile | Quarter founded | Last review | Winning request | District placed |
|---|---:|---:|---:|---:|---|
| Haddington 131226137 | 1803 | 83 | 84 | 86 | Hub 88 |
| Tenayuca 131226137 | 1763 | 78 | 87 | 88 | Hub 93 |
| Kerma 131226137 | 643 | 75 | 88 | 89 | Hub 90 |
| Tenayuca 121226117 | 2431 | 204 | 206 | 208 | Hub 210 |
| Atzcapotzalco 121226117 | 2365 | 166 | 199 | 201 | Theater 205 |

In seven of 14 cases a signed penalty had targeted that same tile for
a different district at some point before the winning request. These
traces record changes to an offer. Check active values in replay before
inferring what reached Civ. In Kerma the solver found a five-term penalty
against the Entertainment Complex on tile 643 and repeated that search
on T88. In Tenayuca it tried to protect tile 1763 from a Hub on T81, 83
and 87. Tile 1837 matched its ordinary adjacency, but the solver could
not isolate 1763. Check both the reuse of an existing pattern across
eligible hosts and the sites that defeat isolation.

The [two-host replay](../../tools/native_ai/late_placement/lite_shared_guard.py)
tests whether one exact search can serve two districts. Both must have a
safe owned alternative within one ordinary point. The second district
must give exactly −1 private unit at the same supplier and zero on every
other candidate, including the frontier. The ordinary publisher retires
both sets of terms together. The overlay logs admission, candidates and
reuse. Verify the change in the rival previews and final plot separately.
This is a diagnostic outside the mod. On the four maps, 155 of 281 such
searches produced an expression. Only 54 changed the published deduction.
Revalidating an existing exact expression is another option if the Lua
clock identifies that pass as expensive.

### Three Hubs and a Theater, 16 December

The T75–97 replay of 131226137 (`three-hubs-sea1`) reproduced all
three losses. The risky river sites showed +2 Gold while the Quarter was
under construction, then +3 Gold and one private adjacency point after
completion. Each city had resource-free land with +2 and no private bonus.
Contract IDs changed on reload. These are the replay's readings.

| City | Lost Base | Clear plot | First +3 reading | Hub request | Founded |
|---|---|---:|---:|---:|---:|
| Haddington | Bananas 1803 | 1727 | T85 | T86 at 966 | T87 |
| Tenayuca | Cattle 1763 | 1837 | T88 | T88 at 500 | T93 |
| Kerma | Flax 643 | 642 | T81 | T89 at 690 | T90 |

Tenayuca illustrates why a longer search can still fail. Cattle 1763 and
frontier 1691 each had four Plains, two Grassland and three Rainforest
neighbors. Every signed sum using only those terrain and feature counts
will agree on both sites. Their river access differs. The existing
six-term terrain and feature search exhausted 2,626 combinations on T81
and T83, then reused the miss on T87. Kerma had a different issue.
Its exact solution for 643 targeted the Entertainment Complex on T83,
T85 and T88.

The `three-hubs-guard` replay validated those same five terms for the
Commercial Hub on T83, 85, 88 and 90. Plot 643 showed −1 at weight six
in the Hub preview, alongside +3 ordinary Gold and the standing private
point. The T89 Hub request disappeared. The AI now proposed an Aqueduct
on T85 at 369, founded it on 643 on T90, and submitted a Hub at 838
on T96. Both games lost the supplier on T91. A change to the district
winner is insufficient here. Check whether another legal water connection
exists before extending any penalty to an Aqueduct.

The `kerma-water` replay resolved that question. Kerma had two legal
Aqueduct plots at the start of T75, 717 and 643. The Bakers foundation
on 717 left **only Flax 643** from T76 until the T90 Aqueduct. The +2 Hub
alternative 642 never qualified for an Aqueduct. Preserve the city's
water option. The earlier Quarter choice is where another layout or
backup supply would need to make the difference.

On 121226117, the T200–208 Atzcapotzalco replay reproduced the loss of
an operating Dockmaster. Flax 2365 offered +1 Culture and one private
point. Legal alternative 2441 beside the Quarter had zero Culture and
one private point. The Theater request arrived on T201 at 1,410 and
took the Flax on T205. Dockmaster was active through T205 and absent
from T206. A fresh test needs the earlier T175 checkpoint to cover
the last pre-request review on T199.

**Matched T200 result.** The extra review preserved the original failure
in `theater-200-control`. In `theater-200-guard`, the Holy Site, Commercial
Hub and Theater Square all qualified for a deduction on Flax 2365. The
two-host limit left the Theater out. Both games submitted contract 4288
at 1,410 on T201, placed the Theater on T205 and lost Dockmaster at T206.
The [six-term replay](../../tools/native_ai/late_placement/lite_shared_guard.py)
shared the two-term deduction across all three eligible hosts. Each host
needed its own competitive alternative. The rounded deduction had to
be exactly one private unit on Flax and zero on every other legal site.
The saved term limit stays at six. Of the 54 changes to a signed supplier
deduction on the four maps, 35 used one to three terms, short enough for
at least one reuse if another district independently passes its checks.

In `theater-200-six`, contract 4288 changed to a Campus at 1,391 on
T201. It went to 2368 on T205. The Farm on Flax 2365 was still intact
and owned on T208. The Dockmaster at Tailors 2440 and Harbor 2513
operated on T201–205 in both arms. Protecting the Farm therefore saved
a supplier and added zero Service turns in this replay. The Seaport
finished on T205 in the new arm.
Both arms requested a one-time city survey on loading T200. In normal
play the second and third hosts can share a fresh survey without any
additional search or change to the review schedule.

**Integrated replay, 17 December.** `theater-200-core` reproduced the
Campus bid, placement and intact Farm. The partner census resolves the
remaining question. At T205 both partners and buildings were healthy.
At T206–208 the Tailors Quarter and its Textile Workshop both reported
pillaged. The Harbor, Lighthouse and new Seaport remained intact.
The hidden Service building was still present while the physical
Dockmaster link was absent. The city put Production into the Campus
on T206 and T207. Lite's `sourceReady` excludes a pillaged Quarter,
so any building repair must follow the district repair.

**Priority check.** Screen the ten 25-turn censuses per map for completed
Quarters still with their founding player that had operated before the
census. Among 337 such observations on the four `sea1` maps, 52 lacked
a working Base. Only four had a pillaged Quarter, all four also lacking
working Base. In 167 observations on the two `balanced1` maps, 32
lacked working Base and one had a pillaged Quarter. The samples can
miss short outages and count persistent losses repeatedly. Keep the
Dockmaster case as a district-repair fixture. Prioritize input retention
over additional district repair logic for now.

### A cheaper distinction than terrain alone

The three Hub losses in the T75 replay shared a useful property. On
the last pre-request survey the supplier had two adjacent districts,
including the Quarter foundation. The alternative had fewer. Counted
from the plot survey, these are physical neighbors. Check the actual
private yield separately as the Quarter finishes.

| City and turn | Supplier / neighboring districts | Clear +2 site / neighbors | Other sites reaching two |
|---|---|---|---|
| Haddington T84 | 1803 / 2 | 1727 / 0 | 1951 at +0 |
| Tenayuca T87 | 1763 / 2 | 1837 / 1 | 1839 at +0 |
| Kerma T88 | 643 / 2 | 642 / 1 | None |

Adding river access to the exact Tenayuca search still found no
solution after 2,952 combinations across 27 sites. Try a single
[negative district pair](../../tools/native_ai/late_placement/lite_district_pair_guard.py)
on the three-city replay. Require an alternative within one ordinary
point and allow the same deduction only on strictly inferior sites.
Preserve active customer offers. The two +0 sites were themselves
potential customers, already passed over for better natural adjacency.
Check those choices again after completion. Count frontier plots as
if acquired, since their district adjacency can switch on at purchase.
The adjustment only deducts, so a change of ownership cannot give a
positive award elsewhere. A stronger competing district could still win.

**T75–97 replay, 131226137.** All three original Hub requests went
away in `three-hubs-pair`. The control and treatment used the same
T75 save (`60700d058f41`). Two suppliers survived through T97.

| City | Control | With the district-pair deduction |
|---|---|---|
| Haddington | Hub on Bananas 1803 T87 | Bananas online T91. Storekeeper active T92–97, six additional readings. |
| Tenayuca | Hub on Cattle 1763 T93 | Aqueduct on 1837 T93. Cattle 1763 stayed clear. |
| Kerma | Hub on Flax 643 T90 | Aqueduct on Flax 643 T90, the only legal water site. |

The integrated replay `three-hubs-livecount` repeated all three
outcomes with the district completion and ownership checks in place.
All 82 control link-turns were present. The same six Haddington
Storekeeper turns brought the total to 88.

Use the deduction only on a mapped customer about to take a last
Base. Keep the existing lighter terrain guard first. Read both the
supplier and the free alternative. Spare active customer offers, reject
alternatives more than one ordinary point behind, and require any other
affected site to be strictly weaker than both. This rule entered the
standalone source after the `price12` benchmark was pinned.

**When the pair counts.** The Tenayuca rule went up on T81. The preview
for Cattle still read zero through T87. Bakers completed during T87.
The T88 preview read −1 on the six-weight yield, +1 on the standing
private yield and +3 Gold. Haddington showed the same transition at
T84–85. The map already reported both adjacent district types during
construction. The generic count for present map conditions checks owner,
completion and the district definition's InternalOnly flag. A separate
native projected-placement list can contribute a simulated district.
Keep planning around the foundation and check the live score separately.

The [engine trace](https://github.com/hennogous/civ6-ai/blob/739f9c9/references/engine/findings.md#ai-n204)
exposed an overcount in both Quarter and customer clues. Standalone
Lite had counted foreign districts, internal districts and unfinished
foundations equally. The new survey keeps completed and pending own
districts separate. Test a positive rival against its possible future
count. Credit a cancelling deduction only for districts already counting.
Do not base a positive target price on a fluctuating count. Pre-arm
standalone deductions such as the two-neighbor supplier check, which
can only become more protective when a district finishes. Recheck
completion on the next city review, including after reload. The
economic planner can still see the future customer.

### Cost of dormant rules, T225–240

On 131226137 the quiet pin attached 2,703 extra historical terrain rules
across 53 AI cities in a separate replay. Native readback verified zero
subjects. Both games produced the same 1,497 city production rows and
210 physical Service readings. Across 12 matched popup-free intervals,
mean time rose from 13.609 to 14.443 seconds. Eleven intervals ran slower.
The median paired increase was 0.720 seconds. The Service observer added
0.013 seconds and the Lite review itself added 0.086 seconds on those
same intervals. Retaining many unused bindings can matter. The effect of
removing a smaller number still needs a direct comparison, as the
visible-only experiment illustrates.

### Cost of registered yields

The same T225 quiet build with 12 empty yield types (42 total instead
of 30) averaged **15.979 seconds versus 13.609**. All 12 common
intervals were slower. The paired median increase was 1.989 seconds.
The [timing comparison](../../tools/native_ai/late_placement/lite_clock_comparison.py)
matched all 1,497 city production rows after removing only the extra
zero-valued test columns, and matched all 210 physical Service readings.
Offline binary analysis may have overlapped the first 26 seconds.
Excluding the first two intervals (`--first 228`) increased the gap
from 2.371 to 2.462 seconds. Test a real reduction before extrapolating
to an eight-Quarter configuration.

The [recovery experiment](../../tools/native_ai/late_placement/lite_recovery_pool.py)
preserves the twelve authored Quarter–improvement edges but gives them
five signals, one per improvement. The same local readiness check triggers
each request. Simultaneous requests for the same improvement use one
strategy and one weight. Check possible misallocation to unrelated
Quarters, especially for Farms. A shared signal can affect another
city even if that city never requests a repair.

After Shadow restarted, the quiet control reproduced every production
row and Service reading. The 12 shared intervals averaged 13.497 s.
The five-job trial (23 yields in total) averaged 13.234 s. Nine intervals
were faster, with a median difference of −0.589 s. The first changed
production record was a Builder request, 6073, on T227. Its value rose
from 169 to 267. The shared Farm strategy was active for player 2,
who previously had only the Tailors version. That game logged 1,580
production rows and 212 Service readings. Treat the observed 0.263 s
saving as a comparison of the two runs with their different decisions.

| T225–240 after restart | Total yields | Mean seconds | Production rows | Service turns |
|---|---:|---:|---:|---:|
| Quiet control | 30 | 13.497 | 1,497 | 210 |
| Shared recovery | 23 | 13.234 | 1,580 | 212 |
| Shared recovery and research | 20 | 13.591 | 1,580 | 212 |

On the same 12 intervals the two smaller catalogues matched every
production row after excluding zero-valued research and recovery columns
and matched every active link. The 20-yield run was slower on nine
intervals, by 0.358 s on average. The native city specialization rows
confirmed 30, 23 and 20 yield columns respectively. There is no reliable
per-yield saving to extrapolate from the 42-yield test. Use the full
maps to judge whether reducing these definitions helps at ordinary sizes.

The 20-yield test database contained 45,856 Lite modifiers with a
`CSC_AI_` prefix and 45,829 distinct plot property names. The 81
`CSC_AI_` list entries had no identical list, item, preference and
amount tuples. Repeated SQL structure alone offers little opportunity
to merge switches. A test of the cost of unused definitions needs the
same set of attached effects and identical gameplay in both arms.

The [unused-feature timing test](../../tools/native_ai/late_placement/lite_review_clock.py)
uses a complete archived opening map for **diagnosis only**. On 131226137
four natural wonders are on the map. Thirty feature types for other
natural wonders are absent. They account for 11,400 private modifiers.
Compare the T225 quiet replay with the same Lua and 30 yields, omitting
only those absent features from the three clue generators. Verify the
loaded rule totals, then check production and Service readings for
divergence. No map-specific filter belongs in the shipped planner.

**17 December, unused features.** Both arms restored the same T225
save and settings. The smaller database had 34,456 Lite modifiers
versus 45,856. All 210 Service link readings matched and the production
queue files were byte identical (SHA-256 prefix `8af93bcfb271ed5d`).
Of 1,497 AI production records, only the completed value of Stirling's
Neighborhood on T226 differed, 5,229.4 versus 6,265.4. The earlier
full-catalogue control also gave 5,229.4.

On the twelve common clean intervals the smaller catalogue averaged
14.347 s versus 14.076 s. The median paired change was +0.067 s.
Excluding the last, unusually long, interval gave 13.253 versus
13.328 s. None of these comparisons supports a substantial saving
from pruning unused definitions. Keep natural wonders available as
clues and separate unbound definitions from city-bound costs.

The separate `stock-empty-yields` diagnostic starts from the same
stock opening on 131226137. Its temporary connector registers 15 empty
yield types, matching the width of `balanced1`. No placement rules,
Lite strategies or planner attach to them. The controller checks for
21 total yields and rejects active references. Compare the 50-turn
bands against `stock-t250` on their common clean intervals. Check
Service links and production rows before interpreting the difference.
This tests the cost of going from six to 21 columns, which the late
replay starting at 30 could not answer.

**17 December, full T250 result.** On 131226137 the fifteen inert
types increased the average matched wait by 0.847 s, or 14.2%.
All 15,866 AI production rows matched after removing only the added
zero-valued cells. The city queue files matched byte for byte
(`fbe6d7f19340`). The 109 Service link readings also matched.
The benchmark restored the original connector and game settings.

| Online turns | Matched intervals | Stock, 6 yields | Empty trial, 21 | Additional mean | Median paired change |
|---|---:|---:|---:|---:|---:|
| 1–50 | 39 | 2.134 | 2.390 | +0.256 | +0.233 |
| 51–100 | 39 | 3.611 | 4.090 | +0.479 | +0.502 |
| 101–150 | 38 | 5.183 | 5.867 | +0.684 | +0.669 |
| 151–200 | 39 | 8.272 | 9.576 | +1.304 | +1.136 |
| 201–250 | 39 | 10.682 | 12.190 | +1.508 | +1.432 |
| All | 194 | 5.980 | 6.828 | +0.847 | +0.710 |

Maximum shared wait rose from 18.16 to 22.10 seconds. This comparison
uses the common turns of these two stock games. The six-profile series
has a different set of popup exclusions. Retain the timing in seconds
at the measured catalogue sizes. Test each real consolidation for
useful savings and competing AI decisions. A single yield preference
can affect every consumer of that yield across the empire.

**Keep separate Farm activation in the next full game.** Across the
four `sea1` games through T249, the trace contains 441 distinct
player–industry–job turns requesting restoration. Grouping by player,
job and turn gives 438, of which 387 requested Farms. On 131226137
player 2 stopped a Bakers Farm strategy on T213 and started a Tailors
Farm strategy on T214. That request ran through T230. With one shared
strategy, the [20-turn readoption gate](topics/csc/research-and-strategies.md#timing-for-repeat-demand)
would have covered all 17 turns, assuming unchanged demand. The T225
replay starts too late to test that transition. Use six recovery
signals in the full candidate, retaining independent Farm activation
on each mapped industry. On this gameplay build that preserves all 12
industry–improvement relationships.

**Recovery coverage.** The [activation audit](../../tools/native_ai/late_placement/lite_recovery_history.py)
reconstructs the active set from Following and Stopped records. In
the four `sea1` games an active strategy covered **408/441** requested
player–industry–job turns. All 33 missed turns belonged to five Bakers
Farm episodes 3–19 turns after that strategy stopped. Three were
repairs. The pillaged inputs at 1172, 1786 and 947 returned after
25, eight and five turns respectively. Existing priorities can get a
Builder there during the cooldown. The two `balanced1` games covered
142/142 and 48/48 requested turns. Those particular two maps also
had perfect coverage in `sea1`.

For `lean1`, count a signal once across all active request IDs sharing
it. Report actual simultaneous activation separately because Lua
limits requests while the engine controls the lifecycle. Compare
ordinary restoration with anticipatory protection. One restoration
request can already cover a shared working deposit. The earlier guard
does not log the same request twice.

**Narrow the actual preview.** The standalone solver reads six ordinary
district yields. Its former UI call asked the engine for every registered
yield, including all private research and recovery channels. The
[optional reader](../../../Civ%20Supply%20Chains/Lua_UI/Adjacencies/CSC_AdjacencyUI.lua)
now requests just those six values for Lite and caches their indices
for this UI context. Other readers get the complete preview. This saves
15 native queries per fresh preview at 21 yields. Measure the effect
separately from registering fewer types. Use the same T225 save and
the quiet control, verify real production and the original UI after
the game. The controller archives the exact bridge and the original
file in the trial folder. Older release pins use the installed UI.

**T225–240 preview result, 17 December.** The observer saw six
ordinary yields. Across 12 clean intervals the narrower reader averaged
14.289 s against 14.076 s on the repeat control. The mean planner
pass took 0.292 versus 0.282 s. The queue files matched byte for byte
and all 210 Service readings matched. Of 1,497 AI production records,
only Stirling's already completed Neighborhood value differed. The
earlier control matched every row. Keep the smaller query set for its
bounded work as the number of registered yields grows. Credit no
turn-time saving to it in this comparison.

Keep technology and civic forecasts independent in this trial. Across
the four `sea1` games there were 78 player-turns ready for Feudalism,
31 for Opera and Ballet and seven for Divine Right. The next comparison
records included both Gunpowder and Chemistry on all 31 Opera and Ballet
occasions. Independent research trees can still read the same yield
preference. Pairing an arbitrary civic with a technology risks directing
Science toward an unrelated unlock.

### Sharing research signals between distant prerequisites

The [standalone SQL](../../../Civ%20Supply%20Chains/Data/CSC_Q_ALL_AI_Lite.sql)
reads the active prerequisite tables. It matches two topics only if
every path from the descendant to the ancestor has at least four steps.
Each topic retains its own strategy, two tiers, cost and withdrawal test.
This keeps early opportunities available, including Feudalism and Naval
Tradition. One unready topic could still benefit while the other is
active if the AI looks far enough ahead.

| First topic | Later topic | Shortest path in this build |
|---|---|---:|
| Feudalism | Opera and Ballet | 4 |
| Medieval Faires | Urbanization | 4 |
| Gunpowder | Chemistry | 4 |

This leaves six research signals for nine topics. The in-game
`TechnologyPrereqs` table connects Gunpowder to Chemistry through Metal
Casting, Economics and Replaceable Parts. The tree also has a route via
Sanitation. Two branches with a common ancestor, such as Urbanization
and Opera and Ballet, remain separate.

In the four `sea1` games, the AI listed Medieval Faires on 56 of 60
recorded comparisons during Feudalism guidance. Sharing those adjacent
topics would be risky. None of the three proposed pairs overlapped
across the 98 player-turns with an active first tier and next-turn
research records (60 Feudalism, 31 Opera and Ballet, 7 Divine Right).

#### Could the six research yields become three?

On 17 December we checked all 16 completed Lite games in the four-map
study (four each of previous Lite, restore5 and sea1, two each of
balanced1 and lean1). The [quote reader](../../tools/native_ai/late_placement/lite_research_pool.py)
recorded 310 active player-topic turns with a next-turn research
comparison. Treat all nine topics as sharing a signal to list potential
conflicts. For each grouping add one conflict per different topic in
the same group on that player's next quote list. Count both directions.
Only compare groupings that keep Science and Culture separate.

| Private research yields | Minimum unrelated quotes exposed |
|---|---:|
| 2 | 735 |
| 3 | 30 |
| 4 | 1 |
| 5 | 0 |
| 6, current assignment | 0 |

This is the best fit to past comparisons even with freedom to mix
unrelated branches of the same tree. It measures exposure, not
research choices. Only four of nine topics had observed demand here.
Mysticism and Naval Tradition had none, making combinations with those
topics look artificially safe. Keep the six signals selected by the
loaded prerequisites for the next candidate. Preserve the 18-yield
layout by grouping recovery jobs as in lean1.
These are actual strategy windows, which can be shorter than the
physical readiness counts above. No technology activated in that sample.

On 131226127 the matched T200–211 replays `opera200-control` and
`opera200-paired` reproduced the Opera and Ballet strategy for player 5
on T208. Its civic score rose from 480.2 to 8,520.2 on T209 in both.
The civic and technology logs matched in full, as did all 216 Service
readings and all 948 production rows after dropping only zero-valued
private research and recovery columns. Feudalism received no competing
quote in that window. Both sessions closed and restored preferences.

**17 December decision.** Use this research mapping in standalone Lite.
The [native quote check](../../tools/native_ai/late_placement/lite_research_pool.py)
found no competing paired topic in either `balanced1` game. Across
the four `sea1` controls and those two games, the AI quoted Medieval
Faires in 68 of the 72 quote windows with Feudalism
priority active. Keep those signals distinct. Gunpowder appeared in
all 46 windows with Opera and Ballet priority active. Keep the two
trees independent. The research SQL matches the measured two-game
build token for token after removing comments and whitespace. The
separate recovery experiments still require their own comparisons.

This is a cooldown. On 131226137
player 1 followed the same Bakers Farm recovery strategy on T118,
stopped on T129, followed again on T170 and stopped on T176
(`AI_Victories.csv`). Keep the separate research callbacks so one
topic never depends on another topic's restart behavior.

### Earlier Atzcapotzalco control

The earlier `theater-175-control` branched before the Theater request. The city
requested Bakers on T201 and did not build the Theater. Dockmaster ran
T194–202. The Flax remained improved, owned and intact through T208,
so keep this as a separate interruption with an unresolved cause.
The matched tests above used the T200 checkpoint with one normal
review of the affected city on the saved turn. The unchanged T200
game last reviewed this city on T199 and next on T205, after the T201
contract.

### Map 131226127, first of four

The first game improved early customer placement. **Nine of 15 early
opportunities** led to the intended seller supplying the customer, up
from five of 19 on previous Lite. The 249 shared readings included
930 Service turns from those sellers, up from 521. All 39 Quarters
founded by T200 finished within ten turns. Five of nine Service interruptions
associated with supply loss recovered, with delays of 2, 8, 25, 28
and 29 turns.

| T250 | Stock | Previous Lite | restore5 | sea1 | Full |
|---|---:|---:|---:|---:|---:|
| Total Service turns | 23 | 2,508 | 2,516 | 2,619 | 1,854 |
| Outside Storekeeper | 0 | 1,210 | 995 | 1,386 | 287 |
| Bakers and Tailors | 23 | 1,962 | 2,017 | 1,959 | 1,854 |
| Owned viable Base at foundation / starts | 5/42 | 42/56 | 40/46 | 36/47 | 27/41 |
| Cities | 49 | 54 | 49 | 50 | 43 |
| Population | 536 | 658 | 580 | 599 | 535 |
| Production per turn | 1,570 | 2,136 | 2,008 | 2,090 | 1,781 |
| Net Gold per turn | 536 | 592 | 713 | 869 | 389 |
| Mean seconds, 194 matched turns | 5.38 | 8.06 | 8.75 | 7.43 | 7.65 |
| T201–250 mean seconds | 9.85 | 14.56 | 15.86 | 13.72 | 12.59 |
| Maximum seconds | 19.38 | 26.21 | 28.39 | 22.83 | 23.11 |

The result gained 114 Apothecaries turns and lost three across Bakers
and Tailors versus previous Lite. The mean is still 2.05 seconds over
stock. City count and population differed, so use the paired terrain
experiment below for evidence of the cost reduction on an identical
game trajectory.

Twelve cities kept the smaller terrain catalogue despite offshore fog
in 96 surveys. At T250, 50 cities had 2,348 bound Quarter rules. Lite
attaches these on first use. Some stay bound after their price has
been withdrawn. Of 1,553 full spatial reviews, 617 used the extra
review slot. Six of 22 locked-customer terrain comparisons changed
the local leader across three cities. None of those three revised
Quarter sites was eventually built. Keep checking that step on the
other maps.

### Map 121226117, second of four

The new candidate earned **436 Sacristan, 133 Surgeon, 14 Dockmaster,
11 Innkeeper and 581 Storekeeper turns**. Four of six customer opportunities
available by T150 converted to a Service from the intended seller for 335
turns. Previous Lite converted one of eleven for nine turns. The new
candidate finished all 31 Quarters founded by T200, 27 within ten turns.
Two of seven supply-related interruptions recovered in two and 18 turns.

| T250 | Stock | Previous Lite | restore5 | sea1 | Full |
|---|---:|---:|---:|---:|---:|
| Total Service turns | 0 | 1,070 | 1,193 | 1,175 | 1,491 |
| Outside Storekeeper | 0 | 203 | 265 | 594 | 148 |
| Bakers and Tailors | 0 | 876 | 1,193 | 1,042 | 1,491 |
| Owned viable Base at foundation / starts | 4/46 | 35/47 | 44/54 | 34/48 | 28/48 |
| Cities | 50 | 48 | 54 | 50 | 51 |
| Population | 519 | 553 | 654 | 591 | 592 |
| Production per turn | 1,440 | 1,574 | 1,862 | 1,828 | 1,832 |
| Net Gold per turn | 355 | 511 | 1,123 | 1,049 | 857 |
| Mean seconds, 188 matched turns | 6.19 | 7.44 | 8.77 | 7.41 | 7.67 |
| T201–250 mean seconds | 11.81 | 14.22 | 17.65 | 14.96 | 14.74 |
| Maximum seconds | 22.80 | 24.71 | 27.87 | 23.23 | 26.89 |

The smaller catalogue applied in 107 offshore surveys across 12 cities.
At T250, 50 cities had 2,532 Quarter rules bound. One of six locked-host
terrain checks changed the leader, a T23 Tailors proposal that never
reached foundation. Across both maps that makes seven revisions in four
city and industry combinations, with zero revised sites built.

### Where the first two integrated games gained and lost

The 382 shared popup-free intervals averaged 7.42 seconds versus 7.76
on previous Lite and 5.78 on stock. The final 50 turns were close to
previous Lite (14.31 vs 14.40). The early customer offers yielded 1,265
turns from 13 of 21 intended sellers, up from 530 turns from six of 30
opportunities. The new mix gained 216 turns overall and 567 outside
Storekeeper. Sacristan alone supplied 731 new turns.

| Industry | T250 Service turns | Supplied starts by T100 | Supplied starts by T250 | Operated by T150 | Last Base lost to decisions | Unrecovered interruptions |
|---|---:|---:|---:|---:|---:|---:|
| Bakers | 2,820 → 2,245 | 22 → 15 | 34 → 31 | 14 → 11 | 9 → 11 | 10 → 6 |
| Tailors | 18 → 756 | 9 → 8 | 24 → 22 | 0 → 4 | 5 → 4 | 1 → 2 |
| Apothecaries | 740 → 793 | 10 → 4 | 19 → 17 | 4 → 3 | 0 → 0 | 2 → 1 |

Read each arrow as previous Lite to sea1. The new `by_industry`
breakdown counts viable owned Base at foundation, activation for the
founding owner, and distinct interrupted exchanges still offline at
the end of their observed recovery window. An input may support more
than one Quarter. Storekeeper lost 351 turns and Innkeeper 224.

**Did the seven fewer early Bakers starts explain those 575 turns?**
Only partly. Use `city_samples.origins` to match player and City Center
plot within a seed, with both cities founded by T100. A city name alone
can move to a different part of the map. Count every shared observation
for that city's original producer, wherever its customer lives.

| Origin of Bakers Service turns | Previous Lite | sea1 | Change |
|---|---:|---:|---:|
| Same early cities, supplied Bakers by T100 in both games | 1,037 | 858 | −179 |
| Same early cities, supplied Bakers by T100 only in previous Lite | 103 | 0 | −103 |
| Other shared early cities | 0 | 45 | +45 |
| Different settlements or at least one settled after T100 | 1,566 | 1,342 | −224 |
| Acquired Bakers on plot 1720, first map | 114 | 0 | −114 |

Five comparable locations lost an early supplied Bakers start. Only one
of those old starts actually operated. On 131226127 at city centre 951,
previous Lite founded on 877 at T64 and first served on T72. The new
candidate founded on 953 at T105 and lost its input to the Entertainment
Complex on 878 at T128. Across the shared early cities **all three**
industries together earned 1,834 turns, up from 1,596. Prioritize a
specific missed exchange over raising every early Bakers bid. Also check
the future of the supplier when the preferred site wins.

**What happened to the inputs on 121226117?** Of 34 supplied starts,
12 lost their final Base to a recorded decision. Eight lost it to a
district or Wonder. Three harvests affected four Quarters, including
Sheep 978 shared by two Tailors. The Pasture disappeared on T219 and
the T219 harvest left both without Sheep on T220. The timing matters
when choosing a replay.

* Atzcapotzalco's Theater Square contract 4288 appeared on T201.
  The first logged Theater deduction came on T205, when the district
  went onto working Flax 2365. Tailors 2440 lost its input on T206.
* Teayo's Neighborhood contract 4068 appeared on T194. Construction
  on Bananas 1771 on T197 interrupted two exchanges on T198.
* Dumbarton lost the Farm on Maize 757 on T209. Theater contract 4739
  followed on T215 and occupied the deposit on T217. Improving the
  district choice here could preserve a repair option, while the
  initial interruption needs its own explanation.

**Starts without Base.** Seven of 14 had the strong citywide penalty
at the last recorded review before foundation, one had the ordinary
penalty and six had a positive site suggestion. Five of those six built
on a different tile. Check proposals against nomination time before
changing prices. For example Madrid had already proposed supplied
Bakers 1352 by T79, submitted the district on T83 and founded at 1426
on T84. In contrast Selkirk built at the suggested 2782. Its T221 plan
identified Flax 2856, which was open water by the T222 foundation.

### Which reviews repeated spatial work?

Across the first two maps, 746 of 3,032 full surveys had a mapped
building change as their first outstanding request. Of those, 471
followed another full survey of the same city within three turns.
In 257 cases the recorded placement signals repeated exactly. These
include Quarter clues, projected single suppliers, withheld offers,
active exchanges and customer prices. The remaining 214 changed at
least one of those signals. A blanket three-turn delay would skip
nearly as many changed offers as repeated ones.

Use the reader's `reviews.spatial_by_first_event` for this comparison.
The first request can coalesce with later slot, supply or ownership
changes. Keep the building and repair decisions live. Test reusing
unchanged spatial inputs before changing the review interval.

### Map 131226137, third of four

The third map lost 190 Service turns against previous Lite. The candidate
had more supplied starts in all three industries and lost more supplies
after founding. Among the 48 Quarters placed by T200, 43 finished in ten
turns and 47 by T250. Seven of 14 interrupted exchanges returned.

| T250 | Stock | Previous Lite | restore5 | sea1 | Full |
|---|---:|---:|---:|---:|---:|
| Total Service turns | 109 | 2,342 | 2,125 | 2,152 | 1,491 |
| Outside Storekeeper | 2 | 1,288 | 936 | 1,039 | 231 |
| Bakers and Tailors | 109 | 1,947 | 1,770 | 1,763 | 1,491 |
| Owned viable Base at foundation / starts | 5/42 | 36/55 | 42/60 | 42/56 | 32/48 |
| Last Base lost to decisions | 2 | 6 | 7 | 10 | 1 |
| Cities at T100 → T250 | 24 → 49 | 22 → 54 | 24 → 58 | 28 → 54 | 26 → 55 |
| Population | 528 | 561 | 685 | 678 | 581 |
| Production per turn | 1,693 | 1,978 | 2,197 | 2,360 | 2,220 |
| Net Gold per turn | 291 | 284 | 983 | 1,116 | 497 |
| Mean seconds, 182 matched turns | 5.94 | 7.78 | 8.76 | 8.93 | 8.53 |
| T201–250 mean seconds | 10.76 | 13.88 | 16.99 | 16.12 | 14.66 |
| Maximum seconds | 18.16 | 26.48 | 27.45 | 24.67 | 24.42 |

Service mix on sea1 versus previous Lite, in turns. Storekeeper gained
59, Innkeeper lost 153, Dockmaster lost seven, Sacristan gained 24,
Tailors Stage 4 lost 107, Incense Bearer lost 202 and Surgeon gained 196.
The intended seller converted six of 21 early offers for 467 turns,
down from seven of ten for 681. The AI submitted three Commercial Hubs
in four turns that each consumed the only Base beside a new Bakers.

| City | Quarter | Contract and submission | Foundation | Deposit lost |
|---|---:|---|---|---|
| Haddington | 1877, T83 | 1456, T86 | T88 | Bananas 1803 |
| Tenayuca | 1764, T78 | 1502, T88 | T93 | Cattle 1763 |
| Kerma | 717, T75 | 1524, T89 | T90 | Flax 643 |

These are distinct misses. Haddington withheld a +0 Hub suggestion when
a +2 rival was available. Tenayuca searched for a way to protect Cattle
three times and found no exact expression. Kerma's one signed deduction
was busy protecting Flax from an Entertainment Complex. Compare the three
decisions in one T75–97 replay of save `60700d058f41`. Read each legal
competitor's ordinary yield, private yield, ownership, deposit, improvement
and visible neighbor counts before choosing a rule to change.

**Forecast timing.** Of 20 locked-host terrain comparisons, 11 changed
the leader across four cities. Qasr Ibrim did take a revised site. The
T39 survey favored Bakers 1013 and a future +3 Commercial Hub on 939.
Bakers went down on T40. Holy Site contract 860 appeared on T63, one turn
before the Hub offer, and took 939 on T65. The eventual Hub went to 938
on T183. Bakers 1013 supplied 156 Storekeeper turns and zero Innkeeper
turns. A successful first placement can still lose the second footprint.

At T250 sea1 carried 2,712 bound Quarter rules versus 3,942 previously.
Spatial reviews rose from 1,725 to 1,752 and customer bindings from
170 to 263. More cities early and higher output coincided with slower
turns. Isolate engine overhead on matching game states.

### Three integrated maps and the late-turn timing question

| Three maps through T250 | Total | Outside Storekeeper | Mean seconds | T201–250 seconds | Worst seconds | Population | Production | Net Gold |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stock | 132 | 2 | 5.83 | 10.78 | 22.80 | 1,583 | 4,703 | 1,182 |
| Previous Lite | 5,920 | 2,701 | 7.77 | 14.22 | 26.48 | 1,772 | 5,688 | 1,387 |
| restore5 | 5,834 | 2,196 | 8.76 | 16.81 | 28.39 | 1,919 | 6,067 | 2,819 |
| sea1 | 5,946 | 3,019 | 7.91 | 14.93 | 24.67 | 1,868 | 6,278 | 3,034 |
| Full | 4,836 | 666 | 7.94 | 13.98 | 26.89 | 1,708 | 5,833 | 1,743 |

These are 564 clean intervals shared by all five arms. The Service
counts use the original AI seats. Economy columns sum the three T250
observations. The new planner increased non-Storekeeper output by 318
against previous Lite, while adding just 26 turns overall. The third map
alone went from 22 to 28 cities by T100. By T250 those empires had 54
cities each and a population gap of 117.

The coarse gameplay timer crossed 125 one-second boundaries during
sea1 reviews on the shared turns, against 218 on previous Lite and
242 on restore5. The last 50 turns of each game accounted for 34,
72 and 92 of those boundaries respectively. The callback alone looks
cheaper. The end-to-end wait remains above the 1.5 second budget.

**16 December measurement.** Three replays used the same T225 save on 131226137
(`320edb7e9b4b`) through T240. The
[diagnostic timer](../../tools/native_ai/late_placement/lite_review_clock.py)
reads the UI clock on either side of the normal Lua pass. When that clock
is present the Service observer also logs its own scan as
`CSC_SERVICE_OBSERVER_SECONDS`. Keep that cost separate when interpreting
the results. The first arm retains the benchmark trace. The second keeps
just the controller's startup, survey and fault receipts. The third skips
the turn pass after the saved turn. Saved adjustments and other callbacks
continue in all three games.

| Seconds | Trace | Quiet | Skip review |
|---|---:|---:|---:|
| Lua review mean, 15 turns | 0.228 | 0.198 | skipped |
| Lua review maximum | 0.633 | 0.533 | skipped |
| Service observer mean | 0.125 | 0.129 | 0.134 |
| Mean wait across 12 common popup-free intervals | 13.736 | 13.609 | 14.017 |
| Median wait | 13.125 | 12.849 | 12.712 |
| Last interval, T239 to T240 | 22.512 | 22.198 | 29.630 |
| Mean over the preceding 11 intervals | 12.938 | 12.828 | 12.597 |

The two active arms matched all 1,497 city production CSV rows and
recorded 210 Service turns apiece. Skipping reviews changed production
and yielded 209. The last interval was the slowest in every game. It
reverses the mean comparison, so retain it and show the sensitivity
alongside the full sample. The direct quiet review averaged about a
fifth of a second. Cutting it alone is unlikely to recover the full
gap over stock. Test a smaller set of city-bound rules from T1.

The original traced observer installed the same clock twice. Every
turn had two identical timestamps. The report counted each pair once
from a temporary copy and retained the raw log. The quiet and skipped
arms used the corrected single registration.

The next timing test reuses the quiet pin on the same T225 save.
[The replay controller](../../tools/native_ai/late_placement/lite_review_clock.py)
attaches the historical B terrain definitions once before timing.
This pin never sets those switches. Check every receipt and verify
that the extra rules have zero subjects before allowing autoplay.
Compare production choices, Service readings, observer cost and
turn intervals with the quiet run. This isolates the cost of retaining
unused rules from the cost of changing which sites Civ values.

**Also measure the size of the yield table.** The T225 game has nine
private research signals and twelve recovery signals in addition to
three placement yields. Recovery distinguishes each Quarter and type
of improvement. Across the four games, 426 player-turns had at least
one recovery request. Only three of those player-turns requested the
same job for two different Quarters. Pooling by job would cut twelve
signals to five, but a Farm request for Bakers could then also promote
an unrelated job beside Tailors. Keep that distinction while measuring
the cost. The second quiet timing pin adds twelve unreferenced yield
types, matching the size of the current recovery catalogue. Its database
check rejects any added preference, adjacency or modifier argument for
the new types. Compare the same T225–240 save, choices and clocks before
considering a change to the meaning of the recovery strategies.

### Which Quarter starts are worth protecting?

On the three integrated maps, the last survey in the 12 turns strictly
before foundation had a Quarter site proposal for 105 of 151 starts.
Ninety landed on that plot. The 105 starts produced 5,295 Service turns,
including 218 from the 30 starts after T175. The remaining 46 produced
573, all from earlier starts. Acquired producers added another 78. The
reader records the previous survey and site in `city_samples.origins`.
A prior offer measures site agreement. The native contract can predate it.

| sea1 starts | Founded | Owned viable Base | Operated by T250 |
|---|---:|---:|---:|
| Through T175 with a recent proposal | 75 | 72 | 43 |
| Through T175 without one | 27 | 13 | 6 |
| After T175 with a recent proposal | 30 | 27 | 7 |
| After T175 without one | 19 | 0 | 0 |

Twelve Quarters had at least two viable Base inputs at foundation.
Nine subsequently operated, for 1,204 turns. Among the 100 with only
one, 47 operated for 4,664 turns. Full had multiple Base inputs at 25
of 87 supplied starts. The opportunity to select two is map-dependent.
All 39 starts lacking owned viable Base remained inactive for their
founders. Avoid an era cutoff that would also suppress the 218 late turns.

**Protection has two different timing problems.** Match a deposit's
first loss to the same owner's original Quarter. Check for an exchange
that stopped on that supply reading or the preceding one on the same
supplier plot. The one-turn allowance covers removal before harvest.

| Cause | Physical decisions | Quarters losing last Base | Within 20 turns of founding | Links interrupted at the loss |
|---|---:|---:|---:|---:|
| Commercial Hub | 4 | 4 | 4 | 0 |
| Dam | 3 | 3 | 1 | 0 |
| Other districts | 6 | 6 | 0 | 5 |
| Wonder | 5 | 5 | 2 | 3 |
| Harvest | 6 | 7 | 1 | 2 |

The four Hub losses preceded any working Service at the affected
Quarter. Big Ben in Tenochtitlan (contract 3185, T152) and Broadway
in Stirling (3431, T147) together removed three operating links. Civ
prices Wonders through the building evaluator. The current Lite
improvement edge already adds two private units after the Service civic.
Raising that across all Farms would also change unrelated Builder jobs.

### Madrid chose a Harbor when both weak Quarters became expensive

The matched T150 replay on 131226137 used the same Madrid sites and
turns. With the original guidance, the city had no supplied Bakers site
and no acceptable Tailors layout. One Tailors input existed but every
layout was rejected by the normal planner. A Bakers-only penalty shifted
the mistake to Tailors. Applying a deduction of 12 per adjacent terrain
to both industries changed the decision.

| T154 contract 3669 | Original | Stronger deductions |
|---|---:|---:|
| Bakers private preview on 2935 | −21 | −69 |
| District requested | Bakers at 2,526 | Harbor at 2,115 |
| Founded T156 | 2935 | 2936 |
| Completed | T157 | T157 |

Madrid put production into a Lighthouse on T158 in the stronger run.
This changes district selection while preserving the AI's competition
with other priorities. The [map trial](../../tools/native_ai/late_placement/lite_compact_floor.py)
combines that price with the tested Roxburgh sale rule. Keep the original
frontier check. Give the stronger deduction only when no eligible owned
site exists and the survey is complete. A legal supplied layout that the
clues could not isolate remains exempt. Keep separate counters for rejected
layouts and barren land. Test overall starts, Service output and delays
before deciding whether to adopt the price.

### Strong price on the full map

The `price12` run on 131226137 used the same T1 opening as `sea1`,
the Roxburgh sale rule and the stronger penalty. Shadow restarted after
the T85 checkpoint. The controller recovered with the same package,
combined 249 Service readings and excluded the reload interval.
The endpoint save hash starts with `92c263f1a6b7`.

| Five AI players through T250 | sea1 | price12 |
|---|---:|---:|
| Quarter starts | 56 | 51 |
| Owned viable Base | 42 | 43 |
| Multiple Base | 5 | 6 |
| No owned viable Base | 14 | 8 |
| Later decisions that cost the last Base | 10 | 14 |
| Quarters that operated a Service for their founder | 22 | 19 |
| Total Service turns | 2,152 | 2,079 |
| Outside Storekeeper | 1,039 | 925 |
| Active links at T250 | 15 | 16 |
| Cities / population | 54 / 678 | 60 / 685 |
| Production / net Gold per turn at T250 | 2,360 / 1,116 | 1,910 / 1,111 |
| Mean seconds, 182 matched intervals | 8.93 | 9.00 |
| T201–250 mean / maximum seconds | 16.12 / 24.67 | 16.72 / 28.12 |

Both games reached T150 with 33 starts, four unsupplied and 546
Service turns. In the stronger run Dumfries requested a Theater at
1,946 on T149 and Madrid requested a Harbor at 2,115 on T154. Both
avoided an unsupplied Quarter. A low request can still enter production
later. Buhen submitted Bakers contract 5679 at −5 on T212, selected it
on T220, spent Production on T221 and completed it on T230. The final
contract row read 4,118. Keep those clocks separate.

The largest gap was in Tailors, down 166 turns. In Meroë a Campus
replaced Flax 866 on T168. Two Stage 3 links from Tailors 865 stopped
42 turns earlier than in `sea1`, when a Spaceport took that plot on T210.
The other 82 lost turns were Dockmasters. At Sarpsborg the Plantation
on Bananas 1502 disappeared on T173. A Hub took the plot on T196.
Its Storekeeper ended 45 turns earlier. These are differences between
the histories. The new price did not target the Campus or Hub.

**Decision.** Leave −12 out of `balanced1`. The improved ratio of
supplied starts did not carry through to operating exchanges on this
map. Keep the separately tested sale rule and bring in the stronger
supplier protection, isolated multiple-Base preference, six recovery
signals and six research signals. Verify the loaded catalogue at T1
and compare 131226137 and 121226117 before continuing.

### Balanced candidate, first map

On 131226137, `balanced1` paired the original −4 price with the sale
rule, supplier guards, stronger backup-supply preference and smaller
research and recovery catalogues. The loaded database had 21 yields,
all 12 supply edges and nine research topics. Feudalism and Divine
Right were active for 12 and seven quote windows respectively, with
no paired topic quoted at the same time. This map improved on `sea1`
for overall turns and speed. Both measures still trailed previous Lite.

| Five original AI players, T250 | Stock | Previous Lite | restore5 | sea1 | balanced1 | Full |
|---|---:|---:|---:|---:|---:|---:|
| Service turns | 109 | 2,342 | 2,125 | 2,152 | 2,201 | 1,491 |
| Outside Storekeeper | 2 | 1,288 | 936 | 1,039 | 1,023 | 231 |
| Active links at T250 | 1 | 16 | 19 | 15 | 16 | 11 |
| Mean seconds, 181 matched intervals | 5.91 | 7.76 | 8.72 | 8.90 | 8.39 | 8.52 |
| T201–250 mean seconds | 10.75 | 13.94 | 17.02 | 16.17 | 15.09 | 14.74 |
| Maximum seconds | 18.16 | 26.48 | 27.45 | 24.67 | 25.28 | 24.42 |

Relative to `sea1`, Apothecaries gained 120 turns and Bakers gained
34. Tailors lost 105. The number of adjacent Quarter-first and
customer-first district pairs went from 25 and six to 23 and nine.
Of 47 starts through T200, 42 completed within ten turns and 45 by
T250. Cities went from 54 to 53, population 678 to 656, Production
2,360 to 2,239 and net Gold 1,116 to 866 per turn.

At placement, 42/58 Quarters had viable owned Base, matching the
previous 42/56 in absolute count. One reached accessible supply later.
Barcelona founded Bakers 2929 on T92 with adjacent unclaimed Flax 2928.
That input came online T227. Its Innkeeper operated T227–250 for 24
turns. None of the 14 starts with no adjacent Base ever operated.
Another start had a mapped owned resource that failed the viability check.

### Balanced candidate, first two maps

The second game, 121226117, reached T250 with 1,165 Service turns,
754 outside Storekeeper. Against `sea1` the total fell ten while the
other Services gained 160. Innkeeper rose from 11 to 161, and Stage 4
Tailors from zero to 31. Storekeeper fell from 581 to 411.
All 40 Quarters started by T200 finished, 36 within ten turns. Nine
of 49 starts lacked owned Base, down from 14 of 48. Eight Services
remained active at T250, down from ten. The new build averaged 7.63 s
versus 7.36 s on this seed.

The two completed maps share 364 popup-free intervals. Service turns,
T250 economies and counts sum over the ten original AI player starts.
The last-Base column counts affected Quarters on their initial ownership
stint. The number in parentheses is how many had operated a Service.

| Profile | Service turns | Outside Storekeeper | Starts with Base | Last Base lost to decisions | Cities | Production | Net Gold | Mean s | Late s | Max s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stock | 109 | 2 | 9/88 | 4 (0) | 99 | 3,133 | 645 | 6.03 | 11.26 | 22.80 |
| Previous Lite | 3,412 | 1,491 | 71/102 | 13 (4) | 102 | 3,552 | 795 | 7.56 | 14.08 | 26.48 |
| restore5 | 3,318 | 1,201 | 86/114 | 18 (5) | 112 | 4,059 | 2,106 | 8.70 | 17.33 | 27.87 |
| sea1 | 3,327 | 1,633 | 76/104 | 22 (8) | 104 | 4,188 | 2,165 | 8.13 | 15.58 | 24.67 |
| balanced1 | 3,366 | 1,777 | 82/107 | 28 (12) | 101 | 3,989 | 2,165 | 8.01 | 15.44 | 26.02 |
| Full | 2,982 | 379 | 60/96 | 1 (0) | 106 | 4,052 | 1,354 | 8.06 | 14.74 | 26.89 |

Both standalone candidates had eight starts with multiple owned Base
deposits. The premium has yet to raise that count. The pooled timing
improved by 0.12 s against `sea1`, with opposite signs on the two maps.
The additional 1.98 s over stock remains above the 1.5 s budget.
The second game had 15 Opera and Ballet strategy readings with no
simultaneous quote for its partner.

**Customer follow-through.** Count each seller opportunity by player,
customer city and district type, including plans seen only once. The
first offer must appear by T150. Use the last published location
strictly before the winning request to check a match. Count Service
turns from the planned seller to that customer through T250.

| Same two openings | Early offers | Founded | Matched plot | Intended seller served | Turns |
|---|---:|---:|---:|---:|---:|
| Previous Lite | 21 | 15 | 8 | 8 | 690 |
| restore5 | 26 | 15 | 5 | 5 | 601 |
| sea1 | 27 | 15 | 10 | 10 | 802 |
| balanced1 | 26 | 15 | 11 | 11 | 874 |

All four profiles founded 15 of their early customer proposals. The
improvement came from better connections. Of the four `balanced1`
starts away from the latest prior plan, Teotihuacan had already
requested the Encampment before its first offer. The two Holy Site
requests in Meroë and Roxburgh came on the first offer turn. Only
Meroë's Entertainment Complex had a suggestion on a strictly earlier
turn and then chose another plot. The larger remaining opportunity
is the eleven proposals that never reached foundation. Check the
competing request and the seller's condition before raising a price.

**When did the buyer enter the forecast?** On the two balanced maps,
seven of the eleven unfounded customer proposals had a confident
placement by T150. None of the eleven had a corresponding buyer
forecast by then. Four eventually received one. Across all four
`sea1` games, 13 of 17 unfounded proposals had a confident location
and three had a buyer forecast by T150. Use `first_confident` for the
site test. A higher price alone can cover two comparable sites.

The Madrid replay tests an earlier buyer forecast when the seller
can enter production. Keep the existing working supply, healthy
Quarter and site checks. Use only a spare forecast slot, and keep
the normal threshold for sacrificing natural adjacency. The change
is confined to the replay. A missing forecast can also reflect a
locked building or a competing investment.

#### Madrid and the earlier Shrine

The matched T100–111 replays used the same `balanced1` save on
121226117. Lite offered a precise +18 Holy Site signal at 1425 on
T102. On T104, the first available district review, the alternate
policy used a spare building forecast for a Shrine while the Herbalist
could enter production. The T104 native analysis already showed the
change. The UI first reported the +48 on T105.

| T104 native price | Existing rule | Earlier forecast |
|---|---:|---:|
| Shrine | 86.56 | 359.05 |
| Holy Site on 1425 | 1,447.95 | 1,720.45 |
| Holy Site on 1573 | 1,057.26 | 1,329.75 |
| Existing Bakers on 1426 | 2,524.77 | 2,524.77 |

Across each of T104–110 the Shrine and all twelve owned positive
Holy Site rows rose by 272.49 or 272.50 points. No other prices
changed among the 1,468 matched owned rows for the four captured
types. Contract 1724 still won the district nomination. The next
standalone candidate uses the spare slot for an eligible seller
and records these offers as `CSC_LITE_BUYER_BEFORE_SELLER`. Measure
their conversion over full games. The RHAI5 profile stays unchanged.

**Madrid correction, 17 December.** In the balanced T100 control on
121226117 the T104 Holy Site already led its type at 1,447.95 on
1425 against 1,057.26 on 1573. The competing Bakers price of
2,524.77 at 1426 belongs to an existing Quarter. In the full game
contract 1049 founded that Quarter on T79 and completed it on T80.
The T100 census shows it working with no adjacent Base. Contract
1724 was a repeat request consistent with a repair. Production
went back to it on T112. Keep this out of new Quarter starts.
Of the eleven unfounded customer proposals on these two maps only
Madrid faced a request for a previously completed Quarter during
the observation window. Nine faced another district type and
three received a request for the intended host.

**What changed in the losses?** Ordinary district and Wonder losses
combined stayed at 15 affected Quarters. Hubs fell from four to one.
Dams, Aqueducts and Canals rose from three to seven. Harvest losses
rose from seven to thirteen, enough to explain the entire net increase.
The early guard against taking the supplier for a Hub remains useful.

**Did the stronger multiple-Base signal run?** On the same two maps,
the final plan records show 22 distinct player, city, Quarter and
plot combinations with backup supply. Match `CSC_LIGHT_PLAN_SUPPLY`
on the same survey as `CSC_VOCAB_SITE`. For a positive supplied
proposal the absence of a *sole* Base ID means at least two deposits.
Ten combinations reached +18 on at least one survey. Four of those
ten subsequently founded that Quarter in the named city, three on
the proposed tile. Seven planned combinations across all prices
eventually had their industry founded in that city. Keep late
opportunities separate when estimating conversion.

* Forres received eleven +18 Tailors signals on 1578. Its T132 district
  contract went to a Theater at 1,620. The actual work queue took a
  Campus on T151. The planner had correctly identified two inputs.
* Kawa submitted Tailors at 2,645 on T213. The Flood Barrier selected
  T206 was still in production on T249 at 392.8/1,200. Improving the
  district offer alone cannot complete a second build in this queue.

**Decision after independent review.** Finish the diagnostic replays
before extending the T250 schedule. Keep the tests for improvement
retention, early signals and native yield cost separate. A second
usable Base already gives 24 local ranking points. The extra +18
is a different decision, the signed yield sent to Civ. Keep the
restriction on spill to weak sites. A yield's DefaultValue alone
cannot establish the exact effect on a competing Wonder or Builder.

### Two lean maps, 17 December

The second game on 121226117 finished with 1,218 Service turns, 684
outside Storekeeper, at 7.03 seconds per turn. Both games reached
T250 with 249 readings each. Compare the same 359 popup-free intervals
in all seven profiles. The narrower timing sample changes the previous
means slightly. The separate [first map](#first-lean-map-17-december)
resumed from T60.

| Both maps | Total | Outside Storekeeper | Mean s | Interior s | T201–250 s | Max s |
|---|---:|---:|---:|---:|---:|---:|
| Stock | 109 | 2 | 5.98 | 5.17 | 11.25 | 22.80 |
| Previous Lite | 3,412 | 1,491 | 7.49 | 6.56 | 14.06 | 26.48 |
| restore5 | 3,318 | 1,201 | 8.62 | 7.64 | 17.32 | 27.87 |
| sea1 | 3,327 | 1,633 | 8.05 | 7.08 | 15.50 | 24.67 |
| balanced1 | 3,366 | 1,777 | 7.95 | 6.96 | 15.45 | 26.02 |
| lean1 | 3,326 | 1,712 | 7.75 | 6.70 | 14.99 | 33.33 |
| Full | 2,982 | 379 | 7.98 | 7.11 | 14.65 | 26.89 |

Over stock the mean increase was 1.77 s (29.5%). For the 274 intervals
between controller handoffs the increase was 1.53 s. The peak interior
wait was 19.39 s. The lean build saved 0.55 s per turn on 121226117
but cost 0.15 s on 131226137 relative to the balanced build. The two
changes in output outside Storekeeper were −70 and +5. Keep the 18-yield
build as a comparison point. Neither map improved both measures together.

| T250 or cumulative across both games | sea1 | balanced1 | lean1 |
|---|---:|---:|---:|
| Cities / population | 104 / 1,269 | 101 / 1,234 | 103 / 1,249 |
| Production / net Gold per turn | 4,188 / 2,165 | 3,989 / 2,165 | 4,035 / 2,497 |
| Owned viable Base at foundation / starts | 76/104 | 82/107 | 76/109 |
| Early customer plans founded / matched / served | 15 / 10 / 10 | 15 / 11 / 11 | 17 / 9 / 12 |
| Service turns for those sellers | 802 | 874 | 846 |
| Final Base lost to named decisions + additional Builder clears | 22 + 2 | 28 + 5 | 19 + 5 |
| Of those, Quarters with a previously active Service | 9 | 12 | 11 |
| Previously active links' turns without working Base | 713 | 735 | 1,097 |

**Losing fewer deposits can still cost more trade.** On 121226117
Meroë submitted Broadway at 722 on T166, picked it on T174 and built
over Flax 1612. Bakers 1613 and Tailors 1611 lost their last Base on
T175. In Dumfries the Builder tree reserved Maize 757 for a Golf Course
at 343 on T175. A Farm was proposed again on T177. The Golf Course
returned at 814 on T182, the resource disappeared on T183 and the job
rose to 902. These two locations account for 228 and 207 turns of
exposure respectively. Exposure measures time without the input after
the interruption. Other links may also have failed during that time.

The grouped recovery preference covered 174 of 187 restoration requests
and 314 of 349 prevention requests, measured per player, signal and
turn. No two active strategies stacked the same price. The balanced
build covered 190 of 190 restoration requests. Preserve independent
Farm activation. Inspect the price of competing replacements and Wonder
alternatives before promoting the new grouping or earlier protection.

**What happened on the 13 uncovered restoration turns?** All came
from two Bakers Farm requests near the end of 131226137. Both were
within the native 20-turn cooldown. No different industry held the
shared yield active. The earlier four-map build with separate prices
also had Farm cooldowns.

* Bakers 2379 began using Wheat 2304 on T237. Its Farm preference
  stopped that turn. A district took the Wheat by T240. Lite requested
  a Farm on Maize 2380 each turn from T240 to T249. Nidaros reserved
  that exact job on T241 at 142 and sought a Builder. It located one
  on T244 and T247, followed by another failed lookup on T249.
* The other three turns were T247–249 at Bakers 1081. The preference
  had stopped on T239. Nuri already held the Wheat tile 1080 for a
  Solar Farm, first reserved at 990 on T245. The original improvement
  had disappeared on T224.

Prioritize keeping the productive tile and getting a Builder to it.
Another strategy switch would add no new nomination in the first
case and would arrive after the competing reservation in the second.
Use the [activation audit](../../tools/native_ai/late_placement/lite_recovery_history.py)
with the supplier events and the native Builder log from the same game.

### First lean map, 17 December

The 18-yield build on 131226137 resumed at the start of T60 after
Shadow shut down. The controller verified the same opening, the package
and 249 Service readings. It restored the mod and preferences. Compare
the seven profiles on 179 matched popup-free intervals.

| Through T250 | Previous Lite | sea1 | balanced1 | lean1 | Full |
|---|---:|---:|---:|---:|---:|
| Service turns | 2,342 | 2,152 | 2,201 | 2,108 | 1,491 |
| Outside Storekeeper | 1,288 | 1,039 | 1,023 | 1,028 | 231 |
| Owned Base / starts | 36/55 | 42/56 | 42/58 | 43/60 | 32/48 |
| Early customer plans served / offered | 7/10 | 6/21 | 5/17 | 6/15 | — |
| Mean seconds | 7.68 | 8.81 | 8.32 | 8.47 | 8.42 |
| Interior mean seconds | 6.70 | 7.68 | 7.27 | 7.32 | 7.53 |
| T201–250 mean seconds | 13.82 | 16.01 | 14.98 | 15.59 | 14.47 |
| Maximum seconds | 26.48 | 24.67 | 25.28 | 33.33 | 21.14 |
| T250 cities / population | 54/561 | 54/678 | 53/656 | 57/658 | 55/581 |
| Production / net Gold | 1,978/284 | 2,360/1,116 | 2,239/866 | 2,251/1,207 | 2,220/497 |

Stock averaged 5.87 s overall and 5.09 s in the interior. In `lean1`
the peak ended at the T235 handoff. The longest of its 135 interior
intervals was 17.60 s. Offline binary analysis may have overlapped
26 intervals on T127–162 (06:06–06:14 UTC). Omitting the same turns
in both arms reduced the gap between `lean1` and `balanced1` from
+0.15 to +0.07 s. No speed gain there.

Tailors Stage 3 rose from 374 to 582 turns. Bakers Stage 4 added
55. Lower output elsewhere, including 273 Apothecaries turns against
509, cost more. Of 52 Quarters founded by T200, 45 finished within
ten turns and 50 finished by T250. Seven of the eight multi-Base
starts operated. None of the 17 lacking owned Base operated.

The research preferences had 19 quote windows and no shared topic
overlap. The three recovery signals covered 91/104 requested turns for
restoration and 153/163 for preservation. No two strategies charged the
same signal together. All 23 gaps fell within 20 turns of a Bakers
Farm stop. The two unused windows for restoring a Farm began on T240
and T247. The 10 uncovered preservation turns began on T211.

**Correction to supplier accounting.** The original direct event
count fell from 15 to 10 last-Base losses. The [Builder ledger](../../tools/native_ai/late_placement/ai_lite_harvest_records.py)
adds a separate check when a resource disappears without the harvest
callback naming a unit. Require an unambiguous successful reservation
and clear at that plot by that player immediately before the loss.
There was one extra match in `balanced1` and four in `lean1`. Including
them gives 16 versus 14 and **seven previously operating Quarters
affected in each game**. The supply ledger found 583 turns of exposure
on active links versus 520 previously. On T186 Builder 8323099 cleared
866 for Environmentalism. Three links from 865 and 941 stopped on
T186 even though 941 still had another unimproved deposit. Keep the
secondary evidence separate for older arms lacking the Builder log.

### Protecting a supplier shared by operating exchanges

On the first `balanced1` map the original three Commercial Hub losses
had gone away by T100. Kerma still used its Flax for an Aqueduct,
Haddington's Bananas supported a Storekeeper from T100 through T157
and an Aqueduct took them on T158. Tenayuca lost Cattle on T114.

Two working Farms lost their improvements first, then the deposits
were harvested. At T175 both were serving two exchanges. The native
strategy log shows that player 1 followed both recovery requests as
soon as the improvement disappeared.

| Supplier | Exchanges at T175 | Farm absent and strategy on | Deposit absent and strategy off |
|---|---|---:|---:|
| Flax 866 | Tailors 865 to two customers | T178 | T179 |
| Maize 940 | Bakers 941 and 1013 to their City Centers | T192 | T195 |

The first-map ledger counted 15 losses to decisions on 14 physical
deposits, versus ten on ten in `sea1`. Six harvests affected seven
Quarters. Three were making way for Farms, one for a Wind Farm and
two for Solar Farms. **Both shared inputs were cleared for the
Environmentalism civic boost.** The Flax reservation appeared T177
at 693 and Builder 7471107 harvested it T178. Builder 7077900
harvested the Maize T194 with a Solar Farm order at 2,401. This
explains why waiting for the Farm to disappear may be too late.

**The first harvest preceded Satellites by 17 turns.** Gathering Storm
sets the Environmentalism boost to two Solar Farms
(`Expansion2_Civics.xml`) and requires Satellites for that improvement
(`Expansion2_Improvements.xml`). In `AI_Research.csv` player 1 still
estimated 21 turns for Satellites on T177. The technology was a goal
on T187, was being researched on T194 and first appeared as owned
on T195. At (52,11) Builder 7471107 had already cleared twice, T177
and T178. The T178 harvest matched the owner, worker, turn and plot.
The second Solar Farm job at (52,12) appeared on T187 at 1,307.
The boost tree reported a successful build on T195. An earlier
reservation for a Solar Farm can therefore remove the original supplier
well before the new improvement is available. The branch at issue
is a civic boost, even when deciding how to value a technology.
Endpoint SHA-256 begins `1b5355b727b0`. Use the archived
`supplier-AI_Behavior_Trees.csv`, Builder competition, `AI_Research.csv`,
and the harvest events in `Lua.log`.

The [T175 diagnostic](../../tools/native_ai/late_placement/lite_shared_supply_trial.py)
reuses the existing job strategy while the same sole working supplier
supports at least two distinct exchanges with their unlocks, healthy
buildings and customers in place. Count a second customer or a second
Quarter, but never a second effect on the same link. The test only
changes when Lua raises a request. The native preference still reaches
other improvements of that type around the same Quarter industry in
the empire.

### Keeping a shared Farm while it still works

The matched T175–199 replays on 131226137 bought **ten additional
Storekeeper turns**. The two suppliers were ultimately harvested in
both games. Each arm used the same `balanced1` save and collected all
24 Service readings from T176. The player, plot and Builder matched
on each harvest.

| Player 1 | Ordinary recovery | Earlier preference |
|---|---:|---:|
| Tailors Farm strategy starts | T178 | T175 |
| Environmentalism Solar Farm job at 866, T177 | 693 | 663 |
| Flax 866 harvested | T178 | T178 |
| Maize 940 harvested | T193 | T198 |
| Active turns for each affected Storekeeper | 17 | 22 |
| Service turns across all players | 347 | 357 |

The first request still won. At the second site the control's
Environmentalism job quoted 1,450 on T191. In the earlier preference
replay Meroë requested the Solar Farm at 1,660 on T195 and 2,176 on
T198. The same Builder, 7995420, harvested both times. The request
can switch from a boost to an ordinary city job. Targeting only the
boost would leave the other path open.

**Observation correction.** The original `shared175-working` summary
missed the second harvest. Its UI sample still named Maize on T199.
Gameplay recorded the harvest on T198 and the loss of the last
deposit for both 941 and 1013 on T199. Use `input_receipts` on both
replay logs to keep the action, the economic loss and the UI update
separate. New supplier replays save all three in `input-events.json`.

The next experimental build, `lean1`, tests earlier protection together
with [three recovery signals](../../tools/native_ai/late_placement/lite_recovery_pool.py)
and a six-yield terrain preview. Farms and Mines each keep a signal.
Only improvements that require a resource and have no valid terrain
or feature entry share the third. Keep the two Farm request identities
so one industry's cooldown cannot block another from asking. When
requests coincide, choose one per signal by stable strategy ID. Verify
the 12 supplier relationships and 9 research topics against the loaded
database, and check both supplier outcomes and turn times on 131226137.

**The second original `balanced1` map also lost a shared input.**
In Meroë Flax 1612 supported
Bakers 1613 and Tailors 1611. Storekeeper, Innkeeper and Sacristan
were all active T218. The Environmentalism branch had reserved (58,21)
from T216 and cleared with Builder 9961485 at 2,101 on T218. On T219
the city took over the Solar Farm job at 2,545. The same Builder
harvested the Flax. This time Satellites was already owned. Both Farm
strategies began T219 and stopped T220. The harvest removed the last
Base for three Quarters including a third yet to operate. Across the
two maps the three shared Solar Farm sites left seven formerly active
links without their working inputs for a combined 360 turns through T250.

### Which supplier interruptions put the most trade at risk?

On all four `sea1` maps, **nine single deposits serving multiple
exchanges accounted for 768 of 1,495 turns without working Base**
after an interruption. This counts a separate turn for each previously
active seller–buyer link. Four of those nine outages had no associated
district, Wonder or harvest. Five such decisions interrupted ten
exchanges, accounting for 728 turns of exposure.

The [supply reader](../../tools/native_ai/late_placement/lite_supply_history.py)
reports `base_exposure` for exchanges active immediately before a
last-working-Base loss and absent on the following reading. Stop at
restoration of working Base, the end of the ownership stint, a new
outage or T250. Keep simultaneous losses of several deposits in one
group, separate from a single deposit supporting multiple links.
Join a subsequent last-deposit decision only on the same Quarter and
plot during that outage. For example, at Salamanca the Wheat Farm
disappeared T176 and the loss census saw the University of Sankore
on T187 following the T186 foundation. The time exposed
includes those eleven turns. Other requirements may also fail during
an outage, so use these numbers to prioritize replays.

| Four maps | Interrupted links | Turns without Base | Of which a single deposit supported multiple links |
|---|---:|---:|---:|
| Previous Lite | 28 | 1,092 | 466 |
| restore5 | 41 | 1,167 | 100 |
| sea1 | 45 | 1,495 | 768 |
| Full | 15 | 335 | 52 |

For `sea1`, four Wonder losses affected six links for 637 turns.
Ordinary districts accounted for 273 turns and harvests for 151.
Big Ben alone accounted for 462. It requires a river site beside a
Commercial Hub, precisely the land a Bakers and Hub layout can use.
In Nidaros, only Wheat 2019 met the river condition beside Hub 2020
without an earlier district. Contract 2239 arrived T114 and took that
site T115. In Tenochtitlan, Hub 2247 had two other river neighbors,
2320 and 2321, free of districts when contract 3185 arrived T152.
**Tenochtitlan, matched T150–157 replay.** On the same opening
(`d94b38544605`), Civ reported three legal, city-owned sites on T152.
The Maize Farm on 2248 supplied Bakers 2173. Tiles 2320 and 2321
were empty. With earlier protection the native strategy log shows
the Bakers Farm preference from T150 until T155. In both runs
Tenochtitlan submitted Big Ben at 26,125 on T152, selected it on
T154 and covered 2248. The Storekeeper and Innkeeper from that
Quarter both last operated on T154. Both games counted 92 Service
turns from T151 to T157. The +4 improvement preference left the
outcome unchanged. Measure the separate building values at all
three locations before considering a higher Farm price.

**17 December, matched native plot scores.** On T152 the Farm
preference reduced Big Ben's building score at 2248 from 7,092.22
to 7,037.03. Both empty alternatives stayed at 7,280.29. The
Wonder contract and actual founding plot matched in both replays.
At T150 the three scores were an order of magnitude higher than a
normal district bid, and the Farm site already trailed. Keep the
decision clocks separate when investigating an earlier reservation.

### Measuring how much a Farm preference can do

The [shared supplier replay](../../tools/native_ai/late_placement/lite_shared_supply_trial.py)
keeps the existing four units of Farm adjacency and the same earlier
activation check. For a sensitivity test only, increase the Farm
strategy bias from 125 to 1,000. The default is −100. This asks for
the largest positive player multiplier in the normalizer, assuming
the native strategy transmits the requested percentage. Keep all
other prices unchanged. Verify the values in the loaded database.

In the Windows XP2 core `4de40abf`, the Wonder call at RVA `52a2e3`
reaches the improvement evaluator at `530670`. Its adjacency path
calls the yield reader at `5309ef` and the normalizer at `530a0b`.
The latter function, `52b0f0`, scales by the yield definition, then
adds a player bonus capped at 9 to the default multiplier of 1.
The cap applies to this component. The final job also reflects the
value of the proposed replacement, remaining turns and other inputs.

**17 December, matched T175–199 on 131226137.** Raising the Farm
preference to the ceiling gained **zero operating turns** for the
target player. Both runs loaded the same T175 save (`b7b84e82af09`)
and the same Lua. Only the SQL weight changed. The loaded recovery
catalogue confirmed the 1,000 preference.

| Target | Earlier preference at 125 | Same activation at 1,000 |
|---|---:|---:|
| Environmentalism Solar Farm at 866 on T177 | 663 | 450 |
| Flax 866 harvested | T178 | T178 |
| First city Solar Farm request at 940 | 1,660 on T195 | 364 on T196 |
| Working Maize supply to 941 and 1013 lost | T198 | T198 |
| Maize 940 harvested by endpoint | T198 | No |
| All players' Service turns | 357 | 381 |

Meroë still reserved a Solar Farm at 940 on T198 at 2,220 after
the Farm disappeared. The surviving deposit could support a future
rebuild. The two Storekeepers had already lost supply. All 24 net
extra turns came from other players (+11 for player 2, +13 for
player 3 and a net zero for player 4). Leave the broad increase out.
Compare a deduction on the incoming Solar Farm on this same opening
using the ordinary 125 preference and the same early activation.

### Testing the competing improvement

The [Dumfries diagnostic](../../tools/native_ai/late_placement/lite_shared_supply_trial.py)
targets the incoming Golf Course rather than increasing the value of
building Farms on unworked land. The stock job evaluator scores the
proposed improvement even after a working one has been stripped. In
the Ghidra XP2 reference, NetValue at RVA 52a8c0 subtracts the old
improvement only while intact (call at 52ab6e). It evaluates the new
job at 52aeba. [AI-N184](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n184)
identifies both calls in the installed build checked again with REA.

Use the T175 save from 121226117 in `lean1`. Reuse the Farm preference
that activated on T174. Six ordinary private points shifted an earlier
Golf Course bid by 151. A diagnostic deduction of 36 points tests the
range of the 814 reservation on T182. The signal reaches competing
sites beside other matching Quarters as long as that player follows
the strategy. Check where the displaced job goes and look for repeated
replacement before considering a general rule.

#### Dumfries kept its Farm

The matched control `dumfries175-normal` and trial `dumfries175-recovered`
used save `086dabe43c1d` on 121226117. The first treatment stopped during
loading when Shadow shut down. After restoring CSC and the original
preferences, the replacement run used the same pin. Lua matched across
the finished arms. The SQL trial added a −36 Golf Course adjacency on
the existing Farm signal for Bakers and Tailors.

| T176–189, all 14 complete readings in common | Control | Trial |
|---|---:|---:|
| Storekeeper from Bakers 682 | 5 | 14 |
| Innkeepers from the same Quarter | 6 | 16 |
| All other Service turns | 98 | 98 |
| Total | 109 | 128 |

The treated replay had one additional reading on T190. Comparing all
raw rows would exaggerate the gain by ten turns. In the control the
Golf Course competed for 757 on T175, 181, 182 and 183. The Farm went
down twice and Maize disappeared on T183. In the trial the input stayed
intact through T190. Scotland reserved Golf Courses elsewhere, including
on 827, a resource-free Plains Farm next to Apothecaries 901 at reload.
No other Scottish last-working-input loss appeared during this trial.

**Scope of a shared price.** Run the [replacement screen](../../tools/native_ai/late_placement/lite_replacement_scope.py)
with `--start 60` on the two lean1 controls. The 131226137 restart
preserved the Builder competition log from T60. Compare the same
period on both seeds. Count successful job decodes immediately followed
by successful reservations, including repeat orders. Screen for Farm
industries already founded and the player's end-of-turn Farm strategy.

| Map and improvement | Reservations | Beside a mapped Quarter | Also active Farm price | Distinct plots exposed |
|---|---:|---:|---:|---:|
| 121226117 Golf Course | 50 | 16 | 3 | 1 |
| 121226117 Solar Farm | 74 | 14 | 0 | 0 |
| 131226137 Golf Course | 79 | 12 | 6 | 3 |
| 131226137 Solar Farm | 126 | 40 | 21 | 8 |

This screen excludes separate civic-boost orders. The strategy is
player-wide. On the second map all six Golf Course reservations with
an active price were on 1728, 1801 or 1802. All three were
resource-free when their Quarter was founded. A general deduction
could also steer jobs away from those plots. Keep the treatment
experimental while checking the Solar Farm replay and a narrower
activation rule. Preserve the existing preference for legal repairs.

### Reading native scores in short replays

The [plot diagnostic](../../tools/native_ai/late_placement/lite_plot_log.py)
temporarily enables `AICityBuildPlotLog` in UserOptions for a short
untimed replay. It saves the previous option and restores that entry
after Civ exits. The game controller captures type indices directly
from the loaded GameInfo. Keep the city, turn, plot and analysis pass
together when comparing values to accepted requests. Check the same
contract on a normal replay before drawing a conclusion.

The Ghidra XP2 reference calls LogAnalyzedPlots (3e75e0) both at
founding and after CalculateDistrictValues in the activation path.
The second call can therefore include propagated building value.
The logger prints two decimal places for each stored Q8 value in
definition order. A building or district row can still be ineligible
for selection, for instance through an existing reservation. The
first checks use the missed Tenochtitlan Hub on 131226137, Big Ben
and Huexotla's first request on 131226127. Keep the logger off in the
T250 series.

### Tenochtitlan already preferred the intended Hub site

The `balanced1` T75–86 replay on 131226137 logged 2,442 plot and item
values. Lite offered +18 at 2058 on T81 beside Bakers 2133, with
working supply on 2206. The city's Market forecast stayed at zero.
Its construction forecast was already supporting the Wind Mill.

| Turn | Hub 2058 | Best other owned Hub | Dam 2281 | Native district request |
|---|---:|---:|---:|---|
| 80 | 457.66 | 618.56 | 1,607.25 | — |
| 81 | 740.61 | 561.20 | 1,671.83 | — |
| 82 | 1,284.52 | 783.84 | 1,725.11 | Dam at 1,362 |
| 83 | 1,492.22 | 975.62 | 1,899.54 | Dam selected and founded |
| 85 | 859.66 | 870.52 | Completed | Apothecaries at 1,157 |

Tile 2058 led the owned Hub sites from T81 through T84. On T85 the
planner switched to lower confidence as the field changed. The best
Apothecaries location, 2060, scored 1,157.89. The signed pattern
helped identify a competitive site. For the next replay, test the
spare buyer forecast when the preferred producer is a direct
prerequisite of the intended seller. The Wind Mill can supply an
existing Granary and is one of the Bakery prerequisites. A future
Market can only trade with the Bakery. Keep the forecast separate
from credit for an existing sale.

**When was the request priced?** Among the city's Dam readings the
only one matching contract 1326 after integer truncation was 1,362.43
on T76 at 2281. Six turns later the AI submitted that amount. This
raised a timing question even though fresh scores appeared every turn.
Across the original AI seats in `plot-hub75b` and `plot-ben150`,
32 of 37 district submissions matched a same-turn value, three had
only earlier matches and two had no match. The [quote reader](../../tools/native_ai/late_placement/lite_plot_log.py)
retains all plot candidates for each amount, including ties.

**17 December, waiting for Buttress.** The matched `plot-hub75-parent`
trial used the same T75 opening `3eb52cb9af01`. The district tree already
reserved 2281 on T75 with an earlier trigger of 1,246. On T76 it decoded
the Dam at 1,362, reserved (61,30) and submitted a technology goal.
`AI_Research.csv` lists Buttress contract 1173 at 1,362 on T77–81.
The tree continued to reserve the plot. Buttress became owned on T82,
when the tree submitted production contract 1326 at 1,362. The Dam
completed on T84. Compare candidate prices at the successful trigger
decode and reservation, including any earlier research goal.

The trial allowed the Market forecast while the first Mill led the
building offers. Hub 2058 rose from 740.61 to 1,013.09 on T81 and
from 1,284.52 to 1,557.00 on T82. Both games submitted the same Dam
and then Apothecaries on T85. The T82 Hub exceeded the stored Dam
amount but the current Dam value was already 1,725.11. At the T76
decision the gap was 864.57. Keep the existing producer condition.

**Big Ben, separate T150 replay on 131226127.** In `plot-ben150`
the ordinary city analysis on T152 valued 2248 at 7,092.22 and
the other two sites at 7,280.29. The separate `Seek Target Wonder`
contract was 26,125 and the AI took the Farm on 2248. Plot 2320
already matched a T151 Neighborhood request at 1,186.41. Check
the Wonder task and other reservations before bidding harder.

The Ghidra reference for Windows XP2, `CityBuild::CheckForWonder`
at RVA `3e1930`, scans the per-plot building values for each Wonder.
The installed `4de40abf` equivalent starts at `3e11f0`. Across 258
instructions, 230 matched byte for byte. The remaining 28 changed
only the relative address in 25 calls and three data references.
REA confirmed the same installed scan and Q8 conversion
(`ev_3fc019a78ee4f1fdfcfff5d8fb11105bec1c8ad7aec0d7f4ce8046da40801a99`).
It skips rows that fail either of two flags, and skips a plot when
its reservation resolves to an active controller. It passes the
chosen coordinates and integer score (Q8 shifted right eight bits)
to a new behavior tree. In the loaded gameplay database the
`Seek Target Wonder` tree decodes Wonder Location and Wonder Present
Value at node 7 and reserves the plot at node 11. The later
production request can therefore reflect a choice already in the
save. Check the reservation timestamps against the earlier save.

For Big Ben on 2248, the first available analysis in the T150 replay
already quoted 27,896.15. The T151 quote fell to 6,713.91, before
the 26,125 request appeared. Neither of the other legal plots matched
that request on T150–152. The T125 replay starts one checkpoint
earlier and records all three sites alongside the city's district
and Wonder trees through T155. A changed order on reloading needs
to be evaluated against its own reservation history.

### Can one producer forecast replace the no-Base penalty?

On the four `sea1` maps, 376 of 559 city and Quarter combinations
that used a terrain deduction received the strong no-Base price.
Of those 376, 197 also received the ordinary deduction without a
target during the same game. Count distinct seed, player, city and
Quarter keys in `CSC_FLOOR_REVIEW` with the floor on. Separate positive
targets first, then use `CSC_LITE_NO_BASE` on the same review to
distinguish the two prices. A change in the price can leave both
sets of bindings on the city.

The [Madrid replay](../../tools/native_ai/late_placement/lite_compact_floor.py)
uses the T150 save on 131226137. Remove the strong terrain terms
only where no owned or accessible Base qualifies. Keep signed offers
and frontier checks intact. Both arms install the same definitions.
In one arm the property also deducts 96 private units from each
eligible Stage 2 producer. The district and producer each have an
inverse ownership requirement. Check the actual producer preview and
the T154 district decision. Any use beyond diagnosis also needs a
withdrawal check when the district starts and on an existing repair.

The [native aggregation rule](https://github.com/hennogous/civ6-ai/blob/main/references/engine/district-score-anatomy.md)
only admits positive future-building values. At most this trial
can remove the contribution from those producers. Terrain penalties
also affect the underlying site and can prevent the entire future
subtotal from entering. Keep the existing rules unless actual choices
justify replacing them.

**17 December, result.** Retain the terrain penalty. Both T150–159
arms used save `52bd03813f85` and removed the strong terrain terms
at the same review. The -96 Wind Mill preview appeared on T151,
remained through T156 and cleared on T157. **All 1,332 owned rows
matched** across both Quarters and both Mills. Madrid submitted
Bakers for 3,884 on T154 in both arms. Tile 2935 received its
foundation on T156 with no Base or Specialty. Both runs completed
it on T157 and had the same build queue file and 139 Service turns.

| T154 price | No deduction | Producer deduction |
|---|---:|---:|
| Wind Mill | 433.36 | 433.36 |
| Water Mill | 452.18 | 452.18 |
| Bakers at 2935 | 3,884.14 | 3,884.14 |
| Tailors at 2935 | 2,450.54 | 2,450.54 |

With the earlier terrain rule the T154 Bakers request was 2,526.
Preserve the site-specific channel even though the T150 replay
starting from this save still ended in a weak foundation. The
positive Shrine test used a different building and city state.

### Smaller penalty catalogue, offline experiment

The [terrain screen](../../tools/native_ai/late_placement/lite_compact_floor.py)
uses the recorded no-Base gate on 280 city and Quarter pairs. It includes
every potential land site within three tiles, including currently illegal
and foreign land. On the full opening maps, four matches of the existing
−6 rule suffice to cover the ordinary six-neighbor −24 penalty. Greedy
selection with stable terrain ties reduced 2,108 terrain terms to 1,261.
On 7,020 footprint comparisons the new price was −24 on 862, −30 on
2,240 and −36 on 3,918. These are possible rule counts for that one
penalty under full visibility. Existing attachments persist after use.

**Madrid changed industry on the same unsupplied plot.** The T150 pair
on 131226137 (`madrid-floor-sea1`, `madrid-floor-compact`) compared the
same decision in one city. The private Bakers preview on 2935 fell from
−21 to −27. The T154 request 3669 changed from Bakers at 2,526 to Tailors
at 2,450. Both used 2935 on T156 with no Base or Specialty. Both finished
on T157. The Tailors survey had eight sites, zero qualified targets and
no penalty. At least one site had Base but every supplied option was
rejected for protection or layout reasons.

Across all four sea1 games the most recent spatial survey in the 12
turns strictly before a foundation explains why the distinction matters.
These are survey outcomes before any conflict with another proposed plan.
The [reader](../../tools/native_ai/late_placement/lite_investment_results.py)
records this in `city_samples.origins.quarters[].screen`. Use `suggested`
separately for the post-arbitration site. The compact trial distinguishes
`rejected_penalty` from `no_base` so they can be tracked independently.

| Survey result | Foundations | Without owned Base | Ever operated for founder |
|---|---:|---:|---:|
| Positive target identified | 151 | 10 | 68 |
| Strong no-Base penalty | 25 | 25 | 0 |
| Ordinary penalty | 8 | 8 | 0 |
| No acceptable supplied layout | 6 | 3 | 0 |
| Acceptable but no safe clue | 8 | 1 | 4 |
| No recent survey | 1 | 1 | 0 |

The `compact1` experiment uses sea1 and its unchanged customer forecasts.
Use fewer terrain rules for the strong price and cover the rejected
layout case after the same visibility and frontier checks. Leave viable
layouts without a safe clue alone. The first T1 test uses 131226137.
Measure the change in all unsupplied foundations, city-bound rules and
wait time because a shift from one poor Quarter to another saves no slot.

**T250 on 131226137.** Leave compact1 outside the release. Both games
recorded 249 common Service readings and the six-profile comparison
retained 181 popup-free turn intervals.

| Outcome | sea1 | compact1 |
|---|---:|---:|
| Service turns | 2,152 | 2,178 |
| Outside Storekeeper | 1,039 | 996 |
| Dockmaster | 82 | 0 |
| Active Services T250 | 15 | 16 |
| Quarters founded | 56 | 54 |
| Started without owned Base | 14 | 14 |
| Last Base lost to later decisions | 10/42 | 16/40 |
| Bound Quarter rules at T250 | 2,712 | 2,429 |
| Mean wait in seconds | 8.91 | 9.02 |
| T201–250 mean | 16.21 | 16.64 |
| Maximum | 24.67 | 26.19 |
| Cities / population T250 | 54 / 678 | 57 / 633 |
| Production / net Gold per turn | 2,360 / 1,116 | 2,258 / 422 |

With both industries priced, Madrid again started Bakers on 2935 at
T156. Contract 3669 at T154 fell to 2,187 from 2,526. The two games
diverged elsewhere. A 10% reduction in bound Quarter rules here brought
no observed reduction in waiting time. The next local trial measures a
larger deduction in Madrid alone with fresh modifier IDs. Keep the same
frontier exception, avoid all changes to supplied bids and check which
district actually gets production.

The city API returns a numeric receipt from `AttachModifierByID`. The two
inspected builds have no matching city method for removing a binding
([AI-N203](https://github.com/hennogous/civ6-ai/blob/03f0966/references/engine/findings.md#ai-n203)).
Measure bound rules over the whole game. A property change can withdraw
the current yield without removing a rule from the census.

### Can pure penalties use fewer permanent bindings under fog?

On 131226137, compact1 had 1,377 bound Quarter rules at T100 versus
1,459 on sea1. Through T102 both had 24 starts, two without Base and
127 Service turns. Fewer terms on a fully explored map have little
impact if a city has already attached all 17 terrain types early.
On the four sea1 maps, 244 of 559 first uses of a terrain floor by a
city and industry were ordinary deductions without a target, 215
were strong deductions, 87 accompanied a positive target and 13 had
no owned site.

The [visible1 diagnostic](../../tools/native_ai/late_placement/lite_compact_floor.py)
starts again from sea1. It leaves all prices intact and keeps the full
fallback for signed offers. A pure deduction covers all revealed terrain
within four tiles. A newly revealed type can be missing until the next
survey. Border changes already mark the city due. The normal periodic
review provides a fallback. Check weak outcomes on new land before
adopting the change.

Run [the terrain test](../../tools/native_ai/late_placement/lite_terrain_coverage.py)
with `--partial` on the four sea1 output directories. With an artificial
hidden fourth ring, 204 city locations needed 1,310 terrain terms for
one ordinary penalty each, down from a full catalogue of 3,468. All
143,154 checks on known footprints agreed, including both orders of the
signed and unsigned surveys. These synthetic counts describe the first
attachment opportunity. Use the T1 game to measure lifetime bindings.

**T250 result, 131226137.** The visible-only shortcut applied 507 times.
All 925 site suggestions, 807 post-arbitration supply proposals, 322
customer price records, 170 Quarter observations, 596 other district
observations and 2,152 physical Service readings agreed with sea1 after
sorting each event family. Both games recorded 1,039 non-Storekeeper
turns and lost ten last Base inputs to AI decisions. End economies agreed.

| Same opening and 181 matched popup-free turns | sea1 | visible1 |
|---|---:|---:|
| Bound Quarter rules on 54 cities at T250 | 2,712 | 2,187 |
| Maximum rules per city | 95 | 74 |
| Mean seconds | 8.910 | 8.901 |
| T201–250 mean seconds | 16.214 | 16.481 |
| Maximum seconds | 24.67 | 25.02 |

Keep the original visibility fallback. Dropping 525 bindings saved
little time here and risks a weaker deduction when the border expands.
Use the matched retained-rule replay to check the engine cost directly.

## Three completed control maps, 16 December

The **previous Lite** build sets the higher Service target. The `restore5`
build led on production, population and net Gold. Full and previous Lite
were close on the two industries that Full plans explicitly. Use all
three comparisons to judge the incoming `sea1` build.

| T250 controls | Total Service turns | Outside Storekeeper | Bakers + Tailors | Cities | Population | Production | Net Gold |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stock | 132 | 2 | 132 | 148 | 1,583 | 4,703 | 1,182 |
| Previous Lite | 5,920 | 2,701 | 4,785 | 156 | 1,772 | 5,688 | 1,387 |
| restore5 | 5,834 | 2,196 | 4,980 | 161 | 1,919 | 6,067 | 2,819 |
| Full | 4,836 | 666 | 4,836 | 149 | 1,708 | 5,833 | 1,743 |

This table pools 131226127, 121226117 and 131226137. Economy columns
sum the three endpoint observations. Among customer opportunities first
available by T150, the intended seller served 13/40 for 1,211 turns on
previous Lite and 8/44 for 924 turns on `restore5`. That is 30.3 versus
21.0 turns per early opportunity. See [the definition](#early-customer-opportunities).

| Matched seconds per turn | T1–50 | T51–100 | T101–150 | T151–200 | T201–250 | Mean | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stock | 2.20 | 3.54 | 5.30 | 7.71 | 10.85 | 5.88 | 22.80 |
| Previous Lite | 2.59 | 4.62 | 7.27 | 10.64 | 14.29 | 7.83 | 26.48 |
| restore5 | 2.87 | 4.98 | 8.14 | 11.62 | 16.96 | 8.86 | 28.70 |
| Full | 2.58 | 5.34 | 7.55 | 10.82 | 14.08 | 8.02 | 26.89 |

The [reader](../../tools/native_ai/late_placement/lite_investment_results.py)
weights each band by its own shared popup-free intervals. The four
controls share 572 intervals overall. On 131226137 file analysis ran
alongside part of the previous Lite game. For the stock and previous
Lite pair alone, its extra time averaged 1.85 seconds across 191 turns,
or 1.61 seconds after excluding 13 overlapping intervals from both arms.
Retain the complete common sample as the headline and check late turns
again when adding the candidate.

## Follow-up candidate, 15 December

The `price1` release combines [customer pricing](standalone-lite-customers.md#keeping-complete-pairs-intact)
with a cheaper review schedule. The old seven results remain in their
original study. The new comparison points to them by profile and seed.
Only the inactive R2/SR localization action and its translation changed in
the installed base. Recheck the opening hash, game version, gameplay
catalogue and enabled mods before admitting a comparison.

The two previous candidate logs contained 3,505 full reviews and 2,721
urgent requests, of which 1,419 came from population changes and 764 from
mapped buildings. The new schedule uses the real capacity change and
prepares one citizen ahead of a normal new slot. A mapped building event
can refresh the existing chains alone when the survey is fresh and there
is no active layout or customer hint. An expired survey, supplier change,
queue-head offer or displaced footprint still gets the full pass. The
building refresh leaves the spatial review date intact.

Neon's review suggested partial checks for both growth and buildings.
Keep a full review for a genuine capacity transition because a newly
available district can immediately displace a supplier. Count events,
full surveys, second surveys, and building-only passes separately. Engine
turns include the different empires' own work. The previous Lua timer
reported whole seconds despite its microsecond label, so compare matched
popup-free times and review counts before attributing a speed change.

The controller reads `Desktop/Codex/csc-lite-placement-20261215/matrix`.
Use `lite_investment_results.py` with that root and
`--arms stock current restore5 price1 full` once a map has all five results.
The targets and review cadence are in the [roadmap](roadmap.md).

### Measuring early placements

The original two-review filter misses some quick decisions. The new
report keeps that series and adds an inclusive measure for a working
supplier and at least one available offer by T220. Match customer and
owner to the actual recipient ID on each shared Service reading. Count
whatever the district went on to receive, even if a different Quarter
became its supplier. The site match alone says nothing about causality.

| Two maps through T250 | Previous Lite | restore5 |
|---|---:|---:|
| Repeated opportunities / recipients ever active | 43 / 8 | 40 / 9 |
| Including one-off suggestions / ever active | 49 / 12 | 47 / 10 |
| Of those, active by T150 | 6 | 3 |
| Service turns at all those recipients | 1,027 | 696 |
| Service turns at recipients on suggested sites | 668 | 493 |
| Founded after any working-supply suggestion | 26 | 27 |
| First cue earlier than winning request / same turn / later | 23 / 1 / 2 | 26 / 0 / 1 |
| Last cue before the request matched actual site | 6 | 7 |

Use the native contract ID from the start row to find the submission.
Prepared cues count for timing even when capacity is still blocked.
In previous Lite the four one-off matches at Bergen, Kristiansand,
Mumbai and Stavanger produced 363 turns. Bergen and Kristiansand
submitted their Hubs a turn before the first working-supply suggestion.
Across the repeated cases, the first cue preceded every matched winning
request. Placement quality and follow-through deserve more attention
than simply issuing more reviews.

At 25-turn checkpoints the passive observer also counts attached versus
active site and building modifiers in its existing Service traversal.
The concentration metric is the maximum per native owner for a family.
Compare how counts grow with the number of cities. Earlier logs have
no census and cannot supply a zero baseline for modifier counts.

### Where working supply led by T150

The two completed maps in the original comparison (121226117 and
131226127) show a timing problem. At T100 previous Lite already had six
working-Base Quarters beside a completed customer outside the City
Center. The `restore5` candidate had three. By T150 it had overtaken
previous Lite in absolute numbers, but connected a smaller share of the
Quarters it had supplied.

| T150, both maps combined | Stock | Previous Lite | restore5 |
|---|---:|---:|---:|
| Completed, undamaged Quarters | 40 | 56 | 60 |
| With a working Base supplier | 3 | 32 | 42 |
| Also beside an operational mapped customer district outside the City Center | 0 | 13 | 15 |
| With working inputs for at least one such customer stage | 0 | 10 | 11 |
| With producer and customer buildings working at the same eligible stage | 0 | 6 | 7 |

The last row measures physical readiness. Service turns still require an
active benefit on the receiving district. Each Quarter contributes once
per row, even with multiple possible customers. The input check adds
Specialty for Stage 4. A Wonder only qualifies for the mapped building.

Of the other 27 supplied `restore5` Quarters, **12 saw their own city
found a mapped district elsewhere after the Quarter**. Three saw such a
district only earlier, ten had no local start of that kind, one had an
adjacent unfinished or pillaged district and one had uncertain origin.
Six of those 12 later cases were Tailors. Only one of 11 supplied Tailors
had a functioning adjacent customer district outside the City Center.
Prioritize the missed site decisions here. The other major gap was
investment in a customer at all, especially for Bakers (nine of the ten
without a local start).

The report uses the same seed's gameplay-derived adjacency relationships,
including unique replacements, to identify district types even for stock.
It accepts adjacent customers in a neighboring city. For a missing neighbor,
it checks starts in the Quarter's own city through that census. A district
can serve several Quarters. These counts locate cases for review, where
legality, supply at the time and better natural alternatives still matter.

### Terrain bindings to test from a fresh opening

The Sarpsborg replay had 2,321 bound Quarter rules across 27 owners at
T150, compared with 108 customer rules. Each new Quarter terrain and
price combination uses a city attachment that persists when switched off.
The census's active count reads the native owner's activation flag. The
city-center property and the site's actual yield preview tell us whether
the rule contributes to a bid.

The follow-up `terrain1` keeps `price1`'s scores. It restricts the blanket
penalty to the terrain types within four tiles of the city, once all
those tiles have been revealed. The scan is shared by the Quarters in
one city review. Neon identified a gap in the first draft, which considered
only currently legal footprints. A technology or border change between
reviews could leave a new rival underpriced. The fourth ring includes
neighbors of every potential site, even when the footprint currently
belongs to another city. Any fog restores the full set. Newly attached
rules remain available after their properties are retired.

The [offline coverage check](../../tools/native_ai/late_placement/lite_terrain_coverage.py)
tested the current Lua on the two recorded `restore5` opening maps at
all 103 eventual city locations where a penalty was used. All 133,488
ordinary, strong and signed terrain score comparisons agreed. With full
visibility, 281 city–Quarter pairs would use 2,163 of 4,777 terrain
terms for a single price, typically seven of 17. Fog, changes between
prices and attachments retained from earlier turns affect actual savings.
Compare from T1 to measure those costs. Loading an established city retains
its earlier attachments.

### Matched terrain result on 131226127

16 December. **Keep the four-ring optimization.** Both controller games
started at T1, resumed from T220 when the observer fell on T222 and
finished at T250. Sorting the corresponding Lua event payloads gave
identical records for all 2,423 physical Service links by turn, 872
other-district observations, 250 Quarter observations, 362 customer
prices and 1,114 Quarter site offers. Both had 1,681 spatial reviews,
31 building-only checks, 62 cities and the same final economy.

| Same two games, 196 common popup-free turns | price1 | terrain1 | Saved seconds |
|---|---:|---:|---:|
| T2–50 | 2.86 | 2.83 | 0.03 |
| T51–100 | 4.92 | 4.69 | 0.23 |
| T101–150 | 7.57 | 7.35 | 0.22 |
| T151–200 | 11.21 | 10.77 | 0.44 |
| T201–250 | 15.38 | 14.46 | 0.93 |
| Whole game | 8.36 | 8.00 | 0.37 |

Differences use unrounded samples. The T250 Quarter binding count fell
from 4,144 to 3,204 (23%). Across all six profiles on the 192 shared
intervals, the mean fell from 8.26 to 7.89 seconds, the maximum from
24.07 to 22.81 seconds. That still leaves a 2.50-second mean difference
from stock. Stock finished with 49 cities versus 62 here.

### Keeping the short terrain list on a coast

16 December. One hidden fourth-ring tile used to force all 17 terrain types
into the coverage check. For a land Quarter, look at its neighbors within
three tiles of the city. When every one of those neighbors is revealed
water, the unknown tile cannot contribute to any potential Quarter site.
The new check skips that tile without reading its terrain. A single hidden
inner tile or possible land approach still calls for the full list. A water
Quarter would always use the full list. This only changes standalone Lite.

The [offline coverage test](../../tools/native_ai/late_placement/lite_terrain_coverage.py)
uses the recorded city positions in four games and their T1 geography.
The same locations can recur between versions. For the coastal test,
conceal every fourth-ring tile behind known water. Compare private scores
with the complete catalogue for every land footprint including foreign,
currently unavailable and protected sites.

| Map and source | City positions checked | Positions with offshore fog simulated | Scores matched in clear / coastal tests |
|---|---:|---:|---:|
| 131226127 terrain1 | 60 | 43 | 77,760 / 37,656 |
| 121226117 price1 | 46 | 37 | 59,616 / 32,040 |
| 131226127 restore5 | 50 | 35 | 64,800 / 30,996 |
| 121226117 restore5 | 53 | 44 | 68,688 / 37,908 |

All 138,600 coastal comparisons agreed. To see the real opportunity in
games, count `CSC_LITE_OFFSHORE` once per successful city survey, then
compare actual Quarter bindings and matched player wait. A city may have
retained a full set from a previous review.

## First integrated results

### Map 131226127

The five profiles share 249 Service readings and 192 popup-free turn
times. The controller restored the `price1` game from T220 when the
original observer fell on T222. Its final receipts verify the endpoint,
process exit, preferences and installed package. The common timing window
is slightly smaller than the original four-profile comparison below.

| T250 measure | Stock | Previous Lite | restore5 | price1 | Full |
|---|---:|---:|---:|---:|---:|
| Total Service turns | 23 | 2,508 | 2,516 | 2,423 | 1,854 |
| Outside Storekeeper | 0 | 1,210 | 995 | 1,055 | 287 |
| Bakers | 23 | 1,953 | 2,017 | 1,690 | 1,854 |
| Tailors | 0 | 9 | 0 | 488 | 0 |
| Apothecaries | 0 | 546 | 499 | 245 | 0 |
| Distinct active links over game | 1 | 32 | 28 | 31 | 19 |
| Active at T250 | 0 | 23 | 22 | 23 | 18 |
| Founded with Base / starts | 5/42 | 42/56 | 40/46 | 50/60 | 27/41 |
| Both material classes at foundation | 2 | 3 | 5 | 5 | 2 |
| Observed Service returns / interruptions | 0/1 | 8/17 | 9/15 | 9/17 | 5/6 |
| Cities | 49 | 54 | 49 | 62 | 43 |
| Population | 536 | 658 | 580 | 712 | 535 |
| Production per turn | 1,570 | 2,136 | 2,008 | 2,204 | 1,781 |
| Net Gold per turn | 536 | 592 | 713 | 810 | 389 |
| Mean seconds | 5.39 | 8.06 | 8.77 | 8.26 | 7.66 |
| T201–250 mean seconds | 9.97 | 14.61 | 16.10 | 15.32 | 12.68 |
| Maximum seconds | 19.38 | 26.21 | 28.70 | 24.07 | 23.11 |

**Where the stronger price helped.** Of 29 opportunities with working
supply and at least one available offer by T220, Lite upgraded 22.
The city founded 12 of these districts and placed 11 on an upgraded
site. Ten went on to receive a Service. Of the seven other opportunities,
four districts were founded, one on the proposed site. Across all offers,
`price1` hit 12/16 proposed placements compared with 6/19 for `restore5`
and 8/17 for previous Lite. The matching sites earned 728, 337 and 659
Service turns respectively. Different empires generate different offers.
Compare the [matched replays](standalone-lite-customers.md#integrated-price1-replays)
for the effect on specific choices.

**Where it fell short.** `price1` gained 60 non-Storekeeper turns over
`restore5` and lost 93 total. Tailors' 88 Dockmaster, 387 Sacristan and
13 Stage 4 turns came alongside declines for Bakers and Apothecaries.
The first Incense Bearer only opened on T199. By T250 there were 34
working-Base Quarters, 14 with an operational mapped customer beyond the
City Center and 11 with the two relevant buildings for a supplied stage.
Of 12 supplied Quarters that saw a later local customer placed elsewhere,
five Bakers saw only Stage 4 districts. Check Specialty before treating
these sites as lost opportunities for immediate Services.

**Timing.** The new schedule ran 1,681 spatial surveys versus 1,775 on
`restore5`, plus 31 building-only checks. By T250 it had 4,144 bound
Quarter rules on 62 owners. The mean remained 2.87 seconds above stock.
The paired `terrain1` game will test cheaper rules from the same opening.

### Map 121226117

The five profiles share 249 Service readings and 190 popup-free
timings. Full published all 249 packets, with no reported failure.

| T250 measure | Stock | Previous Lite | restore5 | price1 | Full |
|---|---:|---:|---:|---:|---:|
| Total Service turns | 0 | 1,070 | 1,193 | 1,310 | 1,491 |
| Outside Storekeeper | 0 | 203 | 265 | 627 | 148 |
| Bakers | 0 | 867 | 1,193 | 683 | 1,491 |
| Tailors | 0 | 9 | 0 | 502 | 0 |
| Apothecaries | 0 | 194 | 0 | 125 | 0 |
| Distinct active links over game | 0 | 11 | 14 | 15 | 16 |
| Active at T250 | 0 | 7 | 6 | 12 | 14 |
| Founded with Base / starts | 4/46 | 35/47 | 44/54 | 31/38 | 28/48 |
| Both material classes at foundation | 0 | 3 | 8 | 3 | 10 |
| Observed Service returns / interruptions | 0/0 | 0/4 | 4/12 | 1/4 | 1/3 |
| Cities | 50 | 48 | 54 | 46 | 51 |
| Population | 519 | 553 | 654 | 570 | 592 |
| Production per turn | 1,440 | 1,574 | 1,862 | 1,669 | 1,832 |
| Net Gold per turn | 355 | 511 | 1,123 | 819 | 857 |
| Mean seconds | 6.24 | 7.54 | 8.90 | 7.51 | 7.79 |
| T201–250 mean seconds | 11.75 | 14.32 | 17.81 | 14.89 | 14.95 |
| Maximum seconds | 22.80 | 24.71 | 27.87 | 28.22 | 26.89 |

**Why no Innkeeper?** Through T225 the 25-turn censuses found no
operational Bakers beside a Commercial Hub. At T200 six had working Base,
including three with an operating Stage 3 producer. At T250 one Hub
stood beside a Bakers without working Base or the corresponding buyer.
Only Meroë had a working-supply Hub opportunity admitted by T220. The
Hub went to 1838 instead of 1687. The earlier 18-weight offer had
changed to an exact four-neighbor pattern with weight six by T114,
before the T126 submission. The upgrade count records an earlier offer,
so inspect the actual price before the winning request as well.

Other cities, including Roxburgh, repeatedly had stronger natural Hub
sites elsewhere. The next candidate considers ordinary adjacency for a
future Stage 2 or 3 host while comparing close Quarter locations, even
before the host unlocks. Keep the 24-preview budget and the normal
customer unlock and natural-site checks. The `CSC_LITE_FUTURE_TERRAIN`
marker records a locked host winning the local terrain comparison.

### Two maps with all five profiles

The following means use the same 382 popup-free turns. The population,
Production and net Gold columns sum the two endpoints. Use the original
maps above to check whether growth and output improved on each seed.

| Profile | Service turns | Outside Storekeeper | Bakers + Tailors | Mean seconds | Cities | Population | Production | Net Gold |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stock | 23 | 0 | 23 | 5.82 | 99 | 1,055 | 3,010 | 891 |
| Previous Lite | 3,578 | 1,413 | 2,838 | 7.80 | 102 | 1,211 | 3,710 | 1,103 |
| restore5 | 3,709 | 1,260 | 3,210 | 8.84 | 103 | 1,234 | 3,870 | 1,836 |
| price1 | 3,733 | 1,682 | 3,363 | 7.89 | 108 | 1,282 | 3,873 | 1,628 |
| Full | 3,345 | 435 | 3,345 | 7.73 | 94 | 1,127 | 3,613 | 1,245 |

The two industries explicitly managed by Full were within 18 turns
in aggregate. Full led the second map by 306 turns for those industries.
`price1` spent 2.07 extra seconds per turn versus stock. The separate
terrain comparison retains its own matched timings above.

**Adjusting for expansion.** At T25, T50 and each subsequent 25-turn
census through T250, count the actual AI cities and the active links
on the same reading. Add the observations over both maps before dividing.
A city can support several Services. The main turn-time measure remains
the matched player wait.

| Profile | City observations | Active links per 100 cities | Outside Storekeeper per 100 | Bakers + Tailors per 100 |
|---|---:|---:|---:|---:|
| Stock | 577 | 0.2 | 0.0 | 0.2 |
| Previous Lite | 573 | 27.4 | 11.0 | 21.5 |
| restore5 | 593 | 27.5 | 9.3 | 23.8 |
| price1 | 589 | 27.8 | 12.6 | 25.0 |
| Full | 563 | 26.5 | 3.6 | 26.5 |

Across both maps `price1` delivered 3,733 Service turns versus 3,709 for
`restore5`, including **1,682 versus 1,260 outside Storekeeper**. Tailors
gained 990. Bakers lost 837 and Apothecaries lost 129. Of 35 upgraded
opportunities, 18 led to foundations and 16 of those used an upgraded
plot. The 45 total available offers led to 22 foundations, 17 matches
and 1,245 Service turns at those matches. Previous Lite had 9 matches
in 26 foundations and `restore5` had 8 in 27. Keep the precision gain.
Recover the missing early layouts before increasing prices across all
customer types.

### Did the intended Quarter actually sell to its customer?

**16 December. In the first two price1 games, 16 of 17 customers placed
on the last suggested tile received an active Service from the planned
Quarter.** All 17 finished construction. The five founded elsewhere
recorded zero turns with their intended seller. The largest remaining
opportunity in this group is getting more of the right districts started.

| Both maps | Opportunities / founded | Founded on last proposed plot | Planned seller identified / served | Service turns from planned seller / all sellers at those recipients¹ |
|---|---:|---:|---:|---:|
| Previous Lite | 49 / 26 | 6 | 23 / 8 | 575 / 1,027 |
| restore5 | 47 / 27 | 7 | 26 / 8 | 608 / 696 |
| price1 | 45 / 22 | 17 | 22 / 16 | 1,154 / 1,245 |

¹ The second number counts all recipients in the founded group, including
cases where the earlier plan could not be joined. For example, on 121226117
Oslo's Holy Site received 233 Service turns, 142 from the intended Quarter.
The [reader](../../tools/native_ai/late_placement/lite_customer_investment_results.py)
includes cities with a working-supply offer by T220 even if it appeared
only once. It uses the last matching district offer strictly before the
winning submission, including a prepared offer. Match the saved plan on
the same turn by city, district and plot. Require a single seller identity
observed by then. Count each verified turn with the same owner, producing
district ID and receiving district ID. A successful alternative can still
serve a different supplier.

**Oslo on 131226127 explains the missed exchange.** Norway nominated
Theater Square 838 on T191, founded it T193 and finished it T198. It
started an Amphitheater that turn. Tailors 765 and the buyer satisfied
the readiness check for Opera and Ballet on T200–216. Tromsø submitted
St. Basil's Cathedral on T209 (contract 5121) and started it on Sheep
690 on T216. The T217 supplier record shows the last working Base gone.
Opera and Ballet unlocked T220. The T225 census still had the Fashion
House, Amphitheater and working Specialty, with no Base left. Keep this
case for testing protection across city boundaries. The existing Lite
district penalties exclude the Wonder's separate placement decision.

### Early customer opportunities

Count the first available working-supply suggestion by T150 and follow
that city and customer type through T250. Include one-off suggestions and
those that never reach production. Credit only the Service links with the
identified pre-submission seller as described above. Report both counts
since reducing the number of offers can increase a ratio.

| First two maps | Early opportunities | Founded | Planned sellers identified / served | Their Service turns | Turns per opportunity |
|---|---:|---:|---:|---:|---:|
| Previous Lite | 30 | 21 | 18 / 6 | 530 | 17.7 |
| restore5 | 31 | 19 | 18 / 4 | 479 | 15.5 |
| price1 | 23 | 13 | 13 / 8 | 873 | 38.0 |

The third map, 131226137, sets a harder benchmark. Previous Lite
generated 681 turns from ten early opportunities including nine
foundations. The `restore5` control also founded nine customers and
yielded 445 turns from thirteen opportunities. Compare `sea1` against
both controls. Check total output as well as efficiency.

**A failed Quarter layout in Meroë.** On this map both controls proposed
Tailors at 941 beside the Farm on Flax 866. In `restore5` the solver gave
941 a local advantage of 12 on T23. On T24 the AI submitted Tailors
contract 291 for 272 and reserved coordinates (52, 11), plot 866.
T25's updated clue still aimed at 941 and T26's foundation occupied
the Flax itself. Plot 941 now had a Farm. The T23 signal preceded the
reservation. A later change to a neighboring improvement can alter the
value of the pattern. Check this case in the integrated game before
raising the price across the board. Seven of the 17 barren starts in
this control came on T228 or later.

### Why Storekeeper fell by 398 turns

The two maps diverged at different times. This comparison uses completed
Service readings and the same ten 25-turn censuses per game.

| Map and release | T1–100 | T101–150 | T151–200 | T201–250 | Distinct Storekeeper links |
|---|---:|---:|---:|---:|---:|
| 131226127 restore5 | 111 | 328 | 522 | 560 | 14 |
| 131226127 price1 | 117 | 342 | 410 | 499 | 17 |
| 121226117 restore5 | 64 | 209 | 363 | 292 | 11 |
| 121226117 price1 | 60 | 100 | 248 | 275 | 7 |

On 131226127 the new build led by 20 turns at T150. It opened three
more links overall, but three first opened on T230 or later. At the
checkpoints an intact Bakers beside a complete City Center and a Base
deposit had both buildings but lacked working supply 13 times, up from
two. Three suppliers were removed by a Wonder, Dam and harvest. A
pillage on T183 interrupted working Base at two Quarters sharing Cattle
878. Both regained supply on T245.

On 121226117 the second Storekeeper started on T76 and the third only
on T156. The number of intact Bakers observations with Base and an
adjacent operational City Center fell from 62 to 37. The latter 37 already
had a Granary in 36 observations, a Mill in 32 and working supply in 30.
The early losses were Rice 2141 under a Wonder (T42), Flax 678 under
a Dam (T60) and Rice 1930 under a Dam (T87). These are the first readings
without the deposits. [Stirling's earlier matched test](standalone-lite-supply.md#water-infrastructure)
found only one Dam site and the same request even after a deduction.
Raising the Granary forecast or making that sole site less attractive
looks unlikely to solve the early loss.

**Look for backup supply first.** Across both maps and all three Lite
versions, consider founding owners retained through 50 turns, starts by
T200 and complete matches between the recorded Base count and the map's
Base tags. Within that window 15 of 20 Bakers with multiple Base deposits
operated a Service, versus 10 of 23 single floodplain cases and 26 of
58 other single deposits. The last deposit disappeared in 8 of 23 single
floodplain cases, seven under Dams. Keep useful river layouts viable.
Check for an equally good site with a second supplier before applying a
general penalty to floodplain resources. The small sample includes
repeated geography across builds.

## Original comparison

14 December 2026. Small Continents, Online, five AI seats and one observer,
through T250. Windows Steam XP2 `4de40abf`. All games use the three-Quarter
gameplay package and policy performance fix. RHAI5 is parked.

**Paused after seven games.** The four registered seeds in play order
are 131226127, 121226117, 131226137 and 141226147. The last is new.
The Full opening on 121226117 closed with settings restored. Henno
redirected testing to customer placement before the eighth game.

| Profile | Treatment |
|---|---|
| Stock | CSC gameplay with no CSC guidance |
| Previous Lite | [Cost-scaled Service research](https://github.com/hennogous/civsupplychains/commit/c8da4da6) and earlier supplier protection |
| Candidate | [restore5](https://github.com/hennogous/civsupplychains/commit/8a5438b8), including the early buyer, Stage 4 pairs, Specialty ranking, no-Base penalty and conditional recovery |
| Full | Pinned Dev CE and the independent Full planner. Its managed bids cover Bakers and Tailors. The generic connectors also recognize Apothecaries. |

Stock and Lite use the same T1 save per seed. Full requires a separate
CE opening. The [game driver](../../tools/native_ai/late_placement/lite_investment_benchmark.py)
checks the map signature, roster, starts, active mods, profile hashes and
restoration. The [report](../../tools/native_ai/late_placement/lite_investment_results.py)
uses only turns measured across all four games for that seed. Run with
the study root `Desktop/Codex/csc-lite-investment-matrix-20261213` and
`--arms stock current restore5 full`. Use `--seeds` to select completed maps.

## 131226127

249 shared Service readings and 195 shared popup-free turn times. Each
Service turn is one active physical link on one turn. Placement counts
use owned deposits at foundation, including unimproved ones.

| Measure | Stock | Previous Lite | Candidate | Full |
|---|---:|---:|---:|---:|
| Total Service turns | 23 | 2,508 | 2,516 | 1,854 |
| Outside Storekeeper | 0 | 1,210 | 995 | 287 |
| Bakers and Tailors only | 23 | 1,962 | 2,017 | 1,854 |
| Apothecaries | 0 | 546 | 499 | 0 |
| Distinct links ever active | 1 | 32 | 28 | 19 |
| Active at T250 | 0 | 23 | 22 | 18 |
| Founded with Base / starts | 5/42 | 42/56 | 40/46 | 27/41 |
| Both material classes | 2 | 3 | 5 | 2 |
| Supply interruptions restored | 0/1 | 4/13 | 7/11 | 5/6 |
| Cities at T250 | 49 | 54 | 49 | 43 |
| Combined Production at T250 | 1,570 | 2,136 | 2,008 | 1,781 |
| Mean seconds | 5.43 | 8.13 | 8.85 | 7.71 |
| Maximum seconds | 19.38 | 26.21 | 28.70 | 23.11 |

**The customer link remains the main weakness.** By T100 the candidate
had ten completed Bakers with working Base and no completed neighboring
Hub. Previous Lite had seven with working Base, two with Hubs. The first
Innkeeper slipped from T85 to T126. The candidate lost 218 Innkeeper
turns, almost the entire 215-turn drop outside Storekeeper. It established
six Innkeeper chains compared with eight previously.

For repeated working-supply suggestions the candidate got 16/21 customer
districts completed, including five exact placements, versus 11/23 and
four exact previously. Twelve candidate opportunities received a future
buyer and nine of those had a matching district submission from the offer
turn onwards. See [the customer study](standalone-lite-customers.md) for
the opportunity definition and the separate decisions.

**Timing.** The candidate achieved 136% of Full's added Service turns
and took 150% of Full's added wall time over stock. The different cities,
population and production all contribute to wall time. During the previous
Lite run the observer switched at T235. The comparison uses the restored
prefix and tail. A local binary analysis also overlapped part of that run.
Full published on all 249 monitored turns without failure.

## 121226117

249 common Service readings and 193 shared popup-free turns for these
three completed runs. The previous and candidate games shared the same
stock opening.

| Measure | Stock | Previous Lite | Candidate |
|---|---:|---:|---:|
| Total Service turns | 0 | 1,070 | 1,193 |
| Outside Storekeeper | 0 | 203 | 265 |
| Apothecaries | 0 | 194 | 0 |
| Founded with Base / starts | 4/46 | 35/47 | 44/54 |
| Both material classes | 0 | 3 | 8 |
| Supply interruptions restored | 0/0 | 0/4 | 3/11 |
| Cities at T250 | 50 | 48 | 54 |
| Combined Production at T250 | 1,440 | 1,574 | 1,862 |
| Mean seconds | 6.29 | 7.58 | 8.94 |
| Maximum seconds | 22.80 | 24.71 | 27.87 |

Across both maps the candidate gained 131 Service turns, from 3,578
to 3,709. It lost 153 outside Storekeeper, from 1,413 to 1,260.
The candidate completed 24 customer districts in 40 repeated working
supply opportunities, with **seven on a proposed tile**. Previous Lite
completed 18 in 43, five on a proposed tile. Stronger investment in a
district needs stronger site selection to turn into a trading pair.
See [the matched site experiments](standalone-lite-customers.md#pricing-a-specific-footprint).
