# Bakers’ Quarter schematic · 28 December 2026

Commit `49b04565` switched the player site to Astro on GitHub Pages.
Use Node 24, `npm --prefix docs/site ci` on first install, then
`npm --prefix docs/site run build` and `npm --prefix docs/site run preview`.
The Astro preview serves http://127.0.0.1:4381/Henno-Mods/.
Read docs/README.md. Older Quartz build notes and temporary preview scripts
are obsolete. The design Markdown remains in docs/content.

The Bakers article embeds `docs/site/assets/static/schematics/bakers/index.html`.
Match the frame in `docs/site/src/style.css` to the SVG
viewBox (2318 × 1725). Keep the original spacing and click-through rules.

Use the tracked files in `docs/site/assets/static/schematics/` as the source.
`drawing.js` and `diagram.css` are shared. `diagram.js` renders Bakers,
Tailors and Apothecaries from the local data in each index.html.
`framework.js` renders six Supply Chain Framework figures. Each figure
has its own folder to preserve published links.
The layouts follow the Astro theme. Keep building and district on separate
lines and use names alone in the detail subheadings.

On Shadow the December staging scripts and headless checks are in
`C:\Users\Shadow\Desktop\Codex\Quarter-schematics`.
The original Classic Bakers builder is superseded. The staging build
script expects a detached site checkout and can overwrite newer JS.
Review rule arrays against the current Markdown before reusing them.
Keep canonical source hashes and locked document hashes in sync.

Use the Zoo for Groundskeeper and the optional Conservatory for
Horticulturist. Henno prefers +(n/5) with ordinary parentheses.
Count full groups of five. Unrelated elements use 35% opacity.
Commit `9db02ce7` puts River and Water Mill at (447, 406) above
the upper-left corner on all three pages. Wind Mill stays at (635, 516).
Commit `1a31cc39` shows Urbanization once between Zoo and Ferris Wheel.
Keep the Conservatory at the bottom and all three services individually clickable.
Commit `e032efb2` puts all three Service rows inside their host boxes.
Each Service note belongs below the rules, above the navigation buttons,
and describes only the supplying building. Check light and dark dialogs,
including on the Framework page. Keep Extras last on folder and article pages.

Commit `ecff0235` preserves Markdown bullets in the popup rules. In the
Quarter data and framework-data.js a parent has text and children. Keep
the Water Mill introduction as a paragraph. Check the selected Service,
specialist and exchange indices in diagram.js when changing the lists.
The staging helper lists.py uses fixed Framework line ranges from this
revision. Check those ranges against the current Markdown before reuse.
Commit `10dc71a2` adds space after the actual Gold maintenance amount.

Commit `efcad2eb` adds three complementary Tailors’ pages under Extras.
The story, map and sales comparison live in `docs/site/src/tailors/` with
introductions under `docs/content/Extras/tailors-*.md`. The schematic
remains the complete reference. The map isolates adjacency and supply
with fixed tile choices. The chart compares single-customer yields and
keeps route bonuses separate. Recheck story, map and chart against any
future changes to the Tailors’ design text and the shared framework.

Henno clarified that a schematic alternative should show the entire
Quarter at a glance. Stories and single-mechanic explorations are secondary
links. Commit `4900fd39` adds three overview options in Extras, starting
at `Extras/tailors-atlas/`. The City atlas, Trade ledger and Building cards
use the Tailors’ schematic data for the detailed popups. Keep the compact
overview summaries in sync as rules change. The original schematic stays
on the Quarter page until a preferred replacement is chosen.

Commit `e7f063eb` adds `Extras/tailors-design/` with the Journal and
`?ui=civ6` presentations of one abstract schematic. Henno prefers an
abstract overview, building cards, a two-way ledger and stories for each
material-to-Service path. The current guide composes six Service endings
with Base and Specialty scenes. It also covers sales without Services.
Keep the reference tab sourced from the Quarter Markdown and run the
site build to check the schematic rules against all 49 current bullets.
The visual reference for Civ VI includes Reports, City Details, City
Panel, Government policy cards and Great People. New visuals are CSS.

