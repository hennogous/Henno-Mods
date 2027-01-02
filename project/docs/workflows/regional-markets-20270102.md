# Regional Markets, 2 January 2027

[Player rules](../../../design/gameplay/policies.md) · [Quarter lenses](../integrations/csc-quarter-lenses.md)

Regional Markets replaces Consumer Credit in the Tax Collector slot.
Keep the same promotion ID and City Lights Customs House unlock.
The buyer city's established Reyna extends ordinary sales and lets supplied
producers add to an existing Stage 3 Service. Liang can independently extend
the producing Quarter's purchases. Both still require adjacent supply for
Service activation. The original trade tests below predate regional stacking.

## Implementation checks

- The Stage 3 gameplay scan indexes working venues in Reyna's city by transaction.
  Use exact plot distance two, including map wrap, and the same owner. Reuse
  the adjacent payment path and customer population for both sides. A remote
  sale skips the Market Rights supplier count. The old credit multiplier is gone.
- The lens uses the same range and Stage 3 restriction. Keep raised sales
  in Quarter focus. In Service focus highlight a raised sale only if the
  district and producer both qualify. Apply the same rule to the ledger.
  No intermediate plot is a participant.
- Lite checks the second ring in fixed order during building requests for a
  founded Quarter. Only Stage 3 requests can use those venues. A temporary
  assignment must not change permanent placement or forecast a Service.
  No new persistent state or random decision is involved.
- Run the transaction, Quarter, gameplay and Lite suites, Quarter lens harness
  and player site build. Additional Lua checks against the gameplay database
  covered distances one to three, other owners, unequal populations, unique
  replacements, pillaging and ordinary specialty sales.

## Regional Service stacking

The late policy pass extends only the effect and Great Person point
attachments in `CSC_RegionalRoots`. Reusing their IDs keeps the native
Service notification, lens marker totals and Great Person points aligned.
To register another Stage 3 Service, add its two attachment IDs and check
the producer, customer and hidden Service naming against the SQL generator.
The grant, slot, art, host observer and Market Rights remain local.

The producer requires the original unlock and an adjacent improved Base
Material. A distant sale can contribute only if the district has a working
customer and Reyna is established there, and at least one adjacent Quarter
of the same industry passes that supply check. The receiving district's
`CSC_REGIONAL_*_OPEN` property records Reyna and local supply. The native
customer requirement checks the working building separately. A remote
supplier therefore cannot sustain its own Service.

The first live trial exposed a timing issue. The Armory repair callback
preceded the update of its grant observer, leaving healing at 10 rather
than 20 until an unrelated event. Read the adjacent producer's independent
`_SUPPLIED` property instead. The extra scan covers at most six neighbors
per eligible host in the governed city. The city center tracks whether
its district flags need clearing after reassignment. District removal
clears the plot before reuse.

### Stacking tests, DX11 with Grand Eras and City Lights

The second run in `CSC-Governor-Replacements/stack02` used a local and
a distant producer for each industry. At establishment the Innkeeper went
from 2 to 4 Housing, Sacristan from 10% to 20% Faith and Surgeon from
10 to 20 HP. Each had two Great Person point effects and one grant.
The City Lights promotion description retained its Customs House clause.

- Pillage and repair of the Armory, Temple and Market in isolation removed
  and restored both contributions immediately. Pillaging the local Bakery
  left only the sale from the distant Bakery. Removing and replacing the
  improvements tested both local and distant supply.
- On a distant Plantation change the UI context's raw healing property
  could lag by one change. The gameplay value used to heal units and
  the lens tooltip agreed at 10 and 20 HP. Check the gameplay property
  when testing healing, not just a UI read of the property.
- Focusing Sacristan or Surgeon highlighted the appropriate bridge at full
  opacity and dimmed unrelated Market sales to 26/204. The ledger listed
  the Service only while the producer contributed.
- A third city added a second distant Bakery. Innkeeper gave 6 Housing
  and 3 Great Merchant points, with one grant and one supplier for Market
  Rights. Pillaging the adjacent Bakery removed all 6 Housing while both
  distant sales remained. Repair restored the full stack. Moving Reyna
  returned all three Services to their single-supplier values.

## Original FireTuner checks

Gathering Storm, DX11, 18 enabled mods including City Lights, Grand Eras
and Sukritact’s Simple UI Adjustments. CE was off. The test used disposable
cities and buildings. Evidence is under Desktop/Codex/CSC-Governor-Replacements/regional01.

1. With promoted Reyna establishing in Porto Alegre, all five distance-two
   sales were absent. On turn 6, the Market bought from a Bakery in Rio,
   a Tailor and an Apothecary. The Temple bought from the Tailor and the
   Armory from the Apothecary. All five lens links were raised. There were
   no Service pins or Market Rights suppliers from those sales.
2. Pillaging the Market removed its three sales and left the Temple and
   Armory active. Repair restored the payments. At population 10 the
   Bakery's city lost and recovered about 1 Production and 1 Gold and the
   customer city about 1 Food. Native amounts use fixed-point rounding.
3. Adding a supplied adjacent Bakery gave the Market two sales and just
   one adjacent supplier. Only that Bakery listed Innkeeper. Focusing
   Innkeeper dimmed the raised sale. Focusing the distant Bakery restored
   its bridge. Moving Reyna away left only the adjacent sale.
4. Great Exhibitions was absent while Pingala established. Once established
   in Rio it showed one of three goods and +5 Tourism. Switching to Porto
   Alegre hid the panel. Reassigning him hid it in Rio as well. The hidden
   control may retain its previous title, so check visibility and the
   rendered City Details panel as well as the text.

## Two governors on one chain

In a second game (regional02), a Wheat Farm at 1033 supplied a Wind Mill
at 1035 in Liang's Rio. The Bakery there sold to the Market at 1037 in
Reyna's Manaus. Before establishment the Farm showed 3 Food, 1 Production
and 0 Gold. On turn 6 it showed 3 Food, 2 Production and 1 Gold. The
10-citizen buyer contributed 10 to the seller's population count. The
8-citizen seller's rate was 33/256 and the buyer's was 26/256 per local
citizen, for totals of 1.03125 Production and Gold and 1.015625 Food.
The lens published exactly two raised links, both at full opacity in
Quarter focus (linkedWide.png). All three Stage 3 producer descriptions
resolved to text mentioning Regional Markets.
