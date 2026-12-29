# Civ VI November hotfix and the CSC AI hooks

The Windows Steam install is on build `26407122` following Firaxis's 5 November
security hotfix. This report compares its exact Gathering Storm GameCore with
the DLL used in the previous CSC placement tests.
[Firaxis announcement](https://store.steampowered.com/oldnews/?appids=289070&feed=steam_community_announcements&l=hungarian)

| Windows XP2 build | GameCore SHA-256 | PE timestamp | Image size |
| --- | --- | ---: | ---: |
| Earlier qualified reference | `324c51e9ea3531758842e16c69e6cddbefbb226c5b675c3d6e60111646c2e98c` | 1719431003 | 12,976,128 |
| November hotfix | `092abfbb2176f8df04b5212f819dc269dd83aea866ff05aaf489904a1ff7c41f` | 1793649108 | 12,976,128 |

## GameCore code and layout

The two GameCore images have the same section layout and identical `.text`,
including all 10,180,608 raw section bytes. `.data`, unwind entries, relocations,
resources, TLS and control-flow guard sections also match. The `.rdata` comparison
reconciles after accounting for 533 build-path tokens, export and debug timestamps,
and the CodeView PDB GUID. The PE certificate table changed. All 157 export
names, ordinals and targets match. This compares XP2 files and gives no diagnosis
of the security issue addressed by the patch.

| Contract | RVA on both images |
| --- | --- |
| `RegisterScriptData` prefix guard | `0x5bdac0` |
| District `NetValue` | `0x52a440` |
| Plot analysis call and return | `0x3e30b9` → `0x3e30be` |
| `CalculateDistrictValues` | `0x3dfee0` |
| `DoTurnActivate` aggregation call and return | `0x3e293c` → `0x3e2941` |
| `GetBestDistrict` | `0x3e4a50` |
| District `PresentValueOf` | `0x3e7f40` |

REA and Ghidra decompiled the four hooks and their enclosing decision paths
on the hotfix hash. `DoTurnActivate` still calls aggregation before district
selection. The aggregation writes via the editable district matrix, while the
selector and the plot present-value path read the row's score pointer at
`+0x20`. The same machine code supports carrying over the reviewed ABI and
layout assumptions for these functions. All entry prefixes and both direct
call displacements were checked independently against the PE bytes.
[Previous runtime and ABI qualification](csc-ce-late-score-api-20261105.md)

The main DX11 `CivilizationVI.exe` hash changed from `e7450823…` to `d1a0cfd4…`.
CE's shared Runtime also resolves functions in that executable, including the
Lua critical-section entry points. The GameCore comparison leaves those
executable contracts outside its scope. Public CE `develop` still pointed to
`2986a74` when checked. The executable and shared-hook qualification belong
with the CE compatibility work.

## Porting scope

The CE hotfix candidate keeps the reviewed hooks, addresses, ABI, layout and
prefix checks. It changes the exact accepted GameCore SHA and PE timestamp in
the named target profile. The prior tested branch remains the reference for
the earlier binary. The candidate is intended to be applied on top of a
compatible CE `develop` base and qualified there before native CE use.

The candidate builds with CE's existing MSVC Release x64 project. The build
reports 144 warnings and zero errors, matching the earlier supported build's
warning count. The 50 isolated score checks and four hook-group checks pass.
The built DLL SHA-256 is
`c39a24fd5d1af7e191edeefec10b1d5f8e2280a17c173bc5d944ec313f93118d`.
[CE hotfix candidate `e67b4a2`](https://github.com/hennogous/CivilizationVI_CommunityExtension/commit/e67b4a2805615495ed1469b4fdb4488d5f8c21d3)

The stock research observer accepts the two exact verified identities. The
explicit `--hotfix-baseline` replay selects the patched build and starts a new
control. Historical pulse and correction receipts remain associated with their
original build. The replay uses the shared controller, the exact earlier
Online turn-1 checkpoint and its isolated CSC package, with CE disabled and
the score writer set to zero.

## Patched stock replay

The controller loaded the exact patched XP2 DLL without a CE proxy and
advanced the saved world to turn 2. The captured starting world, complete
calibration record, district calculation, winner, present-value records and
Delhi requests match the earlier stock control. In particular:

| Observation | Earlier and patched stock result |
| --- | ---: |
| Delhi Bakers, plot 1210, aggregation entry | 77,534 Q8 |
| Delhi Bakers, plot 1210, aggregation return | 104,621 Q8 |
| Winning Neighborhood, plot 1358 | 248,223 Q8 |
| Reconstructed deduction for the same Mill forecast errors | 4,398 Q8 |

The deduction was reconstructed from the observed forecasts. The observer
recorded 361 complete pairs, zero faults and zero score writes. The shared
controller verified native exit code 0, preference restoration and retirement
of the isolated package. This is a one-turn stock result. The new CE candidate
still needs a replay of actual writes on a compatible CE base.

Evidence is under `Desktop/Codex/csc-gamecore-hotfix-20261106`, including
`pe-audit.json`, `rea-xp2-hotfix-evidence.json` and `stock-baseline/`. The frozen
stock trace SHA-256 is `c14daad7de831a85d55e297d54f3df6bf13df889aad0626d5cd4ab5edfcf6652`.
The reproducible PE audit
reads the two hash-pinned DLLs and verifies the mapped section differences,
entry prefixes and call displacements without loading either DLL.
[PE audit script](https://github.com/hennogous/civsupplychains/blob/main/project/tools/native_ai/late_placement/audit_xp2_hotfix.py)

## The first CE replay stopped during load

On 7 November the shared controller loaded the same turn-1 study save through
an isolated carrier. The proxy was the supported MSVC build above and the
executable was the pinned DX11 image with SHA-256
`d1a0cfd439e7451be515f47595cfa0b6b983f56d1faf4ea434a4ce3b21491ebe`.
The game accepted the load command. It then crashed before `GameCore_Tuner`
became ready, so the replay issued neither a score publication nor an autoplay
request.

The minidump records `0xc0000005`, a read of address zero at
`CivilizationVI.exe` RVA `0x6e250`. Its module list contains both the isolated
CE proxy and the original XP2 DLL. The logged crash stack contains the
executable and system frames. The stock hotfix replay reached turn 2 on
this save. The matched `ce-base-control-01` run with unchanged upstream CE
`2986a746` reproduced the same null read at the same RVA before gameplay.

The shared CE event hook targets `EventSystems::PUBLISH_EVENTS_OFFSET`
at `0x6e260`. In the patched executable, `.pdata` covers that RVA with
the function range `0x6dcc0` through `0x6ef18`. The target falls one byte
inside `48 83 f9 28` (`cmp rcx, 28h`) at `0x6e25f`. The unchanged CE
control's process memory at `0x6e25f` contained `48 e9 7c 2d f8 ff` where
the file contained `48 83 f9 28 7c eb`. The event detour therefore
overwrote the middle of a native instruction in the same loop as the
faulting `cmp byte ptr [rax], bl` at `0x6e250`. This identifies an unsafe
shared CE executable hook independently of the new district-score API.

The hardcoded `EnterLuaCriticalSection`, `LeaveLuaCriticalSection`,
`ForgeUI::GetLock` and `ForgeUI::ReleaseLock` addresses also land inside
unwind ranges on this build. The range check locates them but does not
establish their intended replacements. Requalify the shared executable
targets and their guards before relying on the carrier.

The crash dialog did not close normally. The verified test process was
stopped, then a fresh main-menu session through the shared controller restored
the original preferences and retired the hash-checked temporary package. The
failed run is `Desktop/Codex/csc-gamecore-hotfix-20261106/ce-pulse-01`.
The dump SHA-256 is
`f2baa146928925e50df10c4b802915a88b20120f6caf6cf60cbf668cf551f777`.
The upstream control's dump SHA-256 is
`7139e1288ff63084f739ffb6beca0517e4cff15ba0a5ab3e212794c03a8f43f4`.

The 10 November upstream check still resolved WildW's
[`develop` branch](https://github.com/Wild-W/CivilizationVI_CommunityExtension/tree/2986a746b396eb93aad14f9afffb043a09c2c489)
to the same tested `2986a746` commit. Its runtime loads the installed XP2
GameCore. The incompatibility above is in the shared hook against the
updated DX11 executable. The compatibility control below isolates that
fix from the CSC AI APIs.

## Corrected shared CE loads and accepts district scores

The preserved pre-hotfix DX11 executable at
`Desktop/Codex/csc-native-work-admission-20261031/run-01/source-version/000-CivilizationVI.exe`
has SHA-256 `e7450823cc8e00468cff7b9d7b97c63140eae38ae1d774ba4efa437556c42d63`.
The offline `audit_ce_executable.py` verifier pins both executable hashes,
compares three matched unwind ranges after masking identified displacements,
and resolves two native references to each moved global.

| Shared CE target | Reference DX11 | November DX11 |
| --- | ---: | ---: |
| Event publication entry | `0x6e260` | `0x6d500` |
| Lua critical section | `0x3552fa0` | `0x3553fa0` |
| ForgeUI lock acquisition | `0x88b330` | `0x88b9b0` |
| ForgeUI lock release | `0x8948a0` | `0x895000` |
| ForgeUI manager slot | `0x235f7c8` | `0x23607c8` |

The shared patch requires the exact executable and XP2 pair plus the
loaded event-entry bytes before installing hooks. Unknown builds retain
the original GameCore forwarding path. The event detour forwards the
native return value. Failed event hook installation leaves the processor
registration binding unavailable. The old unused Lua lock wrappers were
removed because their declared addresses lacked an established ABI.

| Isolated run | CE review commit | Verified result |
| --- | --- | --- |
| `ce-compat-control-01` | `bbd65a40` | Upstream CE plus executable profile, with no district-score API. Loaded the previously failing save, exposed `Mem` and `RegisterProcessor`, advanced to turn 2 and closed normally. |
| `ce-compat-score-01` | `43559953` | Added the guarded district-score API. Verified one early write and one late write. The Bakers cell moved from 104,621 to 248,479 Q8 and reached the winner and preparation paths. Closed normally. |

Both supported MSVC builds completed with 141 warnings and zero errors.
The respective proxy SHA-256 values are
`a252b43f5d36dbc7b941464f4133ba8c822a1c6d1d87c25806a5451a9d7a6214`
and `5b62c20bd3fe4ea3a4364e160022bc5c0f2dacac504d6a07ecced2bdf1588545`.
Evidence is under `Desktop/Codex/csc-gamecore-hotfix-20261106`. The successful
replays verify only the tested Steam DX11 pair, load, Lua registration,
turn advancement and the guarded score path. Queued processor execution,
save and reload, other executable builds and packaged CSC qualification
still require their own tests.
