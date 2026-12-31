# Better Balanced Game

Tested 31 December 2026 with [BBG 7.5.1](https://github.com/CivilizationVIBetterBalancedGame/BetterBalancedGame/releases/tag/7.5.1)
(`75788da`) and a review build from CSC `4f166f38` plus this change. The
Firaxis manifest task packaged the checkout with the installed cooked art.
The release ID is `cb84075d-5007-4207-b662-c35a5f7be260`. Check it against
the release manifest when updating support. Beta IDs are outside this test.

## What loads

- Bakers removes the City Center Water Mill at 100. BBG attaches its Farm
  and Terrace Farm bonuses at 11611 and 11614. At 16020, `ModSupport_BBG.sql`
  removes those two links if the original building is absent. Preserve the
  modifier definitions and the separate Palgum attachment. Both CSC Mills
  retain their own production and material rules.
- BBG replaces `UnitPanel` at 19999 to display Messenger. CSC imports its
  base panel at 50001. The BBG-only wrapper at 50002 includes
  `UnitPanel_Expansion2`, which loads Expansion1 and then the base panel.
  CSC's `TradeUnitView` combines native yields, Messenger and Quarter deliveries
  in one pass. BBG pays Messenger through city modifiers. The panel only
  displays it. Recheck the [upstream panel](https://github.com/CivilizationVIBetterBalancedGame/BetterBalancedGame/blob/7.5.1/ui/replacements/unitpanel_bbg.lua)
  and governor rules on upgrades because this wrapper supersedes BBG's panel.

## FireTuner checks

DX11, Gathering Storm, Tiny Continents, game seed 18122601, map seed 18122602.
The fixture used native settlement and trade operations with accelerated
technology, civic, building, unit and resource setup. The comparison used
the same plots for the producing city, Quarter and material. Capital starts
differed. Panel checks captured calls to the live entry renderers and
forwarded them to the original controls.

1. With both mods, gameplay validation and SQLite foreign keys passed.
   The vanilla Water Mill was absent. Both Quarter Mills cost 80 Production.
   Only the Palgum had the BBG Farm attachment. No building had the BBG
   Terrace Farm attachment. The seven standard CSC research objectives survived.
2. Rio de Janeiro imported from São Paulo. The route's native 1 Food and
   1 Production became 2 Food, 1 Production and 1 Amenity in the panel.
   Removing the Rice Farm cleared the Bakery supply flag and import count.
   The panel returned to native totals. Restoring the Farm restored both
   flags and both extras.
3. São Paulo traded with Kumasi. Amani was assigned on turn 2. On turns 3
   and 5 the route displayed only native Gold. On turn 7 both BBG plot flags
   were set and the panel added 2 Food and 2 Production to the native 4 Gold
   and 3 Culture. The BBG Production modifier targeted São Paulo.
4. With CSC alone, the Messenger function was absent. The supplied Bakery
   preview still returned 1 Food and 1 Amenity.
5. With BBG alone, both original Water Mill links and the Palgum Farm link
   were present. The Palgum had 0 Housing and no river restriction in both
   BBG runs. The combined game retained CSC's existing removal of the vanilla
   Water Mill replacement relationship.

## Follow-up

In both the combined game and the CSC-only control, a worked Rice Farm on
plot 1300 adjacent to the Wind Mill on 1301 showed 4 Food, 0 Production
and 0 Gold through `Plot:GetYield`. Both setups used WorldBuilder to assign
the plot. On the [normal purchase replay](../workflows/gameplay-qa.md#material-plot-returns)
the same Rice Farm went from 4 Food to 4 Food, 1 Production and 1 Gold
when the Wind Mill opened. This resolves the original fixture discrepancy.

With and without CSC, BBG registered `lua/BBG_Expanded/Thule.lua` without
the corresponding improvement. Line 37 failed looking up
`IMPROVEMENT_LIME_THULE_WHALESPERM`. The game continued. BBG's manifest
uses the criterion `BBGExpanded` for this script group but defines
`BBGExpanded_WIP` and `BBGExpanded_Release`. Leave this upstream issue
outside CSC's patch.

These are single-player checks. Two-client synchronization, additional UI
mods, BBG Expanded, save migration and visual inspection remain untested.
