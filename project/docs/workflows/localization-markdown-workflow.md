# Localization Markdown Workflow

> **Documentation audit — 2026-09-12: Current.** Source folder, loc_md_to_sql.py and Markdown-to-SQL ownership match the repository. This audit checked the local workflow, not a new localization build or in-game rendering.
> Classification: Tool workflow. See the [full audit](../DOCUMENT-AUDIT.md).

Long Civ VI localization strings can be authored in Markdown and generated into SQL with `project/tools/localization/loc_md_to_sql.py`.

The generated SQL is still normal Civ VI `UpdateText` SQL. Inline icons such as `[ICON_Food]`, localization references such as `{LOC_BUILDING_CSC_BAKERS_STAGE_2_SERVICE_NAME}`, and positional placeholders such as `{1_num : plural 1?Hub; other?Hubs;}` are preserved literally.

## Commands

Generate all sources under `project/localization/`:

```powershell
py -3 project\tools\localization\loc_md_to_sql.py
```

Check whether generated files are current:

```powershell
py -3 project\tools\localization\loc_md_to_sql.py --check
```

Preview one source without writing:

```powershell
py -3 project\tools\localization\loc_md_to_sql.py project\localization\examples\CSC_MC_MODE_TEXT.md --stdout
```

## Source Format

Each Markdown file has top-level metadata:

```markdown
# File Title
output: Civ Supply Chains/Text/CSC_MC_MODE_TEXT.sql
language: en_US
```

Each `##` heading is one localization entry. A heading that starts with `LOC_` is used as the tag unless `tag:` or `tags:` is supplied.

```markdown
## LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION
mode: update

- First effect line with [ICON_Food] and {LOC_SOMETHING}.
- Second effect line.

Paragraph after a blank line.
```

Generation rules:

- `mode: upsert` emits `INSERT OR REPLACE INTO LocalizedText`; this is the default.
- `mode: update` emits `UPDATE LocalizedText`.
- `mode: raw` passes a fenced SQL block through unchanged; use it for dynamic SQL, pedia table setup, or legacy statements that are not plain localization rows.
- `tags: A, B` emits one update with `WHERE Tag IN ('A', 'B')`.
- `where:` can be used for a custom `WHERE` clause when tag matching is not enough.
- `text-prefix:` and `text-suffix:` can preserve intentional leading/trailing tokens such as `[NEWLINE][NEWLINE]`.
- Consecutive Markdown bullet items become single `[NEWLINE]`-separated lines.
- Blank lines between blocks become `[NEWLINE][NEWLINE]`.
- Wrapped prose lines inside a paragraph are joined with spaces.
- A line ending in `\` forces a single `[NEWLINE]`.
- SQL single quotes are escaped automatically, so write normal text like `Bakers' Quarter`.

Raw SQL entries look like this:

````markdown
## Dynamic resource pedia rows
mode: raw

```sql
INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text)
SELECT 'en_US', 'LOC_EXAMPLE', SomeGeneratedText
FROM SomeConfigTable;
```
````

## Migration Pattern

For existing loaded files, migrate one file at a time:

1. Create a matching source under `project/localization/`.
2. Set `output:` to the real loaded SQL path, for example `Civ Supply Chains/Text/CSC_MC_MODE_TEXT.sql`.
3. Run the generator.
4. Review the SQL diff. It should only change formatting and quote escaping unless the source text changed.
5. Run `py -3 project\tools\localization\loc_md_to_sql.py --check` before committing generated SQL.

The example at `project/localization/examples/CSC_MC_MODE_TEXT.md` writes only to `project/localization/examples/generated/` and is not loaded by ModBuddy.

## Building stats supplied by the engine

Follow the [shared sentence patterns](../../specs/reference/bakers-localization-patterns.yaml).
Civ VI displays each building's Citizen slots, specialist yields and intrinsic Amenities.
Omit those lines from the building description. Keep the trade origin Amenity explicit.

Use the English gameplay bullets from each page in `design/quarters/`.
Keep their wording, punctuation and order. The generator converts Markdown
bullets into game lines. Use the matching Civ VI icons and Service name tags.

1. Start each exchange with what the page subject receives, followed by
   what it provides in return. The Herbalist receives Science from an
   improvement. The improvement receives Production and Gold from the Herbalist.
   Put Industry and Corporation totals immediately after that exchange.
2. On each customer page, reverse the seller's perspective and use the
   customer's population for both sides. Show only that customer's Service.
   The Temple and its replacements get the Sacristan. The Market does not.
3. Put trade last. Give the building's Production and Gold first, then the
   origin yield and Amenity, local supply condition and origin restriction.
   Explain the material requirements in the general Supply Chains Civilopedia.
4. Append the two City Lights lines when active. Only include the Garden and
   Conservatory when their compatibility patch is active.

### Civilopedia sections for producers and customers

Keep the full rule in the normal production, purchase and map tooltips.
The Civilopedia splits that same text across the native Building layout,
including pages in the Wonders section.

| Section | Contents |
| --- | --- |
| Description | Retain transactions and ordinary effects. Use the customer’s perspective on its page. Preserve existing text from the game and other mods. |
| Services | State the unlock and the rule for each host. Group all active venues on the producer page. Each host shows only its own profession, rewards and applicable slot. |
| Supply Chains | Write one narrative about the role of the producer or venue. Keep the numerical exchange and establishment rule in the two sections above. |
| Historical Context | Keep the producer’s original history. Standalone profession pages retain their own Supply Chains narrative and history. |

