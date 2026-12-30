# Quarter adjacency cards, 30 December 2026

Henno requested one +100% adjacency policy for each implemented Quarter.
Henno approved Assize of Bread at Feudalism, Cloth Halls at Medieval Faires (Estates
with Grand Eras) and Pharmacopoeias at The Enlightenment in both trees.
See the [design](../design/supply-chain-framework.md)
and [direct policy bindings](../project/docs/integrations/csc-adjacencies.md).

The initial Firaxis manifest package at 9c0dede4 failed in game. Civ loaded
the card file before its inputs within the shared action. The correction
uses a separate 3500 action and clears the pin text cache on policy changes.
Rebuild with project/tools/adjacencies/build_test_package.py using the
installed CSC path, SDK ModBuddy/Extensions/Application/Civ6.Tasks.dll,
Framework/v4.0.30319/MSBuild.exe and a fresh output directory.
The read-only database clone covered 16 sources and 82 direct steps with
City Lights. Both unlock sets passed the Grand Eras replay and the refreshed
package includes the conditional override. Policy returns, BRS/EPC estimates,
local Mills and lens checks passed offline. The DX11 comparison in
Desktop/Codex/csc-ledger-playtest verified all three slot and removal
cycles in game. See the integration note above. Screenshots use the actual
pin hover callback and a test-only fixed native grid. Keep the capture
hook out of the shipped mod. Grand Eras was checked offline only.

## Industry policies on main

Henno agreed to give Guilds to Journeymen on both trees and move Cloth Halls
to Medieval Faires in the standard game. It stays at Estates in 6T. Market
Rights is at Medieval Faires or Merchant Leagues in 6T. Apprenticeship
worked as a policy prerequisite in the first test, but the final choice is
a civic. See [policy design](../design/gameplay/policies.md) and
[verification](../project/docs/integrations/csc-industry-policies.md).

The disposable DX11 sessions in Desktop/Codex/csc-economic-policies-20261230
used a temporary sibling mod ID. Session 2 crossed a turn, so the one-turn
autosave guard stopped. Moved the identified probe turn-two save aside
and restored all original files with the checked helper. Session 3 closed
normally. Test-only changes and game settings were retired.
