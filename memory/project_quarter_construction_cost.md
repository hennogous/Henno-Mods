# Quarter construction cost, 29 December 2026

Henno specified a city-local increase of 50% of the first Quarter's cost for
each additional Quarter of any type, superseding the initial 25% example.
At 60 on Standard this gives 60, 90, 120, 150 and so on. Henno chose
option 1 for the three active Quarters, implemented in source on 29 December.

The three loaded districts previously used PREVIOUS_COPIES with parameter 10.
XP2 Windows 4de40abf uses a player count by district type for this model.
All three now use NO_COST_PROGRESSION with a zero parameter.
City Lights COREX_Core.sql lines 681–700, 1334, 1468–73 and 1686–97 show
shared owner-city production modifiers for all rural targets.

CSC_Q_ALL_Construction.sql at 110 gives -16 capped once and -17 capped twice
per target, or 60/89.55/120 effective work before other modifiers and rounding.
The base cost and purchases have no local surcharge. Extend the list and caps
before enabling a fourth Quarter. ToolTipLoader_CSCQuarterConstruction.lua reads
the same rows and counts complete, unpillaged peers in the selected city.
The Quarters concept and three district pages share one localized paragraph.

Offline tests cover all six orders, tooltip state changes and chapter links.
Verify native stacking, construction progress, pillage/repair, unfinished
foundations and tooltip display in a new game after building. A true price
via CE remains a separate option. Check the stored placement price and
purchase path separately if pursued.
