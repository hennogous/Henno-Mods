# Where CSC work lives

Henno clarified this workflow on 30 December 2026. Working Files is the authoring
workspace he used before agents joined the project. Keep that continuity.

1. Use `Desktop/Codex` for work in progress. A trial can stay there while it is
   active, including time spent waiting for Henno's review. Give each run its
   own folder and direct generated output there.
2. On acceptance, promote the editable source and necessary inputs to the
   existing home in `Desktop/Working Files`. Keep related files together.
   Check for newer human edits first. Verify the copy and open it with the
   original staging path unavailable or check how its dependencies resolve.
   Preserve relative texture, library and rig links. Avoid absolute links to
   temporary output. Record the accepted path where the next person will look.
3. Use the Henno Mods Git repo for what the mod builds and ships, including
   the saved Asset Editor assembly. Maintain project tooling, design and
   documentation in their established repo locations. A change to a working
   master alone does not update the mod.

## Finishing work

Keep the useful decision, verification result and relevant source revision.
Retire temporary installs, old builds, staging trees, scratch renders and
superseded experiments. Rebuild from Git when needed. A historical report
path describes that run and does not promise that its working directory
still exists. Never infer that a unique editable file is backed up by Git.

Check active work, current tests, human saves and rollback needs before
cleanup. Preserve repositories, worktrees, configured tools and their
dependencies in place until deliberately migrated. On Shadow these include
Dev CE, Ghidra and its JDK, Lua test dependencies, the Firaxis reference
browser and its stage, and the extractor in `Quarters-lamps-41/cache` used
by the oil lantern build scripts. A dated directory can contain a live tool.

## 30 December 2026 cleanup

At CSC revision `ab9334e6`, retired 32.85 GiB of scratch files. Historical
December paths for art cooks, install backups, the Grand Eras and Eureka
builds, website previews and some captured frames no longer have complete
contents. Rebuild from the relevant revision. Do not use old trial install
or restore scripts. Some remaining trial folders contain only part of a run.

All ten Git checkouts and worktrees under Codex remained in place, along
with saves, active experiments, tool dependencies and unmatched editable
sources. The three oil lantern masters were already under
`3D Art/TAILORS/Props/Oil Lanterns`. The 2D handoff was already in
`2D Art/Quarters`, with the original pass preserved under
`Archive/Building art/Oil lanterns 2026-12-29` there.

The subsequent art pass moved the parked Stonecutter studies to
`3D Art/STONEMASONS/Stonecutter/Studies` and the independent Palace to
`3D Art/Standalone/Mariinskyi Palace` in Working Files. Keep the three
Stonecutter sibling folders together. The original concept, Pantry comparison
and height study share relative links. The first five sketches were retired.
The [study notes](../project/docs/research/art/pantry-stonecutter.md)
and [modelling guide](../project/tools/blender/csc_model/README.md#rebuild-on-shadow)
point to the retained files.

Of the 45 trial extractor caches with fingerprint `0ab235b609c5f21e`, 43
were retired. Preserve `Quarters-lamps-41/cache/extractor` for the three
lantern build scripts and `CSC-quarter-maps-20261227/cache/extractor` for
Consolidate.exe and OvenUV.exe. Both have the same libraries as the repo
at the time of this check. Keep the unique tools with their dependencies.
