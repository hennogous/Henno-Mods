# BBG 7.5.1 compatibility

Henno chose CSC's milling economy and no extra changes to Babylon's Palgum.
See [integration and three DX11 tests](../project/docs/integrations/better-balanced-game.md).
The selected Trader panel passed both a real Bakery supply off/on cycle and
Amani's establishment in Kumasi. BBG alone reproduced the Thule script error.

Resolved in the [seven-producer replay](../project/docs/workflows/gameplay-qa.md#material-plot-returns).
WorldBuilder ownership caused the missing tile bonuses. Normal purchase of
plot 1300 restored both Wind Mill returns with the same added Rice. All
seven pairs passed after purchase. Use settlement or native purchases,
check child subjects and read the plot in PlotInfo. Use pairs for sparse
GetOwnedPlots. Membership alone does not establish payout.

The [M&C replay](../project/docs/workflows/gameplay-qa.md#industry-and-corporation-scaling)
passed all five eligible producers at +1/+2/+3 for all three yields. The Wind
and Water Mills stayed at +1 on Rice. No base luxury qualified for Bakers in this mod set.
Use PlotInfo for GetBuildingYield and subtract the unimproved baseline.