Register the producer and its hosts in `project/localization/CSC_ServicePedia_TEXT.md`.
The late text action builds the `_PEDIA` variants after ordinary overrides,
including bare and appended effects. The Civilopedia hook reads these only
when the page has a Services chapter. A replacement shares the exchange and
names its own venue in the rule. Use the common `LOC_PEDIA_PAGE_BUILDING_`
prefix for Services on buildings and Wonders.

The Market and Sukiennice share their narrative and combined Description in
`project/localization/CSC_QUARTERS_TEXT.md`. Extend `LOC_CSC_MARKET_EXCHANGES_PEDIA`
with each seller’s receipt and state the common payment once. Keep the
Innkeeper in Services. Leave individual seller effects in the normal tooltips.

Run `python project/tools/quarter_contracts/validate_localization_patterns.py`
after generating SQL. It compares all ten producers and three districts with
the public pages across the eight combinations of these three options.
It also checks the shared Market entry against the registered Market sales.
For each external customer, include both the Supply Chains title and first
paragraph under its Civilopedia section. Wonders use `LOC_PEDIA_WONDERS_PAGE_`
even though they share the Building layout. Keep the linked Service's own
page under `LOC_PEDIA_BUILDINGS_PAGE_`. When a new base customer has unique
replacements, include them in `REPLACEMENTS` in `quarter_checks/design_text.py`.
Maintain `BUILDINGS` for producers and `CUSTOMERS` for Service hosts. Run
`python -m unittest discover -s project/tools/quarter_contracts/tests -p test_building_service_pedia.py`
to check chapter order, the split under 6T and optional variants, and the Lua hook.

### Improvement pages

Improvements supplying Bakers', Tailors' or Apothecaries' materials share
one short passage in `CSC_QUARTERS_TEXT.md`. This list is deliberately limited
to these three Quarters, even when other Quarters register transactions.
`CSC_QUARTERS_PEDIA.md` assigns it through the game's chapter headers and
paragraphs after `CSC_MaterialTransactions` registers the active suppliers.
Keep that load order so late resource mappings are included. No separate
text entry is needed for each resource, improvement or Quarter.

This rule applies independently to every variant: base, M&C, compatibility and
combined overrides, including suffixed description tags and example sources.
Full-text replacements must preserve the omission. Service grants in another
district, Service descriptions, notification fragments, explanatory Civilopedia
prose and cross-city transaction effects still state their relevant information.

`loc_md_to_sql.py` checks ordinary entries, grouped tags, explicit `WHERE` targets
and raw SQL literal patches before generation, including in `--check` mode. The
pattern validator uses the same rule, checks catalog templates and rendered
patterns, and audits `project/localization/` recursively. Raw SQL comments and
`INSTR`/`REPLACE` search arguments are not display text. Computed SQL remains
subject to effective-text checks after the applicable actions execute.

The 20 October 2026 audit found one active omission regression: the Café's
`ModSupport_LGD_MC_MODE_TEXT` override, used with both M&C and Leugi's Garden.
It replaced the complete Garden description at load order 3001, after the
already-clean ordinary M&C text at 3000. The redundant Citizen-slot/specialist
line was also present in two non-loaded example entries. All three source lines
and their generated SQL were corrected. Base Bakers descriptions, the ordinary
Garden and M&C variants, and Tailors base/M&C descriptions already omitted the
owning-building stats.

`project/tools/quarter_contracts/tests/test_building_description_variants.py`
executes the generated Bakers text actions in manifest load order with M&C and
Garden independently on/off. It checks each selected Café description, retains
population/Service text, and proves that restoring the screenshot's line fails
generation. This is an automated localization check; an in-game visual review
still follows a ModBuddy rebuild and game reload.


## Relationship icons and MCUIS service labels

Henno's 15 October 2026 correction applies across Quarters and compatibility text:
every visible reference to Base Materials, Specialty Materials, Sales Districts
or Goods Providers carries its matching category icon immediately before the
term. This includes singular/plural and lowercase references, reverse resource-role
labels, descriptions, narrative prose and lens labels. Native Civilopedia chapter
headings stay plain and must never contain texticons. Shared-noun references use both icons, for example
`[ICON_CSC_BASE] Base and [ICON_CSC_SPEC] Specialty Materials`.
Resource role labels inside chapter body text keep their category icons; they
are not native chapter headings.

MCUIS effect labels use the canonical service name without a host suffix:
Ballet Dancer, Musical Actor and Opera Singer. Notification labels follow the
same rule. The separate Preview Supply Chain line still identifies the customer
Wonder, and service descriptions/Civilopedia prose may explain the location.
Venue-specific ability keys, icons and service objects remain distinct.

`loc_md_to_sql.py` rejects missing/wrong category icons and venue-qualified MCUIS
service labels before writing generated text. Raw SQL display literals are also
checked; SQL comments and INSTR search needles are not display text. The shared
localization pattern catalog records both rules, and Tailors phase assertions
verify decorated resource groups, plain chapter headings and generated MCUIS label prefixes.
Regression coverage lives in `test_localization_editorial_rules.py`; the tests
also exercise comments/search predicates, raw display strings, shared material
nouns and all three Wonder service notification families.
