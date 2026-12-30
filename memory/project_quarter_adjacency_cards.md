# Quarter adjacency cards, 30 December 2026

Henno requested one +100% adjacency policy for each implemented Quarter.
Henno approved Assize of Bread at Feudalism, Cloth Halls at Guilds (Estates
with Grand Eras) and Pharmacopoeias at The Enlightenment in both trees.
See the [design](../design/supply-chain-framework.md)
and [direct policy bindings](../project/docs/integrations/csc-adjacencies.md).

The Firaxis manifest test package in Desktop/Codex/csc-quarter-cards-20261230
uses ab9334e6 plus the working changes and existing installed cooked art.
Rebuild with project/tools/adjacencies/build_test_package.py using the
installed CSC path, SDK ModBuddy/Extensions/Application/Civ6.Tasks.dll,
Framework/v4.0.30319/MSBuild.exe and a fresh output directory.
The read-only database clone covered 16 sources and 82 direct steps with
City Lights. Both unlock sets passed the Grand Eras replay and the refreshed
package includes the conditional override. Policy returns, BRS/EPC estimates, local Mills and lens checks
passed offline. No install or live game change. Check slot/removal in game
with a working Mill and Town Charters alongside Assize of Bread.