Henno wants to simplify the Civ VI version, starting from the schematic
alone and adding interactions one at a time. Commit `608a18ca` adds the
static SVG at `Extras/tailors-schematic/` with the normal docs sidebar.
Use the 2318 × 1725 Tailors’ drawing for the current placement reference.
The older JPG has obsolete Chancery and Haute Couture content.

Commit `59807b3e` adds a second static treatment at
`Extras/tailors-civilopedia/`. The parchment page, illustrated strip
and burgundy sidebar are specific to that view. It shares the drawing
with the navy schematic and the build compares their labels, icons and
arrows. Keep both versions available for review.

Commit `4bd6e1e5` gives the Civilopedia schematic and map heading
their own dark palette via the site’s theme control. Preserve the light
paper version and the static layout. Check SVG marker heads and lines
together when changing the exchange colours.

Henno chose the Civilopedia version. Commit `88061c8c` adds transient
pointer hover to that view only, with no clicks, dialogs or pinned state.
The relationship rows in `schematic-hover.js` distinguish sales from
district adjacency, individual venue branches and specialist yields.
Keep the navy version static. Add further interactions only when requested.

Commit `3ab9ed74` adds ten building and wonder cards to the Tailors’
Civilopedia only. Use Source Serif 4 for CSC names (including Services)
and Source Sans 3 for existing game elements, including civics. The
Quarter background and rim now share the Quarter icon’s hover state.
The cards use the existing exchange data. Keep stories out of this
version until Henno requests them.

Commit `43958381` makes the right pane the Civilopedia page, with the
frame and paper on main and no decorative map. Side frames are transparent.
The river PNG is the unchanged RGBA tile at index 14 of CSC_BAKERS_256.dds.
The Standard and Mods rows and narrow-screen resource key use the same
Tailors material entries, with different icons for the two sources of Gold.

Commit `5429ec05` expands the Civilopedia cards.
The map is on dialog headings only. Match Henno's
Ikanda screenshot with a chart behind each portrait, cut-in stat frames
and rules above and below chapter headings. Full gameplay bullets come
from the design data. At build time `docs/site/src/tailors/pedia.mjs`
uses Node 24 SQLite in memory for the mod's English chapters. Include
`Civ Supply Chains/Text` in sparse docs checkouts alongside `docs`.
The shared Market chapter covers more than one Quarter. Stories remain
separate.

Commit `5165e4d6` follows Henno's Tailor screenshots. Keep vanilla unlocks
(Guilds, Divine Right). Estates and Patronage in the screenshots come from
6T. Keep Traits and Requirements in the sidebar with Local Supply. The
Transaction Ledger comes last after the chapters.

Commit `3b42eaa0` keeps that layout. Henno prefers the lighter Pedia-inspired
look, including the illustrated header, subtle paper grain and simpler menu.
Keep the actual Civilopedia_PortraitSquare map behind the icon with a
lightening filter on the background alone. The small Controls_Compass
footer and portrait map live in docs/site/src/tailors/ui.

Commit `f82029a7` updates the website prototype. Use the actual faded
Civilopedia_PageHeader inside a concave page frame, and the Quarter
lens's CSC_ServiceMedallion as a large marker left of each Service rule.
Keep the smaller sidebar frames seam-free. Cross-links between the ten
cards share a Back trail. Services comes between Description and Supply
Chains for suppliers and venues. The Market has no Tailors’ Service.

The in-game trial is local in the mod workspace and installed in My Games.
The existing CivilopediaPage_CSC_QuarterDistricts.lua now also selects
Pedia-only versions of Tailors building and customer descriptions.
Production tooltips retain every rule. Edit the localization Markdown and
regenerate the three SQL files. Run test_building_service_pedia.py with
Lupa. The pre-trial files are in Desktop/Codex/Quarter-schematics/
Pedia-before-services-20261229. Verify visually in a fresh game session.

Website commit b5651b71 adds the Tailors’ Quarter entry, accessible from
the seal, field or building links. The indented frame clips the paper.
Keep the map outside .card-scroll and restore that area's scroll on Back.
Henno prefers deeper plum for the schematic's Quarter and producer cards.
Use purple and pink from the Quarter seal for the hover palette. Yields
and Adjacencies start on for every visit. The latter controls district,
resource and river bonuses independently of building sales. Keep hover
relationships in sync with visibility in schematic-hover.js.

