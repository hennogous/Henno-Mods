# Gameplay QA, 31 December 2026

This is a running coverage record. The public rules in [design](../../../design/README.md)
define the expected results. A passing row covers the named cases only.

## Standard play at a glance

The loaded database contains three Quarter districts. The manifest parks
Blacksmiths, Brewers, Carpenters, Goldsmiths and Stonemasons in
`CSC_ParkedQuarters`. They have no playable district in these runs.
The tests below span revisions. Later fixes and retests supersede the
earlier observations for the changed mechanics.

| Playable chain | In-game checks | Additional checks |
|---|---|---|
| [Bakers](../../../design/quarters/bakers.md) | Water and Wind Mills, Bakery, Café, local customers, bread, cake and Storekeeper flour | Mills at river and hill sites, Zoo and Ferris Wheel, Granary, Market, shared materials, first build and repair |
| [Tailors](../../../design/quarters/tailors.md) | Textile Workshop, Tailor, Fashion House, supply loss, domestic and international trade | Dockmaster, Temple, Amphitheater, three Wonder hosts, gift, recapture and reload |
| [Apothecaries](../../../design/quarters/apothecaries.md) | Herbalist, Apothecary, Alchemist, supply loss, domestic and international trade | Shrine, Surgeon healing control, Pharmacologist, Seowon, Kelp, Genroku and transfer |

