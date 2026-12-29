# Standalone Lite research for ready Services

13 December 2026 · Problems 6.1, 9.1 and 12.1 · AI-C233

**With cost-scaled research Montezuma completed Opera and Ballet on
T182. Adding Stage 4 building guidance brought that forward to T163.**
The two Stage Managers produced 74 active link-turns by T200 in the
integrated replay. Earlier versions earned 36 with research guidance
alone and zero with the original Lite rules.

## What changed when the Fashion House came earlier

Both replays used the same T150 save on 131226137, player 3. The
[integrated candidate](https://github.com/hennogous/civsupplychains/commit/37dc67cd)
kept the research weights. It also offered a producer forecast once
the working Base and Specialty inputs and both customers were in place.

| Atzcapotzalco and Tenochtitlan | Cost-scaled research | Integrated Lite |
|---|---:|---:|
| Fashion House selected | T161 | T151 |
| Fashion House completed in Atzcapotzalco | T166 | T156 |
| First Opera and Ballet offer with both links ready | T166 | T156 |
| Civic completed | T182 | T163 |
| First active turn of both Stage Managers | T183 | T164 |
| Service turns through T200 | 36 | 74 |

In the integrated run Atzcapotzalco finished a Builder on T151 and
picked the Fashion House on its existing contract 2917. Construction
took five turns in both arms. With both links ready, the civic score
rose from 205.8 on T156 to 15,640.8 on T157. The research window
shortened from 16 to seven turns. Both theaters received the benefit
every turn from activation through the endpoint. Compare
`scaled-150-200` with `theaters-buyer2`. The latter also contains the
new district forecasts and Specialty ranking, so this measures their
combined outcome.

## What the planner values

Lite now asks a narrow question for each unowned civic or technology.
How many exchanges would work if we learned this today?

[Lite SQL](../../../Civ%20Supply%20Chains/Data/CSC_Q_ALL_AI_Lite.sql)
starts from each gameplay Service attachment, follows the producer's
nested requirements and looks up the buyer or Wonder in the recipient
requirements. It reads material tags and their minimum counts from those
same requirements. The three-Quarter game supplied 14 combinations and
nine topics, including seven civics and two technologies. The reader
needs no estimate of the benefit itself, so a scripted healing Service
can qualify alongside tourism or growth.

[Lite Lua](../../../Civ%20Supply%20Chains/Lua_UI/AI/CSC_AI_Lite.lua)
answers the native strategy callbacks from one snapshot per AI player
per turn. It checks completed, functioning sellers and customers on
their actual plots, same-owner adjacency across city boundaries, working
supply and unique building replacements. Stage 2 and 3 need Base.
Stage 4 also needs Specialty. Wonder hosts must be complete. Naval
production support expires after its last relevant unit era.

Each topic retains its own strategies and price. As of 17 December,
[the Lite SQL](../../../Civ%20Supply%20Chains/Data/CSC_Q_ALL_AI_Lite.sql)
can use one private yield for two unlocks at least four steps apart
on the same prerequisite path. It reads the loaded trees. The current
nine topics use six private yields. The [matched Opera and Ballet replay](standalone-lite-investment-matrix.md#sharing-research-signals-between-distant-prerequisites)
kept the same research quotes, production and Services. The main risk
is a future AI looking far enough ahead to value both topics at once.

An impossible requirement set
requires both possession and absence of the same civic, keeping the
forecast from ever paying out. Default weight is cancelled. One ready
link restores a weight of 100%, two or more bring it to 200%.
The native AI chooses the path and earns the Culture or Science as usual.
The rule is confined to standalone Lite. Full and RHAI5 retain their
own policies. The Lua callback excludes multiplayer and original human
seats.

## Montezuma at turn 150

The Atzcapotzalco Quarter at plot 2203 could serve Amphitheaters at
plots 2202 and 2204, the second across the border in Tenochtitlan.
Montezuma had The Enlightenment and 159 Culture already invested in
Opera and Ballet. The Fashion House completed on T166. The two
links share one seller, improved Flax and improved Silver.

| Standalone Lite | Opera score T167 | T176 | First active turn | Stage Manager link-turns to T200 |
| --- | ---: | ---: | ---: | ---: |
| Previous `supply1` | 205.8 | 313.2 | None | 0 |
| Flat 100 per link | 4,063.8 | 4,335.2 | None | 0 |
| Cost-scaled, 400 per link here | 15,640.8 | 16,403.2 | 183 | 36 |

Both strategies started on T166. All Montezuma's civic scores matched
the control through T166. From T167 through T181 only Opera and Ballet
changed. The 100-unit version never won, even though its score increased
by 3,858 on T167. The retained version uses half the database base cost
per link, bounded to 64–400 private units. Opera and Ballet costs 800
before game-speed adjustments. These units buy a forecast and confer
zero income.

On T167 the scaled offer ranked eighth behind a government path led by
Totalitarianism at 44,049.1. On T176 Opera and Ballet overtook Social
Media (10,697.2) and remained first through T181. Montezuma finished
his existing path. On T182 the current civic was Opera and Ballet, and
Civ recorded both priorities stopping. The next turn confirmed ownership
and both active Tourism effects. Cold War began one turn later than
in the control.

The observer recorded seller 327683 serving recipients 1441811 and
1835033 every turn from T183 through T200 inclusive. Montezuma's observed
Service link-turns across the replay rose from 153 to 189. Across the
five original AI seats the total rose from 668 to 701. Count these as
a matched example, not a population estimate.

## A single early link raised Feudalism's score

The T75 checkpoint on 131226137 already had a working Mill at 2206,
improved Maize at 2281 and a Granary at 2132. Replay to T86 with
`supply1` and the cost-scaled build. Both versions researched Civil
Service first. The new one adopted one Feudalism strategy on T75.
Feudalism's score on T76 rose from 160.4 to 4,070.9. Both started it
on T77, and the strategy stopped on T80. In both games Storekeeper
was active T81–86. Keep the current price. The AI was already going
to take this path as soon as it finished Civil Service.

## Scope of the evidence

The Stage 4 civic changed actual research. The Stage 2 civic increased
in value and held its existing place in the queue. Check a naturally
late Stage 3 unlock and a technology choice next. The offline tests cover withdrawal on
lost supply, pillage and research completion. Allow for the
[20-turn strategy cooldown](topics/csc/research-and-strategies.md#timing-for-repeat-demand)
when a lost link returns before research finishes. Keep the two activation
strategies per topic independent in the
[shared-yield implementation](standalone-lite-investment-matrix.md#sharing-research-signals-between-distant-prerequisites).

## Reproducing the comparison

Use [the controller replay](../../tools/native_ai/late_placement/lite_service_unlock_replay.py)
with the source arm, a study directory, the frozen release directory,
a fresh arm name and `--start 150 --end 200 --player 3`.
[The research observer](../../tools/native_ai/late_placement/lite_service_unlock_watch.lua)
reads the current path, progress and ownership. Match the first
`CSC_LITE_UNLOCK_READY` to `AI_Victories.csv` strategy adoption and
`AI_GovtPolicies.csv` civic rankings. Count a Service only with the
active gameplay benefit from `CSC_MILESTONE_SERVICE_LINK`.

* Steam XP2 GameCore `4de40abf7c739f53c1f3f825863ace84dc220e5a42d87620e56fceaf3fbd4dc8`.
* Small Continents, Online, seed 131226137, source `lite-standalone-supply1-t250`
  (endpoint `19e3d1303bd8`). All arms start from the same T150 save
  `4ab47d2defd4febd51b9a7102298f801abd0f7c3d76faf2c8f1bcaef226c54b5`.
* The original arm's final package check flagged a concurrent edit to
  `Text/CSC_APOTHECARIES_TEXT.sql`. The process closed normally, preferences
  restored and every other installed file matched. The test arms kept the
  updated localization. The only changed Lite files were SQL and Lua.
* Pinned scaled SQL `71a12a0a30669446b0eceabcf9279501d9cca831aab989fc325cfda63c8f66b1`,
  trace-enabled Lua `a51ed6d41b640f7a31c8de33dc0ff2efd8a257ee3a63e1836db3660ea953a9f0`.
  Load Game copy `CSC_Lite_StageManagers_T200_4aee1f54649f` on Shadow.