The local in-game Services trial uses a plain line break after the civic
and an empty line between the Fashion House's four descriptions. No ICON_BULLET.
The installed Tailors SQL matches the generated source. The website
keeps its medallions. The Lua and localization tests passed.

Website 44be922e mixes white into the existing purple fills, 30% on
producer cards and 16% (light) or 10% (dark) on the field.

29 Dec 2026 12:23:48 DX11 crash on exit. Firaxis 89DC80C71B3E7CCD16
and Steam dump show 0xc0000006 at CivilizationVI.exe+0x283160, parameters
8, 0x140283160, 0xc0000001. Steam PID 21720 exited with the same code.
Three DX11 dumps on 6, 18 and 24 Nov have the same exception, access type
and status at different addresses. No CSC Pedia Lua error in this log.
DX11 hash matches the recorded 26595377 build. No corresponding guest
storage event. Underlying cause unknown. Evidence in Desktop/Codex/
Quarter-schematics/exit-20261229-122348. No crash-related mod changes.

Website af0d3105 uses a 2156 × 145 generated map based on the 732 × 58
Civilopedia_PageHeader. The SDK original remains in src/tailors/ui. The
chapter wash and both rules share a mask to fade into the paper. Keep
materials earthy, district panels gray and embedded customers darker.
The gear lists Transactions, Adjacencies, Yields in that order. Hide
transaction hit targets and associated amounts with their arrows. Service
links still highlight their supplier, customer and civic independently.

Website 1310e3ef keeps the Quarter field from 44be922e. Its three building
mini cards now use medium plum, a finer pink rule and parchment medallions.

Website d428774b uses the same gray wash for adjacent wonders and
districts. The service name sits above its effects and recenters when
yields are hidden. The Civilopedia dialog caps at 936px wide and 94dvh
high, with a 260px sidebar and a 78% portrait icon.

Website 8b0d04e8 keeps the district entry's adjacency rules in Description.
The general placement and supply guidance follows as Hints. Historical
Context comes last. The Hints wording is site guidance, separate from
the mod's own district description.

29 December 2026. Website 6db8c5ca promotes the Civilopedia layout to
Design, Quarters and the five retained Extras. The three canonical Quarter
pages render shared Astro components in docs/site/src/tailors with
quarters.mjs, schematic.mjs, schematic-hover.js and pedia.mjs. The original
standalone HTML files still supply structured rules and icons. Keep their
rules aligned with the published Markdown. The Bakers’ mills share one stage
and have distinct cards. The Conservatory uses Leugi’s Garden artwork.
The six old Tailors experiment routes redirect to quarters/tailors/.
Follow the cloth, Plan a Quarter and Compare sales remain separate tools.
Test the 29 cards, mobile enlargement and all three layers on future updates.
Website f10892a7 centres the University on the Alchemist. Prefer a straight
transaction when a specialty producer has a single customer. Keep the
district adjacency pair centred on the district icon and name.

Website 27c293a7 (29 December 2026) centres horizontal building rows with
one 14-unit gap. Leave source codes off schematic icons. The Materials
Table in Extras renders the Markdown mappings with artwork, links codes
to the mod key and keeps animal markers. Website 0a117ab2 limits both
public tables to the three built Quarters. Full eight-Quarter Markdown
backups in docs/archive preserve both originals. Reconcile the different
Carpenters’ and Goldsmiths’ rows before publishing those Quarters.
The six Framework figures share framework.css and framework.js. Keep
Overview in the sticky title and tabs, including on narrow screens.

Website ac0fce92 moves Materials to Design after Social Classes and redirects
the old Quarter overview and Extras/materials there. The shared illustrated
rows come from docs/content/design/materials.md. The six Framework figures
highlight on hover and keyboard focus only. Keep Quarter cards interactive.
The brand uses the notification ring with a grey crate. The four text icons
are scalable SVGs. Match the main and heading paper, and crop the popup
map's rounded bottom edge at the horizontal rule. Website 95fdcb31 keeps
Industry and Corporation multipliers inside each Base or Specialty Materials
ledger row. Keep the column headings unshaded.

