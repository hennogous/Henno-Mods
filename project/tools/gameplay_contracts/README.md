# Gameplay integration contracts

Edit the five files in [design/gameplay](../../../design/gameplay/) first. Astro reads their player text directly. Each [YAML contract](../../specs/gameplay/) records a reviewed interpretation of the matching design, including the game identifiers needed to test it. The game still loads SQL and Lua through ModBuddy.

## Reviewing a change

1. Edit the appropriate Markdown. Keep the existing headings for Astro. The Grand Eras section in `boosts.md` appears on Compatibility. The Supply Chains section of `great-people.md` supplies the notes in the cards. Biographies and work titles come from the mod’s English localization.
2. Keep editorial changes in Markdown. When a rule changes, review its conditions and exceptions against the corresponding YAML and update its typed values. The validator checks mechanics directly and requires no prose checksum.
3. Update SQL, Lua, action registrations and English localization as needed. When adding a new mechanic, extend its validator and add a failing example. Run the focused check, then the whole set from the repository root.

```powershell
python -m pip install PyYAML==6.0.3 lupa==2.6
python project/tools/gameplay_contracts/validate.py boosts
python project/tools/gameplay_contracts/validate.py
python -m unittest discover -s project/tools/gameplay_contracts
python project/tools/localization/loc_md_to_sql.py --check
python -m unittest discover -s project/tools/modbuddy -p test_organize_actions.py
```

The optional feature argument accepts `pantheons`, `boosts`, `policies`, `great-people` or `historic-moments`. Each run loads all five integrations on the standard and Grand Eras trees in fresh in-memory SQLite databases, using the mod’s database action order and criteria. Boost checks repeat both trees with Extended Eras enabled. No game installation is needed for these checks.

## Coverage

| Design | Checked in the portable tests |
| --- | --- |
| Pantheons | Belief to city attachment, Base or Specialty material gate and one plot yield |
| Boosts | Standard and Grand Eras objectives, eligibility sets, producer attachments, trigger text and route counters |
| Policies | Slot, district, unlock including Estates, reciprocal exclusions and incremental yields after rounding |
| Great People | Class, era, activation, grants, targets, local building conditions, Medicine override, domestic payments and six Portraits |
| Historic Moments | Seven registrations, per-type scores, completion threshold, simultaneous Services and total Era Score |

The SQLite fixture supplies representative game inputs, including the Apothecary channel and adjacency rules. For Quarter SQL it executes the Moment registrations. For adjacency SQL it runs the policy payout pass. It does not simulate the complete game. The text checks compare selected quantities, yields, targets and named prerequisites against localization. Review changes in meaning, especially exceptions and who receives a yield, because matching terms alone cannot establish that two sentences mean the same thing. The Lua tests cover domestic medicine, Grand Eras food exporters and Kılıç Ali’s naval exclusion radius.

## Wider checks on a modding machine

Use the existing [Quarter tests](../quarter_contracts/tests/) for Grand Eras, research boosts, Pantheons, international routes and multiplayer. Set `CSC_GAMEPLAY_DATABASE` to a standard-tree CSC snapshot for the database-backed research tests. Check for skipped tests. The scripts below describe their additional inputs in their command help or module headers.

- [Great People](../great_people/check.py) and [routes](../great_people/check_routes.py) use a pre-Great-People CSC database.
- [Historic Moments](../historic_moments/check_splendid_quarters.py) takes a CSC database and the Gathering Storm timeline Lua.
- [Policy returns](../adjacencies/test_policy_returns.py) and [card estimates](../adjacencies/test_policy_card_estimates.py) replay the adjacency calculations, including the installed report and policy UI when supplied.

Check native grants, actual mod load order, save/reload and multiplayer on a live build when their behavior changes.
