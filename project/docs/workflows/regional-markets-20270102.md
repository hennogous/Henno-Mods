# Regional Markets, 2 January 2027

[Player rules](../../../design/gameplay/policies.md) · [Quarter lenses](../integrations/csc-quarter-lenses.md)

Regional Markets replaces Consumer Credit in the Tax Collector slot.
Keep the same promotion ID and City Lights Customs House unlock.
The buyer city's established Reyna changes reach only. Liang may independently
extend the producing Quarter's purchases. Neither promotion extends Services.

## Implementation checks

- The Stage 3 gameplay scan indexes working venues in Reyna's city by transaction.
  Use exact plot distance two, including map wrap, and the same owner. Reuse
  the adjacent payment path and customer population for both sides. A remote
  sale skips the Market Rights supplier count. The old credit multiplier is gone.
- The lens uses the same range and Stage 3 restriction. Keep raised sales
  in Quarter focus. Exclude them from Service focus and the list of
  Services each Quarter supports. No intermediate plot is a participant.
- Lite checks the second ring in fixed order during building requests for a
  founded Quarter. Only Stage 3 requests can use those venues. A temporary
  assignment must not change permanent placement or forecast a Service.
  No new persistent state or random decision is involved.
- Run the transaction, Quarter, gameplay and Lite suites, Quarter lens harness
  and player site build. Additional Lua checks against the gameplay database
  covered distances one to three, other owners, unequal populations, unique
  replacements, pillaging and ordinary specialty sales.

## FireTuner checks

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
