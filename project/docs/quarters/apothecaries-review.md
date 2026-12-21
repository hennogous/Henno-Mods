# Apothecaries gameplay and presentation review

12 December 2026 · Gathering Storm on Windows · Ready for review

## Contract boundaries

The [design](../../specs/apothecaries/design.yaml) transcribes the working Quarter page. The [implementation contract](../../specs/apothecaries/implementation.yaml) uses the production Tailors layout. The [control file](../../specs/apothecaries/control.yaml) records phase readiness separately from acceptance.

- Seven Base and four Specialty resources remain unconditional. Honey follows the animal option. Optional packs keep their own activation criteria. Oceans Kelp uses a feature match alongside the ordinary resource tag.
- The shared processors compile the exchanges. Each supplied producer sends Science and an Amenity to the route origin. Production and optional Gold return to the destination Quarter. The route origin must lack the Quarter.
- The Surgeon treats damaged units belonging to the owner of the Encampment on plots assigned to that city. Each active supplier adds 10 HP at the start of the owner's turn. Healing cannot exceed damage. A persistent turn marker prevents double application.
- The lens uses Q+3, blue Quarter shading and Science input arrows. The standard 4×4 atlas uses 0–2 for the remastered Quarter, fog and gray variants, 4 for the [Herbalist](../art/2d/building-icons.md) and 8–10 for the Incense Bearer, Surgeon and Pharmacologist. Slots 5 and 6 are reserved for the Apothecary and Alchemist, which still use native icons.
- The editable source on Shadow is `Desktop/Working Files/2D Art/Quarters/Apothecaries/CSC_APOTHECARIES_Icons.xcf`. Export with the Civ VI atlas plug-in, copy the eight DDS files to Textures and cook `XLPs/CSC_Icons.xlp`. The Service pictograms use the Bakers scale of 179 pixels on a 256-pixel cell. The smoke and medical cross are secondary shapes at 80% opacity.

## FireTuner observations

Three disposable games used the existing mod selection with Monopolies and Corporations, Gold, City Lights, Resourceful 2 and other enabled mods. Settlers founded cities through the native operation. The placement checks used existing terrain, features and resources. Tests granted unlocks and constructed fixtures on validated plots.

| Check | Observation |
| --- | --- |
| Tea Plantation, Shrine and Armory | Herbalist Science rose from 0 to 1. Mysticism and Gunpowder established both Services. Removing and restoring the Plantation changed the healing property from 10 to 0 and back to 10. The buildings persisted. |
| Owner turn | Warrior damage went from 65 to 55 on turn 2. On turn 3 without supply, normal recovery continued and the Surgeon marker stayed at turn 2. |
| Gold Mine and University | Alchemist Science rose from 1 to 2. Chemistry and Specialty supply alone left the Pharmacologist absent. |
| Iron Mine, Mushroom Camp and University | With Chemistry and both inputs, the Pharmacologist appeared. Removing Iron kept the Service building and cleared the active property, binary art mirror and supply flag. Restoring Iron reactivated them. |
| Domestic trade | One actual route from a city lacking the Quarter activated both import counters. Losing Iron changed only the Alchemist counter from 1 to 0. |
| UI and icons | All six atlas identifiers resolved at all eight sizes. The lens returned the Quarter, Campus, Base and Specialty plots. Improving both materials changed the flow count from 1 to 3 and marker count from 0 to 1. The updated tooltip showed the Pharmacologist and omitted the internal placement score. |
| Compatibility | The live database returned Science to Rural Community and Urban Borough districts. Both producers and the Herbalist appeared in the shared flow registry. AI decision behavior was outside this pass. |

No Lua runtime errors appeared in the final game. Startup logs included duplicate game localization and GameEffects entries, absent optional DevCE gate tables, and repeated MCUIS registration warnings across Quarters including these Services. The gameplay and lens checks above completed. All 145 captured mod and auto-start entries matched after testing. The Windows icon package was cooked separately. Other cooked assets were reused.

## Foreign lens and Civilopedia follow-up, 13 December 2026

On turn 250 the viewer owned none of the relevant Malinalco plots. The old
lens classified the tiles but omitted all three links. With the new reader,
FireTuner returned Honey 1541 → Quarter 1466 and Quarter 1466 → Encampments
1392 and 1540. Each Encampment had a live Surgeon effect and a separate pin.
Focusing either pin included the Honey feeder. The automated test in
`project/tests/qa/apothecaries_lens.lua` checks the native wave arguments,
pin publication, ownership, visibility, overlapping IDs and inactive effects.

The Civilopedia generator removes Markdown list markers. Each material line
now carries its own game bullet. The shared validator checks the generated
chapter after conditional text actions, including Honey and optional packs.

## Historical Context sources

The seven English pages use twelve numbered paragraphs. The Quarter overview connects aromatic trade with religious, military and scholarly demand. The Metropolitan Museum's [survey of southwestern Arabian trade](https://resources.metmuseum.org/resources/metpublications/pdf/The_World_between_Empires_Art_and_Identity_in_the_Ancient_Middle_East.pdf#page=49) covers the movement and ritual use of frankincense.

| Page | Historical reference |
| --- | --- |
| Herbalist | The [University of Padua](https://www.unipd.it/orto-dei-semplici) explains how identifying medicinal plants shaped its teaching garden. |
| Apothecary | The Met's [Preparing Medicine from Honey](https://www.metmuseum.org/art/collection/search/451400) shows a customer watching a preparation in a manuscript dated 1224. The [Society of Apothecaries timeline](https://www.apothecaries.org/timeline/) records the London charter, laboratory and naval supply company. |
| Alchemist | The [Science History Institute](https://www.sciencehistory.org/education/scientific-biographies/elisabeth-bakker/) describes household distillation. [Oxford's History of Science Museum](https://hsm.ox.ac.uk/history-museum) documents the 1683 Ashmolean laboratory and teaching rooms. |
| Incense Bearer | The Met's [Egyptian censer](https://www.metmuseum.org/art/collection/search/546100) illustrates the ritual gesture and shape of the implement. |
| Surgeon | The [Mary Rose Museum](https://maryrose.org/meet-the-crew/the-surgeon/) identifies the contents of the surgeon's chest. |
| Pharmacologist | The [University of Tartu's history of chemistry](https://chem.ut.ee/sites/default/files/2022-01/history_of_chemistry_1802-1919.pdf#page=6) covers Buchheim's laboratory and the development of experimental pharmacology. |

## Recheck

Run from the repository root with PyYAML, jsonschema, Pillow and Lupa installed. Set `CSC_GAMEPLAY_DATABASE` to an offline Gathering Storm gameplay snapshot or use the local debug database after exiting the game.

```powershell
py -3 project/tools/quarter_contracts/validate_phase.py apothecaries localization_and_integration --handoff
py -3 project/tools/quarter_contracts/validate_phase.py tailors stage4 --handoff
py -3 -m unittest discover -s project/tools/quarter_contracts/tests
py -3 project/tools/lenses/test_quarter_lenses.py
py -3 project/tools/localization/loc_md_to_sql.py --check
py -3 project/tools/modbuddy/civ6proj_actions.py check
```

The phase checks cover the four Gold and Monopolies combinations offline. Remaining live checks include individual pack combinations, Industry and Corporation scaling, save/reload, stacking from multiple suppliers, multiplayer and visual inspection of placement, popups and notifications. The FireTuner checks inspect model state and UI outputs. They do not establish pixel-level rendering or final player acceptance.