| Shared area | Evidence in this record |
|---|---|
| Construction, specialists, boosts, Historic Moments, Pantheons, policies and Great People | [Live coverage](#live-coverage), [standard rules](#standard-rules-with-csc-alone), [recruitment](#native-recruitment-on-the-standard-tree) |
| Map and resource options, optional gameplay mods and game modes | [Combined game](#combined-compatibility-game), [BBG](#babylon-bbg-751-and-mc), [Oceans](#oceans-mode-and-the-trade-reader-fixed-in-d1af4c2f) |
| Trade previews, routes, lens and Services | [Storekeeper](#adopted-storekeeper-rule), [Grand Eras](#grand-eras-and-flour-exports), [UI controls](#city-tooltips-policy-cards-and-portraits) |
| AI decisions | [Standalone opening](#standalone-ai-opening), [RomanHoliday pairing](#grand-eras-and-flour-exports) |
| Ownership, interrupted payments, recovery and limits | [Transfer tests](#building-payments-after-transfer), [outstanding coverage](#remaining-coverage-by-phase) |

## Reproduce the five-city comparison

Use the [FireTuner workflow](gameplay-qa.md) with a fresh main gameplay
package, DX11, Gathering Storm, Brazil, Tiny Continents, four players, three
city-states, game seed 18122601 and map seed 18122602. Start with CSC and
official content. Repeat with Monopolies & Corporations and removal of
passive city bonuses. The controls used revision `611b79c7`. The policy
replay used the fix in `2363b0db` and a separate, rejected Storekeeper
experiment described below.

Found the capital at 1311. These are **observed** plot indices. Revalidate
terrain, ownership, resources, district and improvement eligibility each
time. Use Settlers and the normal city purchase operation. The tests
accelerated population, research, resource placement on eligible plots,
construction and improvement changes. They did not terraform the sites.

| City | Quarter | Base | Specialty | Stage 2, 3 and 4 customers |
|---|---|---|---|---|
| 1496 | Water Mill 1435 | Bananas 1376 | Cocoa 1375 | Granary 1496, Market 1434, Zoo 1436 |
| 834 | Tailors 833 | Cotton 893 | Silver 894 | Lighthouse 832, Temple 773, Amphitheater 774 |
| 1516 | Apothecaries 1577 | Spices 1578 | Copper 1636 | Shrine 1517, Armory 1637, University 1576 |
| 709 | Wind Mill 649 | Maize 589 | Wine 708 | Granary 709, Market 588, Zoo 650 |
| 1642 | Wind Mill 1582 | Rice 1521 | Wine 1581 | Granary 1642, Market 1522, Ferris Wheel 1583 |

Use separate commands for setup and inspection. City and UI state can
settle at different times. Check actual ownership after purchases and
wait for the natural wonder popup to finish. Read Great Person rates by
class **Index** after the turn rolls over. The first turn returned zero
even for vanilla districts. A diagnostic using a class hash interrupted
the initial session. The subsequent M&C runs used indices.

## Confirmed defects

### Rural Crafts, fixed in 2363b0db

With one intact buyer, the card should add one Production per plot.
The activation flag and buyer count were both 1 on all five sites. On
the first build, the three Mills worked but the Workshop and Herbalist
gained nothing. Their gates still required adjacency to the owner of the
policy. The generator excluded only the shared Bakers requirement ID.
Filtering by requirement type keeps the material test and the buyer count.

| Plot | No card | Old card | Fixed card |
|---|---:|---:|---:|
| Bananas | 3 | 4 | 4 |
| Cotton | 2 | 2 | 3 |
| Spices | 3 | 3 | 4 |
| Maize | 2 | 3 | 3 |
| Rice | 1 | 2 | 2 |

These are UI plot Production values. With the new card active, Cotton
and Spices Corporations lost exactly one Production each on unslotting.
The gameplay contract now checks the actual gate members for one through
six buyers. The QA regression database also clears old Bakers M&C rows
before replaying the source in memory (`e407cc89`). Previously all 14
material regression tests failed during setup after an M&C game.

### Storekeeper growth, original behavior

Measure `city:GetGrowth():GetOtherGrowthModifier()` in PlotInfo after
each operation. Remove and restore the only Base improvement while
leaving the Granary, Mill and Specialty improvement intact. On the first
activation the native growth effect adds 25/256. Removal subtracts 26/256.
Each full cycle therefore costs the city 1/256 of its growth rate, or
0.390625 percentage points. Both Mill types reproduce it. Four more cycles
reduced 24/256 to 20/256 while the untouched third Mill stayed at 24/256.
The overall modifier also changed. The error persisted into the next turn.

An experimental Amount of 10.15625 in the native growth modifier reached
the game database and the live modifier definition but still produced
25/256, 24/256, 23/256 and 22/256 on successive activations. The control
stayed at 25/256. We rejected this change.
Gross Food and surplus growth have different effects on play.

The turn-four save retained 21/256, 21/256 and 24/256 in the three
Mill cities on reload. No additional loss occurred on this reload.
The game's UI exposes a getter. No corresponding gameplay setter was
available. The observed rounding is consistent with integer percentage
handling. The exact native conversion has not been traced.

The combined game below supplied a control using the base game's Colonial
Offices card. Slot it in Classical Republic, replace it with Charismatic
Leader and repeat. At 1576, 306 and 442, all on continent 27 without
Mills, the readings in 256ths were 0, 38, -1, 37 and -2. The Water Mill
at 670 went from 25 to 63 to 24 to 62 to 23. The capital on continent
41 stayed at 0 and the Wind Mill at 1609 stayed at 25. This reproduces
the loss without any change to a CSC supply chain.

### Stale Service badges after reload, fixed in a8efecc4

Load the combined game below. Open Apothecaries, focus on the
Pharmacologist at 705 and remove the Gold Mine at 825. The capital lost
the Alchemist import and the supplier flag became zero, but the lens
continued to advertise the Service. A forced refresh removed the badge.
Restoring the Mine left the badge missing until another forced refresh.
The visible panel belonged to a hidden context. Showing it restored
refresh callbacks but also revealed more than 40 updates in a second.

The fix shows the context at attachment and coalesces known changes.
Unclassified GameCore publishes check for silent damage at most once
per second. On a fresh launch with the same turn-nine save, both Mine
removal and Alchemist pillage changed the observed pin set from
704/705/764/765 to 704/764/765. Both repairs restored 705. Four idle
seconds produced four updates. Closing cleared the pins and modal lens.
These are live UI event results. No screen captures or desktop input
were used.

## Live coverage

| Area | Observed |
|---|---|
| Adjacency | All five Quarters reached 2 Production and 3 Gold before Mills. A Water Mill on three river edges and both hill Wind Mills added 1 Production each. Checked reciprocal yields including Brazil's Street Carnival and Copacabana. |
| Construction | The river site offered both Mills, the dry sites only Wind. After either Mill, neither alternative was available. All five Stage 4 buildings were built before Stage 3. Accelerated placement does not prove every production prerequisite. |
| Transactions | At 13 population each Stage 2 seller reached 3 Production and 3 Gold with its two local buyers and one outside customer. Stage 3 population Production read 0.4, 0.5, 0.9, 1, 1.3 and 5.5 at 4, 5, 9, 10, 13 and 55 citizens. Stage 4 seller Production and Gold and customer yield increments were 0, 1, 1, 2, 2 and 11. |
| Materials | See the [matched ordinary and M&C checks](gameplay-qa.md#material-plot-returns). In this run upgraded Cocoa, Cotton, Spices and Wine in place. The Stage 2 inputs rose from 1 to 2 to 3, and Café Food from 2 to 3 to 4 including the local Mill. Silver in the Cotton city was ineligible for a second Industry. |
| Services | No grants before unlock. All 15 host locations matched. Losing Specialty disabled just Stage 4. Losing Base disabled all three. Supply and art flags recovered on replacement. Housing, Tourism, Faith and Science followed their gates. A damaged Warrior in the Surgeon city went from 50 to 40 damage and the control stayed at 50. |
| Great Person points | Across supplied, unsupplied and restored turns the deltas were 6 Engineer, 3 Merchant, 2 Prophet and 1 each General, Admiral, Scientist and Artist. All seven rates recovered exactly. |
| Research and Moments | All seven standard boosts triggered, including Engineering from two Bakers' Quarters and Guilds across cities. All three Splendid records appeared. First Service and all three Thriving records appeared after the unlocks. |
| Domestic trade | Four native routes, 1311 to 1496, 834 to 709, 709 to 834 and 1642 to 1516. Each imported both stages. Specialty loss removed just that channel, Base loss cleared both, restoration recovered all eight sales. Confirmed seller payouts, origin Amenities and Genroku's extra Science and Gold. |
| Policies | All three adjacency cards doubled their own Quarter values. Market Rights added one Amenity at each bread Market. Great Exhibitions gave 6 Tourism per active producer. Journeymen gave 4 Production and 2 Gold at two workers and zero at empty sites. Army Commissariat counts rose from one to two for distinct domestic goods. |
| Great People | Activated all three Pioneers, Wang Zhen, Harry Bailly, Li Shizhen, Kılıç Ali Pasha and Caterina Sforza. Combined observations included +2 route capacity, +200 Gold, Steam Power Eureka, +1 Granary Food, +3 Mill Production, +2 Herbalist Science, one Caravel and one Medic. Chemistry was already boosted. |
| Pantheons | Founded Threads of Fate through the player operation. Cotton and Silver gained one Faith each. All eight other test plots stayed unchanged. |
| Reload and damage | Reloaded turn four via the main menu. All 15 Service buildings remained at the same locations and all seven awards retained their original turn and 17 points in total. All four routes still imported both stages. Pillaging Stage 3 removed only the consumer channels, pillaging Stage 4 removed only the specialty channels, and each repair restored all eight sales. |

Pillaging Stage 2 alone stopped that building's own exchange and Service.
The intact downstream buildings still traded with improved materials
present. This follows the material-based [local supply definition](../../../design/extras/glossary.md).
The local input from the damaged producer itself disappeared.

The offline run passed 270 tests plus 1,057 subtests in the Quarter and
adjacency suites, 10 separately invoked local Mill tests, and all 12
standard, Grand Eras and Extended Eras gameplay contract checks. The
Great People and timeline simulations are additional checks. Their
simulated cases do not count as in-game evidence.

## Combined compatibility game

Used `e407cc89` and the same seeds, with animal resources on, map
assistance off, removal of unused resources on and no M&C. The selected
content changed map generation. The capital was at 1183. Enabled Grand
Eras, Extended Eras, Garden District, City Lights, Resourceful 2, Latin
American Resources, Cannabis and Hemp, Sukritact's Resources and Oceans,
Truly Abundant Resources, More Lenses, Better Trade Screen, Better Report
Screen, Extended Policy Cards, Detailed Map Tacks, Real Great People and
Sukritact's Simple UI Adjustments. Oceans was installed and enabled but
its separate game mode was off. No Kelp existed in this game. Loading a
mod does not verify its UI.

| City | Quarter | Improved Base and Specialty | Related plots |
|---|---|---|---|
| 1609 | Wind Mill 1669 | Cattle 1670, Honey 1729 | Market 1730, Garden 1610 |
| 824 | Apothecaries 765 | Aloe 766, Gold 825 | Armory 704, University 705, Shrine 764 |
| 953 | Tailors 894 | Llamas 833, Dyes 954 | Rural Community 895, Theater 893 |
| 1971 | Tailors 1911 | Bamboo 1851, Cashmere 1852 | Temple 1912, Urban Borough 1972 |
| 670 | Water Mill 669 | Cattle 668, Maple 730 | Rural Community 729, Garden 610 |
| 1576 | Tailors 1575 | Sheep 1574, Gold 1515 | Temple 1634, Theater 1635, Lighthouse 1514 |
| 1902 | Tailors 1901 | Hemp 1842, Silver 1841 | Theater 1961, Bolshoi 1962 |
| 306 | Tailors 305 | Bamboo 366, Dyes 365 | Theater 245, Broadway 246 |
| 442 | Tailors 382 | Sheep 381, Silver 441 | Harbor 321, Sydney 322 |
| 1496 | Tailors 1435 | Sheep 1436, Dyes 1376 | Theater 1495, empty 1434 |

### Materials, research and Services

* Lady of the Hearth added one Faith each to both Cattle, Honey and Maple.
  The other eight plots in the first six cities did not change. Used a
  Camp on Honey. The native improvement check rejected a City Lights
  Trading Post there, so its supply behavior is still untested.
* Both Rural Communities gave 1 Production and received Food or Culture.
  The Borough gave 1 Gold and received Culture. Both Gardens added Gold.
  The Garden at 610 returned 1 Culture, while 1610 had 2 Culture in total.
* All seven Grand Eras boosts started false. One Workshop and a Herbalist
  with improved Gold alone gave none. The second Workshop and the Aloe
  Plantation triggered Spinning Wheel and Alchemy. Cattle beside the Mill
  with Granary triggered Feudalism and Guilds. The Amphitheater and
  supplied Fashion House triggered Opera and Ballet.
* The Conservatories had no Service at Urbanization. At Conservation both
  gained the Garden Service and 2 Tourism. Removing Honey or Cattle stopped
  Tourism and kept the Service building. Restoring supply recovered 2.
  Checked Pharmacologist at Medicine and the remaining hosts after
  Consecration, Patronage, Metal Casting and the shared unlocks.
* With the Café at 669 pillaged the city at 306 lost one entertainment
  Amenity at exactly six tiles. Pillaging the Fashion House at 1911 cost
  the city at 1609 one at five tiles. Repair restored both. Wait for the
  next turn to read remote values. The first immediate sample showed
  only local losses. This supplies a legal six-tile Café control for the
  [October finding](tailors-qa-report-20261015.md#additional-findings-requiring-validation).

### Routes and policy delivery

* Sent 1971 to 1609 and 1183 to 824. Both imported two stages. Neither
  Refrigeration nor Consumerism triggered until 1183 also sent to 1609.
  The Café gained 1 Production per route. A third route from 1183 to 953
  brought Army Commissariat to three and all six imports to one each.
* Called the loaded Better Trade Screen preview in TradeRouteChooser.
  It reported two Food, Science or Culture and two Amenities for Bakers,
  Apothecaries or Tailors respectively and two Production and two Gold
  to the seller. The same-Quarter and no-producer previews were empty.
* Datini's outgoing route from 1576 to 1337 gave 1 Production. Gave
  player 1 Foreign Trade and a Trader. The AI chose the reverse route.
  Each of its two purchases gave one Production and one Gold to its seller.
  Export Bounties gave 6 additional city centre Gold, zero on unslotting,
  6 on reslotting, 3 with Fashion House pillaged, zero with both sellers
  damaged and 6 after repair. Both routes and their payments disappeared
  when 1337 became a Free City.
* On turns four to five Catapult progress rose from 16 to 36 at 1183
  and 15 to 36 at 1496. Without Army Commissariat progress rose by 15
  and 19 respectively the next turn. City Production stayed 15.598 and
  19. At 1576 Caravel progress rose by 28 with a damaged Lighthouse
  and by 32 on the next turn after repair. A Dockmaster effect targeted
  one city and Kılıç Ali's melee effect targeted eleven. Other modifiers
  were present. These samples do not isolate each naval percentage.

### Wonders and Great Works

Queued legal Wonders through the normal city operation and accelerated
completion with `FinishProgress`. Broadway finished before its Quarter.
Bolshoi and Sydney finished after theirs. Wait for each Wonder popup to
close before sampling. The three persistent buildings matched their exact
hosts. The control at 1434 had none. Removing either input turned off the
host flags and lost 2 Tourism per Wonder. The original plots and effects
recovered. At 13 and 9 population the two sellers with Amphitheaters plus
Wonders earned 4 and 2 Production. Sydney alone paid 2 and 1. Removing
Specialty supply at both Gardens and the three Wonder sites disabled
seven Services including two Amphitheaters. Artist points fell from 23
to 16 per turn and recovered to 23.

Arcimboldo and Sharaku each created three distinct Portraits over three
turns. Each Art Museum reported Culture and Tourism totals of 3 and 2,
then 4 and 3, then 5 and 4 with repeated works by its one artist.

After a turn-nine save and menu reload, all three host indices, their
activation flags, the seven boosts, six works and four surviving domestic
routes matched. The capital still imported all six goods. The foreign
routes had already ended before saving.

Against this game's database, offline checks passed for 395 policy return
cases, 140 policy estimates with the installed report and policy mods, and
the lens suite with and without the installed More Lenses callbacks.

In game, the loaded report API estimated Production and Gold of 7/5,
18/10 and 2/3 for Assize of Bread, Cloth Halls and Pharmacopoeias. These
matched sums of the ten actual Quarter yields. Detailed Map Tacks
reported 3/3 and 4/2 at the two Mill sites, 3/1 at Tailors 894 and 2/3
at Apothecaries 765. Plot 1434 had only a grey possible Water Mill bonus.
The native icon lookup resolved twelve distinct positions at size 160
in the Real Great People atlas.

## Babylon, BBG 7.5.1 and M&C

Used the lens fix, the same seeds, Hammurabi and the local 7.5.1 tag.
Kept passive M&C bonuses, enabled additional resources and suppressed
CSC notifications. The notification context was absent and the lens
continued to show live Services. Map generation logged four Flax and
four Cotton additions. The combined game with assistance off logged
no additions. The gameplay database had no foreign key errors.
The [known BBG Thule error](../integrations/better-balanced-game.md)
also occurred here. This is separate from CSC gameplay.

Founded Balm of the Gods. Both Cocoa plots, both Copper plots, Spices,
Mercury and Iron went from zero to one Faith each. Sugar, Flax, Rice,
the shared Flax Farm and Horses stayed at zero. This includes improved
and unimproved plots.

### Construction and trade

Use the city build operation and accelerate the current item only after
checking its identity. Read the improved material Farm and a second Farm
outside the Quarter ring. Numbers below are Production/Gold.

| City, Mill | Material | Control | Initial | First completion | Second completion |
|---|---|---|---|---|---|
| 671, Water 611 | Wheat 550 | 732 | 1/0, 0/0 | Mill 2/1, 0/0 | Palgum 3/1, 1/0 |
| 1720, Wind 1780 | Rice 1781 | 1659 | 0/0, 0/0 | Mill 1/1, 0/0 | Palgum 2/1, 1/0 |
| 894, Wind 895 | Wheat 835 | 953 | 1/0, 1/0 | Palgum 2/0, 2/0 | Mill 3/1, 2/0 |

* Both orders allowed Palgum alongside the Quarter. The Palgum had its
  Farm attachment, zero Housing and no river restriction. Neither CSC
  Mill had a BBG attachment. Built the Café before the Bakery in 1720
  and after it in 671 and 894. Upgrading Sugar 551, Wine 1840 and Cocoa
  955 to Industries and then Corporations took each Café from 2 Food
  to 3 to 4. At 671 Housing went from 8 to 11 to 14.
* For 1397 to 671 the native route had 2 Food and 2 Production. Observed
  the live UnitPanel render calls. Food and extra Amenities changed
  from 4/2 to 3/1 to 2/0 and back to 4/2 through Café damage, Bakery
  damage and repairs. Production stayed at 2.
* Assigned Amani to Nazca 909 on turn two and sent a Trader from 671.
  Turns two through six showed only 3 Gold. On turns seven and eight,
  the established governor added 2 Food and 2 Production in the panel.
* Queued five Quarters using eligible sites. Listed costs were all 60
  including the third Quarter in 249. From turn nine to ten it added 6
  progress at 12.35 city Production. The second Quarter in 1609 added 5
  at 6.59. Earlier city overflow precludes a full cost comparison here.

### Shared suppliers and unequal customer populations

* Markets at 1611 and 310 each began in a city of 13. Mills at 1671 and
  1610 shared the Rice Farm at 1670. Mill 371 and Textile Workshop 309
  shared the Flax Farm at 370. Both Farms showed 2 Production and 2 Gold
  without Rural Crafts and 4 Production and 2 Gold with it.
* Two supplied Bakeries beside 1611 provided one Market Rights Amenity
  and 4 Housing. Removing one Bakery left one Amenity and 2 Housing.
  Removing both cleared both effects. The Innkeeper badge correctly
  reflected two sources, one, none and two again on repair. A native
  Builder removed the Rice Farm and rebuilt it on the next turn. Both
  sources lost and recovered their Housing and material payments.
* At four Market citizens each Bakery earned 0.4 Production and the
  customer received 0.8 Food. The remote seller had nine citizens.
  Damaging the customer removed both trades. Repairs restored them.
* Market 310 bought bread and clothing for two Amenities, then added
  medicines from 250 for three. Bakery 371 also sold to Market 311 in
  its own city. At populations four and five the Bakery earned 0.9
  Production. At nine and thirteen it earned 2.2. Damaging the Bakery
  removed these sales and one Amenity from each Market. Both recovered.

## Oceans mode and the trade reader, fixed in d1af4c2f

Used the same seeds with the compatibility stack, plus MCUIS, CIVITAS
and Wetlands. Enabled the Oceans game mode, animals, additional Quarter
resources and notification suppression. Disabled removal of unused
resources. The capital was at 1398.

On the earlier package the trade reader rejected the Base tag OR Kelp
feature requirement. The supply check stopped SQL execution before the
first payout. All seven channels lost their payout data. The receiver,
UnitPanel, TradeOverview, TradeRouteChooser and route capability script
reported a missing Alchemist bit. The updated reader accepts a single
positive tag or a positive tag paired with a feature in a two-member ANY
set. The native supply property still decides eligibility. Both the
failed database replay and the fresh game produced 10 supply rows and
146 payout rows. The five errors disappeared. The regression runs the
compatibility patch before re-reading payouts, with and without Gold and
M&C. It also checks inverse, ALL, extra member and extra argument failures.

### Materials and Services

Six legal Apothecaries' sites used Fishing Boats and Mines. Production
is district adjacency before adding buildings. Science is the Herbalist's
material income before Li Shizhen. The flags are for Apothecary and
Alchemist after constructing both.

| City, Quarter | Improved plots | Production | Science | Supplied |
|---|---|---:|---:|---|
| 1582, 1642 | Fish in Kelp 1643, Mercury 1641 | 2 | 1 | yes, yes |
| 186, 126 | Sponge 65, Copper 66 | 2 | 1 | yes, yes |
| 887, 826 | Fish 827, Gold 766 | 1 | 0 | no, no |
| 786, 726 | Oceans Coral 665, Gold 727 | 2 | 1 | yes, yes |
| 494, 434 | Fish in Kelp 374, Oceans Coral 435 | 3 | 2 | yes, no |
| 443, 383 | Fish in Kelp 323, Gold 382 | 2 | 1 | yes, yes |

* The third adjacency at 434 came from a second owned Kelp at 433
  without an improvement. Pillaging 374 then 435 and repairing in the
  same order gave Herbalist Science of 2, 1, 0, 1 and 2. Only zero
  disabled the Apothecary. Each qualifying boat gained 1 Production
  and 1 Gold. Plain Fish gained neither.
* Balm of the Gods gave 1 Faith to all twelve material plots including
  unimproved Kelp 433 and excluding plain Fish 827. Bare Reef 495
  stayed at zero.
* After Consecration, Shrines at 185 and 442 gained Incense Bearer.
  At 886 beside plain Fish there was no grant. Pillaging the two
  suppliers left the permanent slot buildings intact. The Faith bonus
  and both Service pins disappeared and returned on repair. Six Quarter
  pins stayed visible. The suppressed notification context was absent.
  MCUIS registered 15 icons. Its city query returned the Incense Bearer
  tooltip in 443, cleared it on pillage and restored it on repair.

### International trade and Great People

* Sent a Trader from 1398 to 1582. Pillaging 1643 disabled both imports.
  Repairing it with Mercury still damaged restored just the Apothecary.
  Repairing Mercury restored both. Origin Amenities read 5, 3, 4 and 5.
  Each active seller gained 1 Production and 1 Gold for this route.
* Activated Genroku at 1642, Bailly at 1522 and Li Shizhen at 444. Gold
  rose by 200, route capacity by one, and Herbalist Science by two.
  Medicine was unboosted before activation and boosted afterwards.
* Verified a Settler could found at 1759 and created the foreign city
  with the game API. Gave player 1 Foreign Trade and a Trader. The AI
  sent it to 1582. Its native route showed 1 Food at origin and 1 Culture
  at destination. Both were zero on the domestic route. Both cities
  imported two goods and each seller received two payments. Only 1398
  received Genroku's import and 1582 had one Genroku export. Pillaging
  1643 removed all four sales and the Genroku pair. Bailly's native
  yields continued. Repair restored the sales and the domestic pair.
* Lydia at 185 and Jianzhen at 442 both passed the native found-religion
  operation and were consumed. This checks the operation on injected
  Prophets, not recruitment or completing two religions.

### Kılıç Ali

At Harbor 1583 a Galley three tiles away allowed retirement. One at
distance two blocked it for either owner and displayed the exclusion
reason. Removal cleared the marker. Retirement on turn three gave
one Caravel. No Dockmaster or naval policy was active.

| City | Unit | City Production | Progress on turns 2, 3, 4, 5 |
|---|---|---:|---|
| 1582 | Galley | 10.80078125 | 10, 21, 34, 47 |
| 494 | Galley | 14 | 12, 26, 43, 60 |
| 443 | Quadrireme | 12 | 10, 22, 34, 46 |

The two melee increases agree with 20% including turn rounding.
The ranged control gained 12 on all three turns.

### Reload and regression checks

On returning to the main menu, the load API returned immediately for
the autosave path. A byte-identical copy under Single loaded turn eight.
The six supply pairs, two routes, Bailly yields, Genroku pair and
Medicine boost matched the readings before reload. Rural Crafts added
one Production to each sampled qualifying boat, including those on
Kelp, Coral and Sponge. Plain Fish was unchanged. Replacing the policy
with God King reversed each gain.

The Oceans snapshot exposed two test setup assumptions. The isolated
Tailors replay regenerated a direct tag alongside a stale nested
argument. The pantheon test expected direct tags for every material.
The replay now removes that later replacement before recompilation.
The pantheon test checks both arms of the actual nested condition.
The Quarter, adjacency and transaction suites passed 359 tests and
1,769 subtests. Two standard-tree boost tests skipped under Grand Eras.
The separate Mill suite was outside this count.

Both Oceans sessions exited normally. Verified restoration of 144 mod
preferences, 946 installed files and six original autosave files.
The trial save copy and new turn autosaves were moved out of Single.

## Standard rules and Storekeeper comparison

Used the original five-city setup with M&C on the standard research
tree. Both runs used d1af4c2f. The trial package changed the two
Storekeeper growth effects to single-city +1 Food. A temporary center
plot requirement disabled that one yield to measure the control with
the same buildings and working citizens. The other run loaded the
unmodified package. Read the growth panel's Food surplus, Housing,
Amenities, current Food, threshold, overall multiplier and turns.

The three cities each ran at populations 3 through 13, 16 and 20.
All 39 control and original city states matched on population, Food,
surplus, Housing, stored Food, threshold and Amenities. The extra Food
changed surplus by exactly one. In 18 cases the two bonuses gave the
same growth forecast, 11 favoured Food, and 10 had no growth with
either bonus. This sample includes deliberately constrained cities.
It is not a forecast of the average benefit in a campaign.

| City | Population | Surplus before bonus | No bonus, turns | +10% growth | +1 Food |
|---|---:|---:|---:|---:|---:|
| 1496 | 5 | 10.51 | 5 | 5 | 4 |
| 709 | 5 | 15.51 | 3 | 3 | 3 |
| 1642 | 8 | 10.81 | 28 | 26 | 26 |
| 1496 | 9 | 5.91 | 29 | 27 | 25 |
| 1496 | 10 | 4.02 | 96 | 88 | 77 |
| 1496 | 12 | 0.22 | 2,224 | 1,977 | 387 |

After four pillage and repair cycles on Bananas 1376 and Maize 589,
both trial cities regained their initial Food surplus and growth
multiplier every time. Rice 1521 stayed intact. The original effect's
loss is recorded above. Excluded 15 further pairs with Bakery and Café
damaged because the runs differed by one Amenity. The trial alone
showed the extra Food can reduce a deficit and turn zero surplus positive.

After repairs, a separate turn at population five started with no
stored Food. Amounts stored with growth versus Food were 9.73 vs 10.20
in 1496, 16.22 vs 16.20 in 709 and 12.33 vs 12.60 in 1642. The Amenity
counts differed by one but both runs had the same happiness multiplier.
The faster displayed result at low surplus is a real balance change.

Henno chose +1 Food on the Granary while supplied. The trial above
measured a city grant. Check the actual building breakdown independently
and preserve the separate adjacent Mill exchange and Engineer point.
The preceding run restored all 946 original files, six autosaves and
the initial mod preferences. Both transfer saves are outside Single.

### Map, regional Amenities and Dockmaster

* The default additional-resource pass recorded 13 additions. The
  quantity and type of every deposit matched the audit on turn two.
  The standard-tree run passed 374 tests and 1,773 subtests across
  Quarter, adjacency, transaction and gameplay integration suites.
* Settled eight more cities. Read remote Amenities after the next turn.
  At 1611, six tiles from Café 1435, the count fell from 1 to 0 on
  damage and recovered to 1. At seven tiles 1428 stayed at zero.
  At 1219, six tiles from both 1577 and 1582, the count was 2, then
  1 with either producer pillaged and 2 after repair. Cities 948 and
  594 lost one each from damage to either Fashion House 833 or Café 649.
  Neither reached 763. All eight cities returned to their initial counts.
* Without Kılıç Ali or naval policies, Caravel progress at 834 on turns
  three through eight was 41, 64, 83, 104, 124 and 150. The corresponding
  city Production before each transition was 19.22, 19.22, 17.22, 20.22
  and 22.22. The Lighthouse was damaged on turns four and six. This
  agrees with 20% only when active. With a functioning Lighthouse, an
  Ironclad gained 23 then 24 at 23.22 then 24.22 Production.

## Standard rules with CSC alone

The `standard` session used the same five sites, Gathering Storm and
the d1af4c2f gameplay package without optional mods or M&C. Found cities
with Settlers and check the production panel's two separate tests.
`CanProduce(hash,true)` determines visibility. The enabled check
`CanProduce(hash,false,true)` alone also succeeds for a hidden Sewer.
Request legal builds with the native city operation. Use FinishProgress
only after reading back the exact item at the head of the queue.

* All five Quarter plots were legal at population one. The cities
  rejected production before Craftsmanship and accepted it afterward
  at 60 Production. Completed a Water Mill, two Wind Mills, a Herbalist
  and a Textile Workshop after the relevant techs. Repeat the initial
  tech visibility checks using both flags on the next build.
* Improved the five Base and five Specialty resources. At ten citizens
  the Guilds unlock exposed the three 160-cost building types. Humanism
  exposed the Fashion House while the Café and Alchemist still needed
  The Enlightenment. All five Stage 4 buildings cost 250. Completed
  every Quarter building and all 15 host buildings via production,
  including the prerequisite buildings for the Temple, Armory, University
  and Zoos. Host districts used legal accelerated placement.
* Checked the hidden buildings before and after each group of unlocks.
  At full supply all 15 were present on the expected plots. All ten
  district Service names appeared across 15 establishment notifications
  with no unresolved braces. Three Thriving moments and First Service
  registered. Using the native Manage Citizen command, worked two slots
  per Quarter. Each worker plot reported 3 Food and 1 Culture for Bakers,
  3 Culture and 3 Gold for Tailors or 3 Science and 3 Gold for Apothecaries.
  All ten workers remained after the first turn.
* On turn two the five cities all reported the same consumer/specialty
  supply pairs. Pillaging Base gave 0/0, Specialty 1/0, Stage 2 alone
  1/1, Stage 3 alone 0/1 and Stage 4 alone 1/0. All five repairs
  returned all cities to 1/1 with the same Service locations, building
  yields, plot Production and Gold and Housing. After Stage 4 repair
  city 1516 briefly showed two entertainment Amenities instead of three.
  The subsequent sample after the next repair was three.
* Seeded 500 Great Merchant and 500 Great Engineer points. The normal
  recruit operation selected Wang Zhen and Francesco Datini when each
  reached the head of the timeline. Both arrived with one charge.
  At 834 Datini's activation returned the missing Tailors' Quarter
  reason. Moving to 833 enabled it and route capacity went from 4 to 5.
  Wang Zhen activated at 709. All three Granaries rose from 2 to 3 Food
  and their Mills from 3 to 4 Production. This was the old Storekeeper
  build. The harness restored all 946 installed files, original mod
  preferences and six autosave files after exit.

## Granary change, 6c296bbe

The `gran` run starts from the same standard setup. The original
modifier IDs and art properties still contain GROWTH. The two effects
now specify BUILDING_GRANARY, YIELD_FOOD and Amount 1. Both Service
notification rows resolve to 1. No test-only supply gate is installed.

* With both ProductionPanel checks, all four early building types
  started hidden. Irrigation enabled the Herbalist, Construction the
  Textile Workshop and Engineering the riverside Water Mill only.
  Machinery then enabled Wind on all three Bakers sites. All cost 80.
  Completing either Mill excluded both choices.
* With improved Base and before Feudalism, the Granaries at 1496, 709
  and 1642 each gave 2 Food. All three gave 3 at Feudalism, including
  the city Food breakdown. Total city Food went from 8/11/11 to
  9/12/12 and surplus from 6/9/9 to 7/10/10.
* Pillage Bananas and Maize together and repair. Across four cycles
  Granary yields were 2/2/3 when damaged and 3/3/3 on recovery. Surplus
  always recovered to 7/10/10. OtherGrowthModifier stayed at zero.
  Messages included the signed Food delta at the Granary and Engineer
  point. Counted 11 establishments including 8 restorations, and 8
  interruptions. Pillaging both Granaries instead left 0/0/3. Pillaging
  both Mills left 1/1/3. Each pair cut the calculated Engineer points
  from three to one. Repair through normal build orders returned all
  three points and the expected 3/3/3 Food.
* Opened the Storekeeper via OpenCivilopedia. The game returned the
  correct visible page, title and target. Searched and navigated to
  all 51 identifiers (3 Quarters, 10 producers, 13 Services, 12 Great
  People, 9 policies, 3 beliefs and Flax). Verified current page IDs
  and nonempty localized titles, then back and forward. This tests UI
  state, without a visual layout check.
* Reversed the construction order. All five Stage 4 buildings were
  offered and completed before Guilds and Stage 3. The University
  stayed out of the queue until Education. Three Bakers venues and
  the Amphitheater had active Stage 4 Services without Stage 3. The
  Alchemist was supplied but had no Pharmacologist until the University
  was built. All 15 Services were then present. The CityPanelOverview
  data returned 3 Food on the Granary and all 30 producer and Service
  tooltips were populated without unresolved localization keys or AI
  yields. The two river eligibility flags also have their own labeled
  entries and registered icons. Check whether these are intended to
  appear as buildings when reviewing the city layout.
* Repeated the four domestic routes from the first run. Removing the
  Base improvement at 1376 while the Bakers lens was open cut the 12
  markers to 9, the two import flags at 1311 to zero and the calculated
  Engineer points from 6 to 4. Restoration reversed all three changes.
  The pin at 1496 named the extra Food, Granary, Great Engineer point
  and Water Mill. Turn two showed all eight imports and six Engineer
  points. The Granaries stayed at 3 Food with no growth drift.
* The direct load from the auto directory returned to the menu.
  Loaded a byte-identical copy in Single instead. All 15 Service sites,
  eight route imports, six Engineer points, 12 Bakers lens markers and
  the three city Food/surplus/other growth readings matched turn two.
  Pillaging Bananas and Maize together left two Engineer points, six
  markers and four imports. Repair restored every count and Food reading.
  AI Lite logged standalone startup on both loads without a runtime
  error or local cue fault. This covers startup, not every saved plan.
  The original 946 files, 144 mod entries, auto-start setting and six
  autosave files were verified after the trial. Moved both the test save
  and regenerated autosave to the QA directory.

### Standalone AI opening

The `opening` run used the same package and standard map, with 60
turns of native autoplay and no city, resource, technology or point
grants. Read snapshots at turns 14, 27, 38, 48, 55 and 61. At 38 player
3 had started Bakers in the city at 734. At 61 native district reads
confirmed completed Bakers at 734 and 1155 with 1 Production / 1 Gold
and 2 Production / 1 Gold respectively. Bakers at 1069 and Tailors
at 1541 and 551 were under construction. No completed producer or
Apothecaries site was observed yet. No runtime error or Lite cue fault
was logged. Player 0 was the autoplay return seat. Construction is
evidence of game decisions, not attribution to a particular AI bid.
* Reconciled the Bakers design hash and Tailors reference hashes after
  checking the only changed rule and the unchanged material list.
  The original transaction graph hashes remain frozen. Check the exact
  new arguments before comparing with the historical projection.
  On the new gameplay database 375 tests and 1,777 subtests passed.
  Separate overlapping AI and transaction suites passed 353 tests
  and 764 subtests, the Lite suite 328 and 58, and observation tests
  14 and 6. The native PlotInfo lens runner, localization check and
  Astro build with all three schematic checks passed.

## Flour export trial

The separate `flour` package used the same standard map. It kept the
ordinary Granary exchange and the Engineer point. The extra Food from
6c296bbe was removed. The trial used the existing Storekeeper supply
property and one trade channel per Mill, each with a working producer
check. This section records the experiment only.

* Sent Traders from 1311 to 1496, 834 to 709 and 1516 to 1642 using
  MAKE_TRADE_ROUTE. Before Feudalism each Mill paid 1 Production and
  1 Gold and the Granary gave 2 Food. All three Mills rose to 2/2 on
  the civic. All three origins gained a flour import. At 1311 Food
  went from 5 to 6. The selected Trader calculation gave 1 Food and
  zero Amenities for all three pairs. The Bakers-to-Bakers preview
  returned zero. The game did not offer that fourth route.
* Damaging the Bananas and Maize cut the Engineer rate from 3 to 1
  and stopped both flour flows. Rice continued. Repair restored all
  three. Repeated separately with the two Granaries and the two Mills,
  using native repair orders. The Granaries stayed at 2 Food in the
  intact state. The rates returned to 3 each time.
* Adding Bakery took 1311 to 7 Food. Adding Café without Specialty
  left 7. Improving the Specialty took it to 8. The route preview
  now showed 3 Food and 2 Amenities. Removing the Granary took away
  one import and one Food with both finished goods still delivered.
  A second domestic Trader from 1552 took the Water Mill at 1496
  from 4/4 to 5/5, Bakery and Café each from 1/1 to 2/2.
* Validated both additional settlement sites with the native Settler
  operation. Set up foreign trade, contact and visibility for the
  foreign city at 646. The AI sent its own Trader to 709 by turn four.
  On turn five the Wind Mill sold to both 834 and 646. On Granary
  damage and repair, Food at 646 went 8 → 7 → 8, Amenities stayed
  at 4 and the Mill went 5/5 → 2/2 → 5/5 including its own local
  Granary exchange. Bakery and Café held at 2/2 throughout.
* Separately, the trial database and Lua route calculator passed
  3,968 simulated combinations, including both producers, 1–31
  routes, origin exclusions, supply, damage, policy counts and
  finished goods. Saved the four extra test autosaves separately
  and verified the original package, settings and autosaves.

## Native recruitment on the standard tree

The `people` game used the Granary build with no other gameplay mods.
Built the five Quarters and their Stage 2 buildings, the Harbor, Campus,
Encampment and additional customer districts. Granted Great Person points
and requested RECRUIT_GREAT_PERSON only for eligible timeline entries.
Removed non-CSC controls after recruitment to keep the test cities clear.
Ten CSC individuals arrived through the timeline, including both Artists
and all three Pioneers. John the Baptist was the Prophet on offer.

* Li Shizhen, Caterina Sforza and Harry Bailly were ineligible at their
  starting City Centers. Moved them to Campus 1576, Encampment 1637
  and Commercial Hub 1434. All became eligible. Kılıç Ali could retire
  immediately at Harbor 832. Chemistry went from unboosted to boosted,
  Herbalist Science from 1 to 3 and capacity from 4 to 5. A Caravel
  appeared at 832 and a Medic at 1516. All four effects held on turn four.
* Oliver Evans transferred to 709. His activation failed the Quarter
  check there and succeeded at 649. Steam Power went from unboosted
  to boosted. Three Mills with Granaries showed 1 Production before
  the later producers, 3 with Bakery and 5 with both producers by
  the next turn. The immediate post-Café sample still read 3. Damaging
  a Bakery or Café gave 4 at that Mill and native repair gave 5.
* Balm of the Gods gave a Faith on Cocoa, Silver, Spices and Copper.
  The second reading on turn four matched. Verified return of the
  original installation, mod preferences and autosaves after exit.

## Adopted Storekeeper rule

Henno chose flour exports in place of the extra Granary Food. The
ordinary Granary exchange and Engineer point remain. The shipping
source keeps a distinct Engineer attachment for each Mill so the
notification and preview identify the correct producer. The live
property retains its historical GROWTH name. Its value is a Service
flag. No growth modifier consumes it.

* The `store` run used the actual source and a fresh DX11 game.
  The loaded database had 176 route payment rows, including the 30
  new Mill rows. Both preview anchors resolved to their respective
  Engineer effect with amount 1. Each of the 16 test catalogues was
  compared with the 6c296bbe package before updating the reference.
  Rows outside the two flour channels and Storekeeper attachments
  were unchanged. The Gold companion owns the optional Gold leg.
* Repeated the three domestic routes, civic unlock, two damaged Base
  plots, Granary and Mill damage and native repairs. Engineer points
  returned from 1 to 3 each time. The Water Mill route at 1311 paid
  5 → 6 Food on unlock, then 7 with bread, 8 with cake, 7 during
  Granary damage and 8 on repair. The selected Trader calculation
  returned 1 Food without Amenities and then 3 Food with 2 Amenities.
  The Bakers-to-Bakers preview stayed zero. The active lens returned
  all three City Center markers and three suppliers.
* Added the second Water Mill customer at 1552. On turn two the AI
  sent its Trader from 646 to the Wind Mill at 709. Both Mills now
  had two incoming routes and returned 5 Production and 5 Gold.
  The control Mill at 1642 had one and returned 4 of each.
* Reloaded a separate copy of the turn-two save through the main
  menu. Both two-Trader Mills retained 5/5. Pillaging both Granaries
  left 2/2 on each Mill. Their two Bakery and two Café exports each
  continued. The foreign buyer at 646 went from 7 to 6 Food and
  back to 7 on repair with 4 Amenities throughout. The open Bakers
  lens lost just the two affected City Center markers. Repair restored
  both markers, the Engineer rate and Food readings.
* The origin at 1311 started its own Bakers' Quarter at 1252 using
  the normal production order. The running Trader lost all three
  imports on foundation. After completion the selected Trader still
  showed 0 Food and 0 Amenities. The other route from 1552 kept all
  three imports, and the Water Mill dropped from 5/5 to 4/4.
* The shipping database run passed 377 tests and 1,780 subtests.
  The overlapping economics suite passed 354 tests and 767 subtests.
  Two subsequent targeted tests with two subtests each exercised civic
  refresh on a running route and AI forecasts with and without a
  Storekeeper. The latter prices observed flour sales and supply loss.
  It does not predict new Services from a Base improvement alone.
  The Lite suite passed 328 tests and 58 subtests. The native lens
  runner, localization consistency check and Astro verification passed,
  including the new flour path on the Bakers schematic.
* After the second exit, verified all 946 original installed files,
  mod preferences and six autosave files. Kept the QA load copy and
  regenerated autosave outside the player save folder.

## Grand Eras and flour exports

The `rhai` game used the same shipping files as 3b362f28 with Grand
Eras, Extended Eras, Better Trade Screen and RomanHoliday's AI Rework
v5.229 Beta. The selected capital changed to 1122. Used the same
five legal Quarter sites and two more native Settler checks at 646
and 1552. Confirmed Calendar on the Herbalist and Merchant Leagues
on the Bakery. The live database had 176 route payment rows. The
offline suite on this database passed 377 tests and 1,784 subtests
with two standard-tree skips.

* Sent 646 and 834 to Wind Mill 709, 1516 to Wind Mill 1642 and
  1552 to Water Mill 1496. No flour before Feudalism. On unlock
  the two buyers at 709 paid the Mill 2 Production and 2 Gold
  in addition to the local 1/1 exchange. Better Trade Screen showed
  1 Food, no Amenity and 1 Production and 1 Gold at the destination.
  Mill damage cleared both sides. Repair restored both. Refrigeration
  remained locked until both cities bought bread from this same city.
* With the Bakery and Café at 709 damaged, 646 imported flour from
  709 and clothing from 834. Consumerism was still unboosted after
  the turn change. Repairing the Bakery triggered Consumerism and
  took Army Commissariat from one to two types of consumer goods.
* **Timing observation.** After accelerating three Cafés to completion
  on turn one, GameCore reported a supplied Café while the UI still
  read a missing property and counted just flour and bread. After
  the turn advanced, both undamaged cities had the missing channel.
  To check normal completion, queued repair of Café 709 on turn two
  and left all four turns of production to the game. The route from
  834 had ended by turn five. At turn six, 646 still imported all
  three goods from 709. The chooser, overview and selected Trader
  calculations showed 3 Food and 2 Amenities. Both Better Trade Screen
  contexts reported 3 Production and 3 Gold for the three sellers and
  no sale between two Bakers cities. Recheck a natural first build
  separately from a repair before attributing the delay to CSC.
* The active Lite profile was Workshop 1 and the Lua log recorded
  `CSC_LITE_WORKSHOP_START`. Ran 45 turns of native autoplay from
  this modified turn-six position. Player 1 had a Bakers' Quarter
  under construction at 551 by turn 41. It was still incomplete at
  turn 51. The fixture did not grant that city any construction.
  This is narrower evidence than the standalone opening above.
* Offline, replayed profile selection on copies of this game's
  GlobalParameters and Strategies. Setting RH_DPLAN_ENABLED to zero
  or removing RH_MICRO_DPLAN_NUDGE suppressed the Workshop profile
  without enabling the standalone one. Removing the mod marker
  selected standalone 0. Verified normal exit and restoration of 946
  package files, 144 preference entries and six original autosave files.

## Ordinary first Café completion

The `transfer` run used the standard M&C fixture and the local
attachment experiment below. No Bakers code was modified. Queued
the first Café at 1496 on turn one, with 1311 already buying from
the Water Mill and Bakery. Left the 250 Production build in the
native queue. The route survived all twelve turn changes. At turn
12 the building was still absent. At turn 13 both UI and GameCore
reported a supplied Café with one export. The capital had a specialty
import. The selected Trader calculation gave 3 Food and 2 Amenities.
At ten citizens the Café showed 3 Production and 3 Gold. No delay
reproduced on this ordinary build or the Grand Eras repair.

## City tooltips, policy cards and portraits

The `interface` run used the shipping files from 3b362f28 with Better
Report Screen, Extended Policy Cards, Simple UI Adjustments, MCUIS,
Detailed Map Tacks, Better Trade Screen and Infixo's Real Great People.
The map and city indices matched the five-city comparison.

* Selected the actual origin cities. Read the yield callback arguments
  supplied by the city panel and ran the installed Suk tooltip handler
  on those controls. Food for 1311 and 834 moved from 3 under Modifiers
  and 2 under Outgoing Trade Routes to one route line of 5 each.
  Damaging the Water Mill changed the line for 1311 to 4, and repair
  restored 5. Culture in 709 and Science in 1642 each gained a route
  line of 2. At 1496 both Production and Gold still listed Water Mill
  4, Bakery 1 and Café 2. These are building totals including sales.
* Opened the Government screen and read the actual policy card controls.
  Cloth Halls and Pharmacopoeias each displayed 2 Production and 3 Gold,
  matching the report API and the districts. Assize of Bread displayed
  9/9 and the report agreed. The districts summed to 8/9 immediately
  after repair. The missing Production was at Water Mill 1435.
* Navigated to all twelve CSC Great Person pages with Real Great People.
  Each returned the requested page ID and a distinct position in
  CSC_RGP160.dds at 160. Back and forward returned the expected pages.
  This checked the native UI data and controls, without visual inspection.
* Verified exit, 946 installed files, 144 preference entries and the
  original six autosave files.

### Mill adjacency after repair

Reproduced after both accelerated and ordinary repair. With three
river crossings, 1435 dropped from 3 to 2 Production on pillage.
On the ordinary repair from turn two to four, the building became
eligible at turn four. Its matching count was 3 but the plot still
stored 0 and its first step was off. An explicit reconciliation
restored the missing Production in the accelerated control. Wind Mill
649 also showed a matching hill with a stale zero after accelerated
repair. Mill exports recovered independently.

The Water Mill trace showed `CityProductionUpdated(0,131073,146,0,65535)`
both during repair and at completion. Only the latter saw a working
building. No subsequent BuildingChanged or CityProductionCompleted
arrived before the player's turn. Re-evaluate the owner's districts on
production updates for registered step buildings. Ignore other indices.

The `gate` package included this Lua fix and a separate experiment
on the building payments described below. Pillaged the Water Mill
at 1435 and Wind Mill at 649 on turn two. Each district fell from
3 to 2 Production. Queued both repairs and ended the turn normally.
On turn three each district was back to 3, with the three-crossing
and one-hill counts stored and both first steps enabled. Empire
Bakers totals were 9/9, 7/9, 9/9. Repeating the accelerated repairs
also restored both immediately. Offline on the shipping database,
366 tests and 1,780 subtests passed including the event regression.
The separate Mill runner passed 10 tests. Policy checks passed 395
return cases and 140 report/card cases with the installed renderers.

## Fresh build from 542d47e7

The `finalui` run repeated the seven-mod UI setup. The gameplay
database contained 176 route payment rows, 253 payment recipient
links and zero foreign key violations. The 53 tooltip entries broke
down as 20 Food, 10 Culture and 23 Science. Repeated the six city
tooltip checks above. Assize of Bread and the actual Bakers districts
now agreed at 9/9, 7/9 with both Mills damaged and 9/9 immediately
after queued repairs. Cloth Halls and Pharmacopoeias each stayed at
2/3. The report API matched the repaired values.

Created Genroku at 1577 and activated him through the eligible native
command. The treasury rose by 200 Gold. On the route from 1642 to
1516, origin Science rose from 8.3984375 to 9.59765625 after modifiers.
Apothecary Gold rose from 1 to 2. Pillaging the Apothecary removed
both Gold and the Genroku import. Repair restored both. Transferring
1516 to Korea removed both payments again, with 0 Gold on the Apothecary
and 1 each Production and Gold on the Alchemist. Verified normal exit
and the original package, mod preferences and autosaves.

Additional overlapping offline checks on the `guard` database passed
357 tests and 769 subtests for AI economy and transactions. Used the
lens runner directly with the installed PlotInfo and More Lenses files.
It passed 244 plot classifications plus panel, placement and flow tests.
The Historic Moments runner passed the seven-card timeline and trigger
checks. The Great People runner now accepts the full loaded database.
It verified 12 recruits, 20 actions, four auras, six works, 55 text entries
and ten DDS files. The route runner passed with and without ordinary Gold.

### Taj Mahal and the seven Historic Moments

Used the final package with the same seven UI mods in two fresh
games. In each, Brazil built the Taj Mahal on 1252 before placing
the Quarters. Used eligible build requests and accelerated the
queued production. Read the actual score with
`Game.GetEras():GetPlayerCurrentScore(0)` in PlotInfo and compared it
with the saved CSC Moment records. Sampled each award separately
from the research and other construction that also earned Era Score.

* With the ten resources in place but the neighboring customer
  districts still absent, completing five Quarters left the score at
  20. Adding the districts later gave no Splendid awards. Connecting
  the first supplier took 29 to 31. Once all the hosts were ready,
  reconnecting one supplier at a time gave 59 → 62 → 65 → 68 → 68 →
  68. Disconnecting all five and restoring them kept the score at 68.
  The four CSC records accounted for 11 points.
* With the districts already present, the first Bakers, Tailors and
  Apothecaries sites each recorded 5 starting adjacency. Finishing
  all five Quarters took 34 to 40. There were three Splendid awards
  worth two points each, including just one for the three Bakers sites.
  First Service raised 46 to 48. With the hosts ready, the five
  supplier changes gave 65 → 68 → 71 → 74 → 74 → 74. Repeating the
  loss and restoration kept 74. The seven CSC records accounted for
  exactly 17 points with the Taj Mahal built.

The second game also checked Lydia at Holy Site 773. John the Baptist
was the native offer. After founding Balm of the Gods, created Lydia
with the Great People API, requested the eligible Found Religion
operation and verified she was consumed. The player received two belief
choices. The normal player operations founded Buddhism and added
Divine Inspiration and Pilgrimage. Checked both beliefs on the founded
religion. Both test sessions closed normally and restored the original
installation, mod preferences and autosaves.

All twelve standard, Grand Eras and Extended Eras contract checks
passed again. The combined gameplay contract, ModBuddy, localization,
Great People and Historic Moments test selection passed 24 tests and
198 subtests. The generated localization SQL matched its source.

### Oceans with the final payment checks

The `finocean` run used the same six [Oceans sites](#materials-and-services)
without City Lights, Better Trade Screen or Extended Policy Cards.
With Oceans mode enabled, the gameplay database contained 176 route
payment rows and 273 checks on 16 recipient buildings, including 20
for Leugi's Conservatory. No foreign key failures or gameplay SQL errors.
The Quarter, adjacency and transaction suites passed 366 tests and
1,780 subtests. Two standard-tree checks were skipped on Grand Eras.

Compared five full snapshots of the six suppliers and the buyer to
the earlier Oceans run. All matched. On the route from 1398 to 1582,
the buyer's Science and Amenities went from 4.890625 and 5 to 2.44921875
and 3 with both supplies lost, then 3.79296875 and 4 with just medicines,
then back to 4.890625 and 5. The plain Fish control never supplied a
producer. The Kelp and Coral pair at 494 still supplied only Stage 3.

The timeline offered Zoroaster. Created Jianzhen at Holy Site 442 and
repeated the Lydia test, including the two beliefs on the resulting
religion. Verified the original 946 package files, 144 mod preferences
and six autosave files after exit.

## Remaining coverage by phase

The first pass covered the three playable chains, the five gameplay
integrations and the standard single-player paths above. The evidence
spans several builds. It does not certify every code path on one build.

| Second pass | Evidence and remaining checks |
|---|---|
| Recruitment | All twelve CSC Great People were recruited through the native timeline across multiple games. Jianzhen also founded a religion. |
| Optional buildings | Seven unique customer buildings and nine unique districts checked both by conversion and by eligible creation under the receiving civilization. |
| UI | Remaining optional UI combinations and changes between local players. |
| Transitions | New transfers, recapture and tornado recovery passed. Pre-fix income losses persist. Other disaster types and later storm movement have separate damage paths. |
| Configuration and AI | Both RomanHoliday planner settings and Abundant generation passed in the runs below. Other map scripts and combinations remain open. |
| Multiplayer | Hotseat and synchronization between two independent clients. The latter requires a second client. |

### Lydia and six unique customer buildings

The `unique` session ran DX11 with CSC alone and the gameplay files from
895be41b. Standard Pangaea used map seed 18122602 and game seed 18122612.
Trajan faced Harald Hardrada, Jayavarman, Kupe, Saladin, João III,
Jadwiga and Matthias Corvinus in that order.

Lydia appeared on the opening timeline. Raised Prophet points to 60
and recruited her through the player operation. Points fell to zero.
She could not found a religion at 3306. After selecting a pantheon and
moving to Holy Site 3474, the normal founding operation consumed her.
Confirmed Buddhism with Divine Inspiration and Pilgrimage.

Checked all 21 district placements and accelerated construction in seven
Roman cities. Granted the relevant research to the receiving players.
On turn three, six had capitals. Used `BY_GIFT` to transfer one city to
each. All six replacement buildings appeared in place of the ordinary
building and the Service locations matched their pre-transfer plots.
Kupe had no capital yet. The Amphitheater remained a Roman control.

| Customer after transfer | Observed payment while active |
|---|---|
| Stave Church and Prasat | Each Tailor counted ten citizens. The return and Culture amounts were both 26 in Q8 units. |
| Sukiennice | The Bakery counted ten citizens. The return and Food amounts were both 26 in Q8 units. |
| Madrasa and Navigation School | Each Alchemist earned 2 Production and 2 Gold. The buildings yielded 7 and 6 Science respectively. |
| Thermal Bath | The Café earned 2 Production and 2 Gold. The Bath showed 2 Culture and 2 Tourism at its plot. |

Toggled building pillage with FireTuner, first on the customers and
then separately on the producers. Both interruptions zeroed the Stage 3
payment amounts and Stage 4 seller returns. With producers damaged the
Madrasa and Navigation School gave 5 and 4 Science. After each recovery
all seven building readouts and city totals for Production, Gold, Culture,
Food, Faith and Science matched the initial readings exactly.

The first GameCore sample of the seven Service
art properties still read 1 after customer damage and 0 after repair.
They read 0 and 1 during the subsequent producer cycle.
The payment and city yield comparisons above
are independent of these properties. See the follow-up below.

Paused after turn three. Civ VI exited with code 0. The autosave guard
flagged the two additional turns. Verified their sizes and timestamps,
moved the test saves into the QA folder and restored the original tree.
All six Single autosave files, 946 installed files, 144 mod preferences
and auto-start off matched the original baseline.

#### Building the unique customers after transfer

The `owner` run repeated the seven sites on Pangaea. Left the test
customers absent. Rome completed all 21 producers and seven supporting
buildings using city orders. On turn three, six recipients had capitals.
Gave each its test city, with neither the ordinary customer nor its
replacement present. Each unique building passed both production tests
and its ordinary equivalent was unavailable. Used the receiving city's
native build queue to create the eligible unique building on its host.

The Stave Church, Prasat, Madrasa, Navigation School, Sukiennice and
Thermal Bath all activated the right Services. Compared `owner/services`
and `owner/payment` against `unique/aftertx` and `unique/paytx` for
these six cities. All twelve rows matched. At turn ten both university
replacements had nine citizens instead of ten and their Alchemists
had stepped down from 2/2 to 1/1.

Rome could build the Amphitheater and could not build the Marae at 449.
Kupe had a capital by turn ten. After the gift of 450 the choices
reversed. Creating the Marae at 449 activated the Stage Manager there.
At ten citizens, the Fashion House paid 2 Production and 2 Gold and
the Marae reported 2 Culture and 2 Tourism. All seven unique customers
were present and all seven Service locations were correct.

#### Purchased materials beside completed Quarters

Repeated [CSC-QA-001](tailors-qa-fixes-20261015.md) in `owner` on
natural terrain. The extra cities were founded by Settlers at 897
and 960. Both new Quarters passed placement and production checks.
The existing Bakers' Quarter at 3075 was the third control. Every
resource passed the native placement check. For each test, read
district Production with the resource on an unowned plot, bought
that plot by city command, verified ownership and read Production
again on the same turn. No improvement or manual refresh was needed.

| Quarter plot | Material purchased | Production before and after |
|---|---|---|
| 813, Tailors | Flax 814, then Dyes 730 | 1 → 2 → 3 |
| 959, Apothecaries | Tobacco 1043, then Spices 958 | 1 → 2 → 3 |
| 3075, Bakers | Tea 3076 | 2 → 3 |

### Service state after native pillage, fixed in 3ebc61a6

Loaded the `unique` turn-three save before transfer with CSC alone on
DX11. In `return3` the local Amphitheater at 449 supported a Fashion
House with 2 Production and 2 Gold. Great Exhibitions gave the Quarter
6 Tourism. Direct damage zeroed both payments. The SQL Service source
fell to zero while the art property and `CSC_SPECIALTY_SERVICE` remained
1. The extra 6 Tourism persisted. A queued repair refreshed both flags.

* Reproduced the stale flags with the actual Pillage operation against
  the Madrasa at 3018 and Navigation School at 473. The damage callback
  saw a pillaged customer but a positive SQL source. In the subsequent
  gameplay `UnitOperationStarted` callback the source was already zero.
  Refreshing the defender's cities here covers producers across a city
  border. Filter on Pillage before resolving the unit or visiting cities.
* Tested the callback in the running session against a Thermal Bath,
  Stave Church, Prasat and Sukiennice. Each lost the correct Service.
  Stage 3 damage left the separate Stage 4 flag at 1. Kupe founded his
  capital by turn 12. Giving him city 450 converted the Amphitheater
  to a Marae. With nine citizens the Fashion House kept 1 Production
  and 1 Gold and the Marae plot kept 2 Tourism. Pillaging it dropped
  these to zero and cleared both flags. Direct repair restored the
  yields. All seven flags matched their sources on turn 13.
* Repeated from the same save with the packaged fix in `pillage`.
  Six native unit operations against six different civilizations cleared
  the affected art properties immediately, including both failed cases.
  Only the three Stage 4 targets lost their specialty flags. The intact
  Fashion House in city 450 retained 2/2 and its Quarter retained 6 Tourism.
  The AI Horseman at 449 did not pillage. For a separate local policy
  control, damaged the Amphitheater via FireTuner and called the same
  owner refresh after SQL settled. Tourism went from 6 to 0. Repair
  was unavailable under the enemy unit. Removing that fixture unit and
  finishing the native repair restored 6 Tourism, 2/2 and both flags.
* A direct `SetPillaged` call bypasses the unit operation. Its flags
  can still lag until a gameplay refresh. Damage from disasters and the
  rendered appearance have not been verified by this test.
* The simulated cross-city pillage regression failed before the change
  and passed after it. The Quarter, transaction and adjacency suites
  passed 370 tests and 1,780 subtests on the `guard` database, with ten
  Mill tests run through their standalone entry point. The twelve
  gameplay contract checks and the Historic Moments fixture passed.

### Medieval start, Jianzhen and nine unique districts

The `med` game used the gameplay files from 3ebc61a6 with CSC alone on
DX11. Large Continents, Abundant resources (3), map seed 18122616,
game seed 18122615, ten majors, three city-states. Before adding any
test resources, compared the generation log with the actual deposits.
All 38 plot indices were distinct and matched their logged resources.
There were 15 Flax, 15 Cotton, three Silver, three Silk and two Dyes.

The timeline opened with Adi Shankara on turn 136, then Bodhidharma
and Jianzhen. Accelerated Prophet points for Greece and Russia in
sequence. On turn 137 raised Rome from 3 to the displayed 120 points.
Recruiting Jianzhen through the player operation spent all 120 points.
He could not found a religion at 4106. A move to Holy Site 3915 cost
one movement point. Founding remained unavailable until Rome adopted
Balm of the Gods on turn 138. The founding operation consumed Jianzhen
and granted two beliefs. Verified Buddhism, Divine Inspiration and
Pilgrimage, completing timeline recruitment for all twelve individuals.

Settled nine additional cities by native operations, purchased tiles and
checked all 18 district placements. Accelerated 40 eligible building
orders, including all three producers at every site. Each recipient had
a capital and the required research before the turn 138 gifts. Every
listed district converted and retained its Service on the same plot.

| City | Replacement | Host plot | Service |
|---|---|---:|---|
| 1317 | Acropolis | 1221 | Stage Manager |
| 4106 | Lavra | 3915 | Incense Bearer |
| 719 | Royal Navy Dockyard | 717 | Dockmaster |
| 1513 | Ikanda | 1321 | Surgeon |
| 1722 | Cothon | 1627 | Dockmaster |
| 2294 | Suguba | 2295 | Innkeeper |
| 2000 | Observatory | 1905 | Pharmacologist |
| 936 | Thành | 934 | Surgeon |
| 3536 | Hippodrome | 3727 | Groundskeeper |

Pillaging the nine Specialty improvements disabled only the three
Stage 4 Services. Damaging the Base improvements disabled all nine.
Restoring only Specialty left all nine off. Restoring Base brought
back all nine. The SQL sources and mirrored art flags agreed at each
step. Ordinary customer payments continued through supply loss.
All nine final building readings, plot Tourism, Service locations and
six Stage 3 amounts matched the post-transfer baseline. On turn 139,
the Observatory city fell from ten to nine citizens. The Alchemist
changed from 2/2 to 1/1 and the University from 6 to 5 Science.

The `ml` session reloaded the turn 139 autosave in a fresh DX11 process.
Compared the 15 GameCore rows (nine cities and six payment properties)
and 13 UI rows (nine buildings and four religion readings). All matched
the end of the earlier run, including the Observatory's lower payments.
All 38 added deposits still matched. The one-time map flag was set and
there were no new placement messages. AI Lite logged standalone startup
and Lua logged no runtime error.

#### Building the unique districts after transfer

Repeated the Medieval setup in `direct` with the same nine sites. This
time Rome placed only the nine Quarters and completed their 27 producers
through eligible build orders. The customer sites were empty before
and after the turn 137 gifts. Each recipient had a capital.

All nine plots passed `CanHaveDistrict` for their actual owners. Both
production checks passed for the unique district in each city. The
ordinary district was unavailable. Used the native build queue in
FireTuner to place and complete each unique district for its owner,
then checked and created the nine first buildings and four successors
on their respective plots. This tests eligible construction under the
owning civilization. No AI decision or player click is implied.

Compared `direct/services` with `med/all9` and `direct/payment` with
`med/afterpay`. All 18 rows matched exactly, including population,
customer type and plot, source and art values, Production, Gold,
customer yields and Tourism. No conversion was involved in this run.

### RomanHoliday with the district planner disabled

The `off` session used 3ebc61a6 with the same four Workshop subscriptions
as [the enabled run](#grand-eras-and-flour-exports). Set RomanHoliday's
`RH_AI_CONFIG_MP_COMPAT` to 3 in a single-player game. Verified the
setting, the compatibility marker, absence of `RH_MICRO_DPLAN_NUDGE`,
an empty `CSC_AI_LiteProfile` on turns one and two, and no startup line
for either Lite profile. No foreign key failures or gameplay SQL errors.
Calendar and Merchant Leagues remained the relevant unlocks.

* Settled the same five producer cities plus buyers 646 and 1552 via
  native commands. Repeated the four routes. Compared all eight city
  rows and seven Better Trade Screen rows both before and after
  Feudalism. All 30 rows matched the enabled run. Turn two still had
  four flour imports, Water Mill at 2/2 and Wind Mills at 3/3 and 2/2.
* Called the installed ProductionPanel tooltip handlers. Each first
  Quarter in 1122 showed no penalty. In 1496, with the Bakers' Quarter
  complete, both remaining tooltips showed −33%. Starting the Tailors'
  Quarter at 1436 did not increase the penalty. Completing it changed
  the Apothecaries' Quarter to −50%. Selecting the capital and returning
  restored the respective messages. The listed district cost was 60.
  The foundation at 1497 retained −50%. After completion none of the
  three showed a new-construction warning. Base-value requests omitted
  the live city penalty.
* The customer adjacency callback returned three Quarter lines for the
  Commercial Hub, two for the Holy Site, one each for Campus, Harbor,
  Encampment, Theater Square, Entertainment Complex and Water Park,
  and none for the Industrial Zone.
* The stock city data lists River access with the Water Mill at 1496
  and No river access with the Wind Mill at 709. Checked three river
  crossings at 1435 and none at 649 or 1582. Each had only the applicable
  flag. Both definitions require purchase and have no purchase yield.
  While intact, the production panel excludes them even when the queue
  reports the opposite flag as eligible. No layout change was made.

### Muted notifications with Sukritact's city panel

The `silent` session used CSC and Workshop 2781905367 on the standard
tree. Confirmed `CSC_SUPPRESS_SUPPLY_CHAIN_NOTIFICATIONS` was true,
`Suk_MCUIS` was present and the `CSC_UI_Notifications` context was
absent. The stock panel lacked WoodBacking. CSC attached the icon
container to MainPanel. Read the actual root visibility, queried rows
and child tooltips.

* With Feudalism, the Granary at 1496 showed one Storekeeper from
  the Water Mill. Damage to Plantation 1376 hid the container and
  returned zero icons. Repair showed one again. Switching to capital
  1311 hid it and returning to 1496 restored it. Hidden roots retain
  pooled children, so counting child controls alone gives a false
  positive.
* With all five chains supplied, the five producer cities had three
  icons each and the capital had none. Checked both Mills, both
  entertainment venues and the three Services of each other Quarter.
  All eleven distinct modifier icons returned localized text.
* Captured each right-click callback through the installed MCUIS
  requested-icon event with a probe frame. Invoking each handler
  opened the matching native Buildings page. Read the current page
  ID and title, closed the screen and verified reset cleared the
  callback. Both Storekeeper variants opened the same page. This
  exercises event handling and navigation. Pointer hit areas and
  rendered layout still need a visual check.

### Tornado damage and recovery

Used the Firaxis Random Events panel operation in `silent`. Selected
Tornado Outbreak by index and verified each target in
`RandomEvent_Terrains`. These are three deliberately triggered
first impacts on turn one. Native damage selected the affected tiles
and buildings. Every repair had to pass the build operation and both
production checks before accelerated completion.

* **Tailors, 834.** An outbreak at 774 hit the Theater Square,
  Amphitheater, Quarter and all three producers. All three source and
  art pairs and the specialty flag cleared. Repaired the Quarter,
  Workshop, Tailor, Fashion House, Theater Square and Amphitheater.
  The first two Services returned separately. The last required the
  Amphitheater. With the disaster popup still open the UI showed two
  damaged districts, and the final art and specialty flags lagged.
  Closing the popup restored the three badges, matching flags and
  2 Production and 2 Gold at population ten. Closed the popup before
  issuing any more repair orders.
* **Bakers, 709.** At 650 the Street Carnival, Arena and Zoo were
  damaged. The Storekeeper and Innkeeper stayed active. Groundskeeper
  and both Café payments disappeared. District and Arena repair alone
  left Stage 4 off. Repairing the Zoo restored three badges and 2/2.
* **Apothecaries, 1516.** The outbreak at 1517 damaged the Shrine,
  Quarter and three producers. Population fell to nine. Spices at
  1578 lost the Plantation entirely. The Copper Mine survived. Even
  after all five repairs the panel correctly hid all three badges.
  The University exchange paid 1/1 independently of supply. A Builder
  passed the native improvement check and replanted Spices. All three
  badges returned. All fifteen Service sources matched their active
  art flags and all five Quarter specialty flags were on.

The same-tick reads inside the damage and completion calls sometimes
precede the final property update. Check again after playback and
popup dismissal. The observations above cover the settled state. No
manual Service refresh was used.

### Conservatory with Monopolies and Oceans

The `coverage` run used the standard tree with CSC, Garden District,
Resourceful 2, Sukritact's Oceans, CIVITAS Resources Expanded, Wetlands
and RomanHoliday 5. Confirmed both game modes active, animal resources
on, removal of passive M&C bonuses on and removal of unused resources
off. Confirmed the live Café description included the Conservatory,
Industry and Corporation and no unresolved localization key.

Settled 855 and purchased Wine plot 853. The Wind Mill and Café at 854
and Pavilion and Conservatory at 794 passed production checks. The
Base plot was Rice 914. Improved the two additional Wine plots 856
and 795 outside the Quarter's adjacency. Both upgrades at 853 passed
the native improvement check. At eleven citizens the Café received
2 Production and 2 Gold from the Conservatory throughout.

| Wine at 853 | Café Food | Conservatory Culture | Tourism at 794 | Active Service |
|---|---:|---:|---:|---|
| Plantation | 2 | 2 | 2 | Yes |
| Industry | 3 | 2 | 2 | Yes |
| Corporation | 4 | 2 | 2 | Yes |
| Pillaged Corporation | 1 | 2 | 0 | No |
| Repaired Corporation | 4 | 2 | 2 | Yes |

The established Service stayed at 794. The source, art and specialty
flags switched together. The Civilopedia material paragraph listed
Coral once with the Oceans icon and listed Kelp. The active resource
catalogue included Sukritact's Coral only. The removed Resourceful 2
Coral still had type tags. No duplicate resource or chapter line was
observed. Confirmed Peat, Opal and Plums mappings for parked chains.

The database passed the foreign key check. Both private planning yields
were in `RHAITags`, the planner marker was 1 and the Workshop profile
started. The gameplay log contained one missing-table error. Workshop
3840533557 queries `RH_LPL_Races` inside a protected call in
`core/Strategies/m01/m03/m47/RH_m105.lua`, line 267. No CSC code
issued that query. Left the Workshop installation untouched. No Lua
runtime error was logged in this run.

### City Lights and Wonder Services on an older save

Loaded a disposable copy of the combined turn-nine save from
`e407cc89` with the original 17 companion mods and the gameplay
package from `542d47e7`. All three Wonder locations and flags,
the seven boosts, six Portraits and four domestic routes survived.
This tests one specific upgrade. It cannot establish general
compatibility with earlier saves.

* With Simple UI Adjustments, called the plot tooltip's normal
  `FetchData`, `FetchAdditionalData` and `GetDetails` sequence.
  Bolshoi, Broadway and Sydney each returned one header and the
  correct Ballet Dancer, Musical Actor or Opera Singer. The control
  at 1434 had neither. Switching the open Buildings panel between
  the cities gave a Wonder at sort key 100 and its own Service at
  101, 102 or 103. The control cleared the visible rows.
* Pillaging the three Specialty improvements disabled each host
  after the gameplay callback. Wonder Tourism fell from 6/5/4 to
  4/3/2. All three names remained visible, as intended for persistent
  Services. Repair restored the flags and 6/5/4 Tourism.
* Used the existing Borough at 1972 in city 1971. Bought 1909,
  placed eligible Wine and built both Gold buildings in the Borough.
  The Trading Post was still illegal on Woods. A Builder cleared the
  Woods and the operation became legal. Built Bakers at 1970,
  adjacent to farmed Wheat 1910. Queued and accelerated the Wind
  Mill and Café. Replenished the Builder's movement and used its
  normal build operation for the Trading Post.
* Café Food went from 1 to 2 on construction, to 1 with the Post
  pillaged and back to 2 after repair. With the Post intact, damaging
  just the Café took the Wine tile from 2 Production and 5 Gold to
  1 and 4. Repair restored both. This isolates the reciprocal payment
  from the Trading Post's own Gold.

The temporary load copy was removed from Single after loading.
Verified normal exit and restoration of all 946 installed files,
144 mod preferences and six autosave files.

### Stock Buildings panel with two Wonders

CSC alone, game seed 18122607, map seed 18122602, Mongolia. Founded
835 with a Settler and bought the additional plots. Built the Theater
Square at 833 and Tailors at 894. Supplied the Textile Workshop and
Fashion House with Cotton 953 and Dyes 954. At 11 population, the
Amphitheater, Bolshoi 834 and Broadway 893 took Fashion House Production
and Gold from 2 each to 4, then 6. Both Wonder placements passed the
native checks. Used queued construction with accelerated progress.

Opening Buildings raised a Lua error at line 117 of the original
`CSC_WonderServiceCityBreakdown.lua`. Stock Wonder rows are Grids and
have no `SetVoid1`. The two performer rows were hidden, even though
they appeared in plot tooltips. Simple UI Adjustments uses buttons.
The first fix sorted controls locally and restored both rows on open.
Pillaging Dyes with the panel open exposed a second issue. The panel
rebuilt its own rows after the performers, leaving both performers at
the top. Observed the native live city data event on repair.

The revised panel also queues its refresh after those native rebuilds.
Replayed the same turn-one save. Read the actual visible labels in
order. Bolshoi Theatre, Ballet Dancer, Broadway and Musical Actor
stayed together through Dyes pillage and repair, four switches between
the capital and 835, and completion of Writing. The capital cleared all
four rows. Tourism at Theater, Bolshoi and Broadway went from 2/4/4
to 0/2/2 and back to 2/4/4. The Fashion House retained 6/6 throughout.
Both plot tooltips retained one matching performer. No Lua runtime
errors on this replay. Verified restoration after each stock run.

The Lua regression in `project/tools/adjacencies/test_wonder_panel.py`
reproduced both failures against the original and intermediate files.
It reverses host order, rebuilds native rows, reuses hidden controls and
checks event cleanup. The revised Quarter, transaction and adjacency
selection passed 369 tests and 1,780 subtests.

Repeated with Simple UI Adjustments and the same combined save. Each
of Bolshoi, Broadway and Sydney had exactly two visible rows, its own
name followed by the performer. The control had zero. Returning to
Broadway, both rows stayed ordered across supply loss and repair.
Confirmed 6/5/4 → 4/3/2 → 6/5/4 Wonder Tourism again. No Lua runtime
errors. The stock and Simple UI replays used the same panel file,
SHA-256 `cb90acb38ba9f03322508859c89502f66916c7255cc6bb1c560cb24d0c0ca532`.

### Hotseat limit on Shadow

The local lobby accepted two human seats and two computer players.
After hosting, FireTuner no longer exposed a listener for the game
process. No gameplay or player handoff was observed. The session
controller timed out trying to reconnect. Avoid repeating this procedure
unattended on Shadow.

Stopped only the verified disposable lobby process after confirming
the logs and save files were unchanged. Restored the original package
after exit. A fresh DX11 main menu restored and verified the original
144 mod entries and auto-start off. That session exited normally.
Compared all 946 installed files, six Single autosave files and 24
Multi autosave files against their original hashes. All matched.

The separate multiplayer hardening and AI reload checks passed 18 tests
and 15 subtests, including simulated hotseat sender changes. Live
hotseat and two-client synchronization remain open.

### Building payments after transfer

Use the standard-tree M&C run above. At turn ten transfer 834 from
Brazil to Byzantium by gift, then recapture with a native melee attack
and keep the city. The city ID changed from 196610 to 131073 to
983042. The Workshop, Tailor, Fashion House and the three Service
locations survived. Removing Cotton 893 cleared both supply flags
and all three Service badges, and restoring it brought them back.

* With the Amphitheater intact and nine citizens, the Fashion House
  showed −1 Production and −1 Gold instead of +1 each. At eight
  citizens the next turn the amounts were unchanged. Both city and
  center plot reported the correct one-stack bit. Pillaging the
  Amphitheater changed both payouts to −2 and repairing it restored
  −1. City Production remained 14.859375 and Gold 20.109375. The
  production breakdown omitted the Fashion House.
* Gift 1516 to Korea. The Campus became a Seowon with the University
  and Pharmacologist at 1576. Both Alchemist returns were zero instead
  of two at population 12. Pillaging the University gave −2, with
  zero again on repair. Both cities retained the discrepancy when
  reloading turn eleven. Check a single transfer and active modifiers
  during building recreation before attributing this to the Lua writer.
* In the control gift of 1496 to Byzantium, Street Carnival and Zoo
  disappeared. A legal Hippodrome at 1436 with an Arena and Zoo
  restored the Service there. The Café returned 1 Production and
  1 Gold at seven citizens, zero with the Zoo damaged, and 1 on repair.
  The lost original district is a difference between the cases.

#### Matched attachment experiment

In the private `transfer` package only, compared Production to the
unchanged City Center Gold rule on turn 13. Moved the 20 Fashion House
Production bits to the major leader trait with a player-cities effect
and the 20 Alchemist bits to the Alchemist building. Kept their plot
requirements. Checked the loaded database before proceeding.

* With ten citizens and no buyer route the Fashion House paid 2/2,
  then 0/0 on Amphitheater damage and 2/2 on repair. The Alchemist
  paid 0/2, 0/0, 0/2. Reject the building attachment as tested.
* With nine citizens and no buyer route the Fashion House paid 1/1.
  Gift 834 once. Both active effects listed the new owner's subjects
  and the one-stack bit was set. Payments fell to 0/0, then −1/−1
  on Amphitheater damage and 0/0 on repair. Changing the attachment
  to the player failed to fix the transfer.
* Gift 1516 with a buyer at 1642. The route was lost. The Apothecary
  and Alchemist each showed −1/−1. University damage changed the
  Alchemist to −1/−2 and repair restored −1/−1. Include export payouts
  in the next test even for sellers with no population payment.
* Damage both partners again, verify both bits clear, then gift both
  cities back. Sellers started at zero. Repair through the native build
  queue restored the expected 1/1 at the Fashion House and the same
  0/1 as the experimental Alchemist without an export. Check activation
  during building recreation with an explicit recipient prerequisite.
  No trial binding shipped. Verified clean exit, the 946 installed files,
  144 preference entries and the original six autosave files.

#### Recipient checks

The `gate` package added a city-has-building requirement to Production
only, retaining the original City Center owner and using Gold as the
control. Gifted 834 and 1516 at nine population with active sales.
Both routes ended. The Fashion House and Alchemist each showed
1 Production and −1 Gold. Damage to their partner buildings changed
these to 0 and −2, with 1 and −1 on repair. Tailor and Apothecary
export income was 0 and −1. Recapturing 834 gave 1 and 0, with
0 and −1 on Amphitheater damage. This isolates an activation problem
when a payment bit survives longer than the old city's buildings.

The `guard` build added the requirement to both yields, to the
population payments for customer buildings and to Genroku's sale.
No new Lua state. The original property still controls payment. A
recipient must also exist in the city. The live M&C database had 253
such requirement sets for 15 recipients, no new gates on imports and
176 route payment rows.

* With ten citizens each of the three specialty sellers earned 2/2,
  then 3/3 after sales. At nine citizens, Tailors and Apothecaries
  showed 2/2 each before the gifts. After transfer, the Fashion House
  and Alchemist returned 1/1 and both consumer sellers returned 0/0.
  Damage to each partner gave 0/0, and repair restored 1/1. The
  Seowon's University returned to 5 Science.
* Recaptured 834 with a native melee attack and chose Keep. At six
  population the Fashion House still gave 1/1. Damage and queued
  repair of the Amphitheater, then of the Fashion House, each gave
  0/0 and 1/1. Amphitheater Culture changed from 4 to 3 to 4 during
  the Fashion House test. At turn four, populations 5 and 8, both
  sellers still showed 1/1.
* After a menu reload of that turn, both 1/1 returns, the Amphitheater
  and University yields, and all 15 Service locations matched. In a
  separate scripted owner change after the attack, 1496 lost its Street
  Carnival and Zoo. Water Mill income fell from 4/4 to 3/3, Bakery
  from 1/1 to 0/0 and Café from 3/3 to 0/0. Transfers here used
  `CityManager.TransferCity` with BY_GIFT to exercise the lifecycle.
  Only the recapture used a normal attack and Keep decision.
* Recompiling the original change on an already populated database
  failed the one-requirement check. Updated validation to handle
  the recipient and bit together, including the late route reader.
  Replayed on the `guard` database and checked identical rows in all
  nine native and route tables compared. Tested corrupt recipients
  and missing links. The sixteen reduced native catalogue variants
  differed from 3b362f28 only by the new requirements, arguments and
  links. The suite passed 368 tests and 1,780 subtests.
* Both runs exited normally and restored the original CSC package,
  mod preferences and autosaves. The reload copy was moved back to
  the QA folder after use. This verifies new transfers.

#### Existing losses in a pre-fix save

Loaded a disposable copy of the original `rate/AutoSave_0011.Civ6Save`
via the main menu with the recipient checks installed. The Fashion
House and Alchemist still had a two-point deficit in each yield. The
Café in the control city paid correctly. Below, each number is both
the Production and the Gold read from the respective building.

| State in the copied game | Café | Fashion House | Alchemist |
|---|---:|---:|---:|
| Loaded at populations 7, 8 and 11 | 1 | −1 | 0 |
| Zoo, Amphitheater and University damaged | 0 | −2 | −2 |
| Customers repaired | 1 | −1 | 0 |
| Populations 7, 10 and 9 | 1 | 0 | −1 |
| Original populations restored | 1 | −1 | 0 |
| Producers damaged | 0 | 0 | 0 |
| Producers repaired | 1 | −1 | 0 |

As a diagnostic, removed the Fashion House in FireTuner and rebuilt
it through a legal city build order with accelerated completion. Its
return was still −1 for both yields. City totals were still 14.859375
Production and 20.109375 Gold. Evidence is in `legacy`, from `before`
through `pay`. Only the test copy was changed. No reliable marker
distinguishes all affected cities or the size of earlier losses. Avoid
blanket compensation. To avoid a known past loss, start from before
the affected transfer with the fix installed.

## Source coverage index

This index maps the 51 Lua files in the tested package manifest to the
observations above. Names omit the Lua extension. Rows include shared
helpers used by the named feature. The tests exercise feature paths and
do not measure line or branch coverage. Visual layout, other clients and
mutually exclusive mod setups have separate limits.

Compared the 51 distinct names below to the manifest. No missing or
extra Lua names. The manifest also references 112 SQL files including
conditional support and localized text. Compared those 163 files to
`84db712c`. Only `Text/CSC_QUARTERS_TEXT.sql` differed after the
concurrent Civilopedia introduction change. The automated rerun passed
370 tests and 1,780 subtests. The standalone lens entry point passed
244 plot classifications and its panel, pin, readiness and flow checks
with the installed game and More Lenses scripts.

Matched the manifest's SQL paths to actual `Loading` lines in the saved
Modding logs. Across `bbg751`, `combined`, `fixed`, `gran`, `live`,
`opening`, `repeat` and `standard` the union was 96 files. The
`coverage` run added eleven paths across CIVITAS, Wetlands, Oceans,
Resourceful 2, Garden District and RomanHoliday. The five remaining
files were precisely the parked Quarter definitions. This establishes
load history for 107 of 107 active SQL paths across revisions. It
does not prove every conditional row or text variant executed.

| Packaged sources | What was exercised |
|---|---|
| `CSC_MaterialMap`, `CSC_MaterialMapCore`, `CSC_MaterialMapDefinitions` | Generation on and off, Abundant deposits and one-time initialization on reload. |
| `CSC_BakersPlacementTerrain`, `PlotInfo_CSC_QuarterPlacement`, `ToolTipLoader_CSCQuarterConstruction` | River and hill cases, native placement and eligibility checks, production text with zero to two completed Quarters. |
| `CSC_AdjacencyCore`, `CSC_AdjacencyGameplay`, `CSC_AdjacencyPresentation`, `CSC_AdjacencyUI`, `AdjacencyBonusSupport`, `CSC_StockAdjacencyBonusSupport`, `CSC_DetailedMapTacks`, `ToolTipLoader_CSCQuarterCustomers` | Placement, customer lines, reciprocal yields, policies, Mill repair and map tack forecasts. Forecast tests include offline controls. |
| `CSC_CustomerPopulationReturns`, `CSC_ArtProperties`, `CSC_Surgeon` | Per-citizen returns, stacked customers, damage and repair, specialist counts, Service flags, healing and ownership changes. |
| `CSC_TradeRouteCore`, `CSC_TradeRouteFacts`, `CSC_TradeRouteInteractions`, `CSC_TradeRouteInteractions_Gameplay` | Local supply, accepted and rejected routes, multiple sellers and buyers, exports, imports, Amenities and reload. |
| `TradeRouteChooser`, `TradeSupport`, `UnitPanel`, `CSC_BBG_UnitPanel`, `CSC_BTS_TradeRoutePreviewSupport`, `Suk_YieldTT` | Native and optional previews, active Trader, BBG panel, BTS, city yield breakdown. |
| `CSC_EngineeringEureka`, `CSC_ResearchBoosts`, `CSC_KilicAli`, `CSC_PolicyCardEstimates` | Objectives on both trees, Great Admiral action, economic cards and policy estimates. |
| `CSC_HistoricMoments`, `CSC_MomentAwards`, `CSC_MomentTypes`, `CSC_SplendidQuarters`, `NotificationPanel_CSC_Moments` | Seven awards, Taj Mahal, repeat triggers and reload. Timeline selection and notifications include offline fixture checks. |
| `CSC_QuarterLensSupport`, `CSC_QuarterServicePins`, `CSC_QuarterTooltip`, `CSC_SupplyChainsLensPanel` | Classification, projected placement, material flow, pin removal, restored pins and More Lenses callbacks. |
| `CSC_WonderServicePlacement`, `CSC_WonderServiceCityBreakdown`, `CSC_WonderServicePlotTooltip_Base`, `CSC_WonderServicePlotTooltip_Suk` | Three Wonder hosts, two in one city, panel switching, pillage and reload. See the named UI checks for which tooltips were read directly. |
| `CSC_ServicePresentation`, `CSC_UI_Notifications`, `NotificationPanel_CSC_UI`, `Suk_MCUIS_CSC`, `Suk_MCUIS_CityPanelFix` | Establishment, interruption, restoration, stack text and the independent notification option. Loading an add-on alone does not establish correct panel behavior. |
| `CivilopediaPage_CSC_QuarterDistricts` | Page IDs, localized titles, history navigation and optional Great Person portraits. |
| `CSC_AI_Lite` | Standalone, Workshop planner enabled and Workshop planner disabled. These runs do not establish strength or online AI guidance. |

## Restoration after the second pass

The resumed run used `return3` as its starting snapshot. Compared
`return3`, `pillage`, `med`, `ml`, `off`, `legacy`, `silent`,
`direct`, `owner` and `coverage`. All ten sessions started with the
same 946 installed CSC file hashes, 144 mod preferences, auto-start
disabled and the same six autosave files. All ten games exited with
code zero and verified the preferences before closing.

On runs with extra turns the single-turn restore guard flagged the
additional saves. The outer restore script checked their hashes after
shutdown, retained the generated turns in the QA directory and
restored the originals. All ten autosave checks passed. The final
installation and autosave tree matched the starting hashes. No test
BBG installation, temporary single-player load copies or running Civ
process remained. The tested build is in Git. The installed package
is the one present before the run.

## Independent review notes

Gemini 4 Neon (`gemini-4-neon`) found no reliable standalone correction
to the native percentage. It recommended retaining 10 pending a design
decision. The decimal test and vanilla policy support this conclusion
without proving the engine's exact conversion. Usage was 94.17 s,
16.50735 AI credits, 60,740 input tokens (37,990 cached, 0 cache writes)
and 6,075 output (4,676 reasoning).

For transfers the same model suggested comparing a native yield attached
to the receiving building with a City Center attachment and a player
trait. Verify those lifetimes before moving any bindings. The observed
bits already matched, so there is no evidence for a compensating Lua
writer. Other payment ladders still need independent controls. Usage was
201.52 s, 52.27848 AI credits, 527,657 input tokens (449,732 cached,
0 cache writes) and 14,770 output (10,668 reasoning).

For the flour trial Gemini 4 Neon (`gemini-4-neon`) recommended two
channels using the existing Service property, producer checks, narrow
reader validation and exclusion from finished-goods policy counts.
Check preview invalidation and forecasts separately. Removing the
effect attachments outright would also remove a presentation anchor,
so the trial kept those links. Usage was 92.22 s, 26.776185 AI credits,
204,352 input tokens (155,619 cached, 0 cache writes) and 6,548 output
(3,695 reasoning).
