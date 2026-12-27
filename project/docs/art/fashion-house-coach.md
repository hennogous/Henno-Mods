# Fashion House coach

## Revision 03 · 27 December 2026

Both coach meshes include the former 1.681271 placement multiplier.
Revision 03 was authored at **1.0**. Preserve the later **1.2** placements
saved in Asset Editor. The Service Café and Alchemist use the plain coach.
The Service Fashion House uses the loaded coach with the wardrobe at the
same terrain pivot. Keep each saved position and rotation. Never reapply
the former multiplier to these meshes.

The revised coach measures 46.37 × 25.12 × 28.65 native units including the
shafts and open door. The loaded height is 38.64. The Bakery cart measures
47.18 units long at its saved 1.11 scale, and the Workshop cart measures 43.
The shorter shafts leave more road visible. Broader timber spokes, brass hubs,
a flared waist, larger lamps and a clipped leather roof keep the profile legible.
Both front and rear wheels reach Z zero. The roof seats into the wardrobe skid.

The two editable models, relative textures, exports and review evidence are in
`Working Files/3D Art/Props/Tailors/Fashion Coach/revision-03`. Keep the old
sources for reconstruction. The original Pair-10 scenes, recipe and wardrobe
master predate the change. Use the revised meshes and saved ASTs for new work.

1. Run background Blender 5.1 with `-P project/tools/art/coach_revision.py -- <revision-02> <r047> <output>`.
   Use the immutable Shared 01 r047 directory and an empty output folder.
2. Run `python project/tools/art/coach_stage.py <output> <r047> <atlas-copy> <Pair-10>`.
   Use a new atlas path. This stages AO and the scaled wardrobe CN6.
3. Run the same Blender script with `-- finish <output> <Pair-10/Masters/CSC_TAILORS_Fashion_House_Wardrobe.blend>`.
   Validate both saved files with `csc_scene_validation.py`. Convert both
   CN6 files from the cn6libs directory with `CN6ToFGX.exe input.cn6 output.fgx 2`.
   The wardrobe retains its GEO, surface charts and texture bindings.
4. Verify native geometry and the common pivot, then cook CSC_Tilebases.
   The registered r048 coach AO source is in the original cell. The existing
   painted surface textures are unchanged. Repacking the shared library may
   regenerate lower DDS mips.

Exported coach 998 vertices and 904 triangles. Wardrobe 56 vertices and
34 triangles. Both native readbacks matched within 0.000004, with one Bone
binding per mesh. Windows and MacOS cooks and the Fashion House audit passed.
Blender self-checks with backface culling found only the intended skid contact.
The current base audits separately flag stale No_Delivery derivatives on Bakers
04–05 and Tailors 03–05. Live camera, slope and culling checks remain open.

## Revision 02 history

Delivered 13 October 2026 as standalone `CSC_TAILORS_Fashion_Coach` for Henno's
Fashion House alternate assembly. AE owns final placement, rotation and scale.
No existing building assembly was rewritten or given an automatic placement.

### Original source and geometry

- Editable master: `C:/Users/Shadow/Desktop/Working Files/3D Art/Props/Tailors/Fashion Coach/revision-02/CSC_TAILORS_Fashion_Coach.blend`.
- Reference: `Props/Tailors/_sources/fashion_coach.png` under Working Files/3D Art.
- 937 actual CN6/FGX vertices; 771 triangles; one `CSC_ALL_Props_01` material group.
- Editable source: 746 positions in 94 named components, with Review and Export scenes.
- Ground-centred support pivot `(0,0,0)`; shafts/front point along `+X`.
- Worked/Unworked visible; Construction/Pillaged/Unbuilt hidden; PERMANENT culling.
- AST, GEO, FGX, Tilebases XLP entry and AssetCloud dependency records installed.
- Revision 01 and revision 02 remain available as history.

The defining forms are the burgundy cabin, cambered leather roof, spoked wheels,
open door, interior cloth display, lanterns, driver's seat, shafts and supported
entry step. Fine ornament is painted. At Henno's request, revision 02 removes
the thin seat rails, door-frame rods and roof-edge strips: 52 fewer exported
vertices. Keep this division for future props even when the budget has spare room.

### Original shared atlas

Original release: `2026-10-13_Shared_01_r023`, in the canonical
`Working Files/3D Art/Textures/CSC_Props` library. Permanent runtime filenames
and material bindings are retained.

Four surface patches were introduced in r022: claret coach panel (slot 5), black
leather (6), curtained coach window (7), and antique brass (50). Previous occupied
surface rectangles remain unchanged. R023 changes only the coach AO relative to
r022 after the geometry simplification.

Coach self-AO occupies `[1280,896,1536,1024]` on Shared 01, inside the existing
Tailors Stage 4 reservation. Cycles 128-sample isolated self-AO was baked at
1024×512 and reduced to the 256×128 cell. No ground/building shadow is baked in.
Other shared AO pixels are preserved.

Henno's pre-existing live AO edits were reconciled into five registered source
cells before r022: Textile Bale, Folded Cloth Teal, Cloth Roll Canvas, Rope Coil
and Sail Drying Rack. Previous source cells were retained as BeforeHenno copies;
deterministic page rebuilding reproduces the edited production pixels.

The four new painted patches use built-in ImageGen. Its complete source image,
exact prompt and processing notes are retained under the release's
`atlas/sources/coach-paint-source.png` and `coach-paint-provenance.json`.
Normal patches are flat; gloss/metalness are semantic constant patches. Existing
cloth, timber and embroidery patches are reused. Geometry supplies the larger
relief. Portable source blends keep exact relative texture snapshots.

### Original verification and remaining review

The final saved-file authoring validator passes. Native FGX readback preserves
all 937 vertices and 771 triangles; maximum position/UV/normal attribute residual
is below 0.000005. DDS formats, mip counts and scalar-map pixels were checked;
R8 files use the established Firaxis-compatible headers. Release/Current and
installed geometry hashes match. AE subsequently re-imported all five updated
DDS maps, rewriting headers and lower mip levels. Every full-resolution pixel
remains identical to the verified staged output, and the live formats, mip counts
and canonical TEX paths pass validation. All 127 pre-existing ASTs were
preserved during installation.

Front/rear/side/top, clay and mapped-AO views were inspected. These are Blender
reviews, not calibrated game-camera or native rendering parity. AE appearance,
package cooking and in-game review remain unverified. An already-open AE may
retain its previous mapped DDS data until the asset/material is reloaded.

Review images, CN6, native readback, validation reports, raw bake and publication
backups: `C:/Users/Shadow/Desktop/Codex/Fashion-coach-20261013/`.

Production scripts live in `project/tools/art/`: `fashion_coach_atlas.py`,
`build_fashion_coach.py`, `finish_fashion_coach.py`, and
`publish_fashion_coach.py`. They capture this task's staged workflow and paths;
do not rerun the generator over a later Henno-edited master. Preserve immutable
release snapshots and check the live atlas before any subsequent publication.
