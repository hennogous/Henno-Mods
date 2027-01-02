# Quarter contract workflow

Updated 17 November 2026: shared economic compilation, seven-section SQL and
consolidated actions are the current implementation baseline.

This workflow turns a Quarter design into gameplay without allowing the
implementation to drift toward a generic interpretation. Tailors is the first
clean implementation under it. Once Tailors is accepted, its implementation can
replace Bakers as the normal structural reference while Bakers remains a source
for mechanics Tailors does not exercise.

## The three Tailors contracts

`project/specs/tailors/design.yaml` is a literal machine transcription of the
canonical public design. It records intended values and relationships but makes
no engine decisions.

`project/specs/tailors/implementation.yaml` binds every design statement to:

- one or more classified reference patterns;
- the files that will implement it;
- exact static assertions;
- user-owned, later in-game acceptance scenarios;
- required localization structures;
- unresolved engine decisions that must not be guessed.

`project/specs/tailors/control.yaml` locks the hashes of the canonical and Bakers
references, records an exact design-subtree hash for each approved phase, gates
implementation and handoff states, and records exceptions.

The design source lock uses the normalized rules from the materials table
onwards, including all sub-bullets and the Mill placement paragraph. See the
[editing guide](../../../docs/README.md). Introduction and formatting edits
can be reviewed independently of gameplay. All other reference locks retain
their file hashes. The per-phase approvals still cover the exact YAML subtrees.

The result has one source for intent, one source for implementation obligations,
and one source for change control. Traceability is embedded in each requirement
instead of being copied into a separate matrix.

## Is this TDD?

The contract stage is acceptance-test-driven development: expected behavior,
static assertions, runtime scenarios, localization obligations, and code style
are written before gameplay code. Each implementation phase becomes conventional
TDD when its validators are first run against the absent/incomplete output, fail
for the expected reasons, and are then made to pass by the smallest compliant
implementation.

The contracts alone are not a substitute for TDD. Agent implementation handoff
requires the contract, SQL, text, style, and other automated checks to pass. The
listed `runtime_scenarios` are acceptance-test specifications for the user to run
later; they do not require the implementation agent to launch Civ VI or block the
current handoff. Final gameplay acceptance still requires the user to pass those
scenarios.

## Authority and conflict handling

1. The canonical Quarter design decides intended behavior.
2. Its approved design contract is the exact machine-readable transcription.
3. Applicable reusable Bakers patterns decide implementation structure and text
   form.
4. Bakers-only behavior is forbidden unless the Quarter design independently
   requires it.
5. A real conflict is recorded in `control.yaml`; it is never silently resolved.

“Applicable” is therefore a reviewed classification, not an invitation to copy
the whole Bakers file.

## Tailors restart sequence

The clean baseline intentionally contains no Tailors gameplay SQL, gameplay
localization, action wiring, adjacency processor entries, or art-property
scaffolding. The public Tailors design and existing art are preserved. Existing
optional-mod resource mappings are also preserved and validated as inputs:

- Hemp from Cannabis & Hemp;
- Llamas from Latin American Resources;
- Bamboo and Gold from Resourceful 2;
- Cashmere from Resourceful 2 Assets;
- Gold from Sukritact's Resources.

Implementation proceeds phase by phase:

1. `foundation`
2. `materials_and_stage2`
3. `stage3`
4. `stage4`
5. `compatibility`
6. `localization_and_integration`
7. `art_integration` (deliberately deferred)

Each phase is reviewed before its gate becomes `approved`. Only then are its
outputs written. An approved phase moves through `implementing`,
`ready_for_review`, and finally `accepted`; those states are never inferred.
The implementation agent may use `ready_for_review` only after the phase
validator passes. The user later closes gameplay acceptance by running the
listed FireTuner or in-game scenarios and explicitly accepting the phase.

## How to use it

First validate the proposed contracts:

```powershell
py -3 project/tools/quarter_contracts/validate_quarter.py tailors
```

The same command automatically applies the Bakers-derived SQL style profile to
each Tailors gameplay SQL file as soon as that output exists.

The user's approval surface is `project/specs/tailors/design.yaml`, reviewed one
phase-sized subtree at a time. The implementation agent derives and maintains
the pattern catalogs, implementation manifest, assertions, and control record.
An approved phase stores a canonical hash of only its referenced design
subtrees, so edits to later unapproved stages do not invalidate it. Resolve each
`open_engine_decisions` entry before approving its named phase and record settled
choices in `resolved_engine_decisions` so later agents do not reopen them.

When a phase is approved, implement only the requirements listed under that
phase. First run the phase validator to establish the expected red state:

```powershell
py -3 project/tools/quarter_contracts/validate_phase.py tailors foundation
```

Replace that phase's red semantic sentinel in
`project/tools/quarter_contracts/quarter_checks/tailors_assertions.py` with
executable checks derived from every static assertion, then implement until the
same command passes. Before handoff, move the gate to `ready_for_review` and run:

```powershell
py -3 project/tools/quarter_contracts/validate_phase.py tailors foundation --handoff
```

The phase validator checks cumulative output completeness, strict SQL structure
and complete statement boundaries, executable semantic assertions, exact
localization generation, and ModBuddy Content/action/load-order/criteria wiring.
Later phases extend the same files while retaining all earlier checks.