Website 3bbaab29. Quarter and building facts through maintenance sit in
Traits panels beside their rules. On narrow screens the facts come first.
Keep the schematic figure free of vertical overflow and allow horizontal
panning only for the enlarged mobile drawing. The viewport paper is a
separate layer under the sticky heading and scrollable article. Reveal
Framework frames after their diagrams have loaded. In both complete
Framework views the improvement shares its building's x coordinate and
the adjacent resource is on the outside, aligned with the Production arrow.

29 December 2026, public docs fa9abdb6. Framework stays a single Markdown
source for the exchange tests. Astro publishes its headings as eight child
pages followed by Social Classes. Old anchors and standalone bookmarks
forward to the chapters. Only the opening figure uses the short Specialists
box and River nearer the corner. Glossary is now first in Extras (b4eac545).
Quarter articles use quarter-article.mjs and the card Service renderer.
Keep trade before the unbulleted unlock and medallions. Show the Required
building with art, split the mills with “or”, and center partners separately.

29 December 2026, 2f0f239b. The three Quarter pages default to Schematic.
Full text starts with Materials, with card portraits above Traits. Building
fragments and body search hits reveal the text. Re-import both the embedded
PNGs and the portrait WebPs from the mod's 256px atlases for icon changes.
The Bakers Conservatory sits on a straight Café sales line. Urbanization
points up to the Zoo and Ferris Wheel pair, then separately down and left
to the Conservatory with Horticulturist on the civic arrow. City Lights
goes below the Bakery. No expand or new-tab controls on Framework diagrams.

The browser tab has a separate dark slate ring (aa505290). Keep the pale
header logo. Astro imports docs/site/src/favicon.svg and its 32px PNG
fallback through Favicon.astro to give revised artwork fresh URLs. Keep
both formats in sync. The 13 Design pages use the five Markdown files
docs/content/index.md and docs/content/design/{index,supply-chain-framework,
social-classes,materials}.md. Framework heading slugs are route keys.

29 December 2026. No mobile Enlarge schematic button on Quarter pages.
At 850px and below the map uses proportional crops, and the complete facts
group precedes the chapters and ledger. In Full text, quarter-article.mjs
splits the rendered article at 1-materials so Astro places Materials.astro
before the two improvement transactions. Keep the source tables where they
are in Quarter Markdown. The shared cost note in pedia.mjs appears in the
Quarter card and Full text Traits. See fea9d625 for the city-local
construction penalties and the two Design Markdown pages for the rationale.
In the Bakers schematic the Zoo and Ferris Wheel each sit above their
district and aligned adjacency pair. Below the divider, show the Service
name and benefits like the Tailors wonders.

The three Tailors tools (Follow the cloth, Plan a Quarter, Compare sales)
are intentionally unpublished as of b04ec998. Retain the Markdown and
interactive code. Only Glossary and Compatibility appear in Extras.

Use "about 30 more Production" per additional Quarter in the same city
on Standard speed in the player docs (8bdb7b42). The public explanation
is general by design. Current implementation covers the three active
Quarters, as documented in project_quarter_construction_cost.md.

Framework navigation (6154d3f2). Use the existing transactions URL for
Adjacencies & Transactions. Preserve old Gameplay design bookmarks.
Framework ### pages nest under the preceding ## page without a URL change.
Stages 2–4 are children of Quarters. Stage 5 is labelled Services on the
site, including the overview and annotated Framework diagrams.

The shared Full text portrait and Traits width is 240px in
building-cards.css. Keep both Bakers mill portraits together across
that span, even in the stacked mobile view. Pop-up sizing is independent.

The Framework overview and the annotated Services summary link to all
five stage pages. Keep the four individual stage diagrams hover-only.
The Market is shorter on both complete drawings. finish.mjs copies the
Astro tab icon links to redirects and standalone figures. Compatibility
uses the game manifest and active patches for Setup, Gameplay, UI and AI.
The three implemented industry names link from Overview to their Quarters.

29 December 2026. Sheep are opt-in for Tailors. The animal setting defaults
to off. CSC_A_RESOURCES supplies the gameplay tag and its text action runs
after CSC_TAILORS_TEXT to append Wool. Keep the optional flag in the Tailors
schematic data in sync with the italic material on both Markdown pages.
