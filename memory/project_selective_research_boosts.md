# Selective research boosts, 30 December 2026

Henno chose five [standard-tree replacements](../design/supply-chain-framework.md#stage-5-services) for the three playable Quarters. Keep this selective as the roster grows to eight. A supply chain should illustrate a significant cultural or technological development more clearly than the original objective. Preserve the variety of play encouraged by vanilla boosts, including military objectives that tempt a peaceful player to try something different. There is no quota per Quarter or automatic boost per Service. Avoid turning the trees into repeated adjacency tasks or making Quarter investment feel compulsory.

Guilds rewards diversity across the empire. The other four reward economic links that can exist before a profession opens. The separate Grand Eras selection below shares three of the five.

## In-game review

Use the review branch package with existing cooked art in a fresh DX11 Gathering Storm game without Grand Eras. Verify the five short objectives in the trees, the corresponding story in each popup and the native research progress before and after the trigger.

1. Six Farms alone should leave Feudalism open. Finish a Granary next to a supplied Water Mill or Wind Mill. Verify that Feudalism gets its boost and that the Storekeeper waits for the civic.
2. Try two supplied Mills in separate cities. Guilds should wait for a different trade. Interrupt milling, supply a Herbalist, then restore milling. Check that Guilds triggers once without needing a Shrine. Repeat with a Textile Workshop in place of one of the trades.
3. Give a Textile Workshop its last input beside a Lighthouse. Check Naval Tradition. Also test a customer in another city of the same player.
4. Put a Fashion House beside an Amphitheater and an Alchemist beside a University. With only Base Materials neither should qualify. Add the right improved Specialty Material to each and check Opera and Ballet and Chemistry independently.
5. Check purchase, repair, the next turn and save/reload for missed or duplicate awards. The Grand Eras checklist below supersedes the earlier expectation that both actions would be absent. Do not mix the review installation with other worktrees during the check.

## Live results at cb784aab, 30 December 2026

DX11 Gathering Storm, only CSC plus official content, Tiny Continents, game seed 18122601 and map seed 18122602. FireTuner established controlled positions on turn 1 and granted prerequisite research. Brazil started at zero on all five targets. No boosts were manually granted. Both tree contexts returned the expected objectives and 40% rows. Each award produced one native notification with source 0 and its own localized story.

| Target | Control and final change | Observed progress / displayed cost |
|---|---|---|
| Feudalism | Six Farms gave no boost. Added a Granary next to Recife's supplied Wind Mill. | 143 / 360 |
| Guilds | Two Wind Mills failed. Pillaged both suppliers, supplied a Herbalist in São Paulo, then repaired Recife's Rice Farm. | 200 / 504 |
| Naval Tradition | Lighthouse and Textile Workshop waited for Salvador's Cotton Plantation. | 104 / 264 |
| Opera and Ballet | That Cotton left the Fashion House and Amphitheater short of specialty supply. Added Dyes. | 382 / 960 |
| Chemistry | Alchemist and University failed with Incense alone and with Copper alone. Repairing Incense completed the pair. | 655 / 1644 |

Pillaging and restoring the inputs gave no duplicate awards. All four related Service source properties stayed at zero until research completion, then became one. Reloading the earlier turn-1 save restored the five exact progress amounts and boost flags, with all targets still unresearched. After reload, Byzantine Nicaea's supplied Textile Workshop earned Naval Tradition when Constantinople completed an adjacent Lighthouse. Adding a working Wind Mill in Nicaea earned Guilds there too.

The reload also logged a separate startup error in unchanged code. CSC_AI_Lite.lua:5753 called advance → singlePlayer → CSC_AdjacencyUI.lua:11, which indexed a nil GameConfiguration. The boost listener still awarded both Byzantine Inspirations. Investigate separately. No visual layout, purchase, next-turn, multiplayer or Grand Eras checks in this run.

Local test evidence is in Desktop/Codex/CSC-Selective-Boosts-20261230/live. The initial GameCore progress probe used a UI-only getter. The corrected checks read cultural progress in PlotInfo. See results.json, a31–a34, afterReload, crossResult, sameResult and reload-Lua.log.

The second return to menu timed out after the reload. The process remained unresponsive and was stopped after checking its recorded identity. Cause unknown. The original 907 package files and 22 autosave files matched their hashes after restoration. A fresh DX11 menu restored all 144 mod entries and auto-start, then exited with code 0. See restore/session-closed.json. The manual fixture save is in the test evidence folder.

## Grand Eras selection

Use a fresh Gathering Storm game with 6T Core and CSC. The [seven objectives](../design/Extras/compatibility.md) leave Naval Tradition, Chemistry, Physics, Construction and Engineering to 6T. Check two Textile Workshops for Spinning Wheel, the three shared Inspirations, and improved Base and Specialty Materials by the same Herbalist before Alchemy. Test each input independently.

Use actual active routes for the final two. One importing city buying from both Bakery and Café must leave both objectives open. A second eligible city sending a Trader to the same supplier earns the supplier Refrigeration. A second chain reaching either buyer earns that buyer Consumerism. Check notification source, progress, repeating scans and ownership. Only accepted route snapshots can grant these boosts.