## Promoting Tailors to the reference

After Tailors passes all non-art runtime scenarios:

1. classify which Tailors structures are genuinely universal;
2. replace Bakers anchors with Tailors anchors where Tailors is cleaner;
3. retain specialized Bakers catalog entries for mechanics Tailors lacks;
4. generate the next Quarter contract from the catalogs, never by cloning SQL;
5. continue parameterizing only behavior proven by at least one completed
   implementation.

This makes later Quarters faster without treating an accidental implementation
detail as a permanent template rule.

## Implementing against the current shared economy

Before adding a Quarter, read its implementation contract together with
`project/specs/reference/csc-shared-sql.yaml` and the current Bakers/Tailors core
files. Register the shared contract in `shared_sql_contract`. It defines the
common SQL inputs; those inputs are reused, rather than generated per Quarter.

1. Establish the seven numbered sections from the SQL style catalog.
2. Register Types, resource/district tags, improvement hosts and the Quarter.
3. Put buildings, Services and ordinary economic terms in section 5. Author
   building/material transaction identities and directional payout legs there;
   Gold companions add legs to those identities and M&C adds conditional deltas.
4. Bind native identities in section 6. Keep explicit Service gates, amount
   consumers and dependent temporary generators there. Let the common compiler
   generate ordinary effects and partner/Wonder registries.
5. Put descriptions, notification observations, previews and art in section 7.
   Follow the [Civilopedia section rules](../workflows/localization-markdown-workflow.md#civilopedia-sections-for-producers-and-customers).
   Register each producer and Service host, including replacements and Wonders.
   Check the complete tooltip and the separate Description, Services and
   Supply Chains sections after conditional text actions run.
6. Wire each output once with its intended criteria and load phase. Compatible
   declarative files can share an action; UI/gameplay contexts remain individual.
7. Run the focused SQL architecture check, then the contract/phase checks and
   the affected gameplay regressions. Resolve any design/hash drift explicitly.

The shared population scanner reads canonical building transactions. Stage 3
uses the current 256-scaled Q8 aggregate rate (15 bits, capped at 32767); the
calibrated 0.101 input represents the designed 0.1 rate under that encoding.
Stage 4 retains whole per-customer population steps. These implementation units
are checked against the existing gameplay, rather than inferred from old files.

### Governor promotions in a new Quarter

Use the five phase requirements in the Tailors or Apothecaries
`implementation.yaml` and the four `GP.GOVERNOR.*` patterns in
[bakers-gameplay-patterns.yaml](../../specs/reference/bakers-gameplay-patterns.yaml).
Declare the two Stage 3 reward attachment IDs and the player-facing specialty
goods name under `mechanism_bindings.governor_promotions`. Reuse the shared
actions for the policy SQL, text, art refresh and lens. The new Quarter owns
its declarations and the following checks.

| Phase | Quarter work | In-game check |
| --- | --- | --- |
| Materials and Stage 2 | For Liang, register every alternative as a flow producer, bind the Base purchase and both improvement returns, and preserve the ordinary input yield. | Check both ends of a two-tile purchase, including Gold on and off. Remove the adjacent input. Local supply must clear. |
| Stage 3 | For Magnus, add the Stage 2 channel and payout bindings alongside the ordinary Stage 3 route. The compiler reads the main yield from `INPUT_ORDINARY` and the Base gate from the Stage 3 supply modifier. Include the Wholesale Trade line on every Stage 2 alternative. | Check the preview and paid amounts before and after establishment. Verify the origin exclusion and absence of an Amenity. |
| Stage 3 | For Reyna, include all population sales and add one `CSC_RegionalRoots` row in `CSC_IndustryPolicyEffects.sql` for the Service benefit and Great Person points. Preserve the adjacent grant and single slot. Use the standard Stage 3 host name and customer requirement ID. | Place a supplied seller two tiles from the customer. Add and remove an adjacent supplied seller. Only the middle state earns both stacks. Check Service focus, ledger and ordinary raised sale throughout. |
| Stage 4 | Repeat Liang’s purchase checks with Specialty Materials. For Pingala, register the Stage 4 route and add `LOC_CSC_EXHIBIT_<KEY>` in `project/localization/CSC_ALL_TEXT.md`. Regenerate SQL. | Local production and duplicate imports together represent one good worth +5 Tourism. Verify the first and last source in City Details and route previews. |
| Services at any stage | Food Subsidies reads the shared `CSC_HOST_` observer and the Service's `PrereqDistrict`. Keep one grant per profession, using the ordinary district attachment. No separate promotion row per Quarter. | With Reyna established, check +1 Food per worker per distinct active Service up to +2, including ordinary slots. Extra suppliers add nothing. Interrupt supply and restore it. Exclude Wonders and the City Center. |

Use the two `LP.GOVERNOR.*` patterns in producer descriptions, including
full-text overrides. Refer to Reyna’s customers collectively. Use the existing
Service count wording without implying that all suppliers are adjacent.
Surplus Logistics is a shared route bonus. The Storekeeper cap belongs to
Bakers alone. Neither requires a new Quarter registration.
