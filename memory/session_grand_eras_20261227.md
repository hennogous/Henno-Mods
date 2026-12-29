# Grand Eras compatibility · 27 December 2026

Henno approved the December mapping. See [the implementation and test record](../project/docs/research/mods/grand-eras-unlock-proposal.md). The October mapping is superseded. Only Bakers, Tailors and Apothecaries are active. Grand Eras v31 clears research descriptions at 15000. Keep the 6T special tree registrations and the five Service unlock names synchronized with their gameplay gates.

Two DX11 sessions closed normally. Both restored preferences and autosaves. The installed package differed from current main, so the existing installation was parked during both tests and returned intact afterward. The tested SDK build, FireTuner commands, responses and logs are under Desktop/Codex/CSC-GE-20261227. Use a fresh build of current main for future tests.

## 28 December follow-up

The vanilla Water Mill deletion also removed the Construction Eureka in CSC alone. The new NoGrandEras actions supply Ancient Walls for Construction and two completed Quarters for Engineering. Keep both actions gated. Grand Eras uses the original Engineering row as its source for Construction. Its 164 boost rows matched the 27 December snapshot.

Evidence lives under Desktop/Codex/CSC-Eurekas-20261228. Use grand for Grand Eras and final/base for CSC alone. The first baseline run exposed a popup source issue and a diagnostic called IsComplete on the district collection. The final run checked individual districts, notification source 0 and the localized stories. The only mod source change after the Grand Eras run was in the script excluded from that configuration.

## 29 December follow-up

Henno chose Monasticism for the Apothecary and Alchemy for the Alchemist in GE. Both still follow the Herbalist directly. The Armory stays at Requisitions, the Surgeon at Metal Casting and the Pharmacologist at Medicine. The installed patch passed replay on the GE snapshot. No new live game was launched.

The editable atlas is in project/tools/grand_eras_atlas. Reuse the screenshots with build.py and --from-atlas against ~/.codex/visualizations/2026/12/27/01a2b96e-758d-7d42-8fbd-c17076880ecb/Grand-Eras-Atlas.html. Keep index line IDs stable for the flow and related cards.
