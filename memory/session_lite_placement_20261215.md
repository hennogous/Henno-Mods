# Standalone Lite placement, 15 December 2026

The active goal follows the three workstreams at the top of
[the roadmap](../project/docs/civ6-ai/roadmap.md). Henno added periodic
Neon reviews via Second Opinion, at most hourly during active work. Count
manual reviews too. The thread heartbeat covers this schedule. Stop the
heartbeat when this goal ends or is paused.

The first performance review started around 19:15 UTC. Check queue-head
and cross-city seller changes before skipping spatial work. The native
slot transition is important for supplier guards as well as district
offers. Keep the independent 12-turn fallback. The game clock in the
previous two runs returned whole seconds for the Lua marker.

The 15 December placement study under Desktop/Codex uses the current
installed manifest. Compared with the 13 December build, only the joint
R2/SR text action and its file had changed. Neither resource mod is active.
Keep the old study and its PAUSE marker intact.

The active study is `C:/Users/Shadow/Desktop/Codex/csc-lite-placement-20261215`.
Read `timing.log`, `price1.log`, `first-maps.log` and their `-errors.log`
companions. The timing pair verified T90 success versus T92 miss. The
five-city controller uses the frozen price1 release (source eb9f31af,
including the spatial review changes). Its Texcoco T75–101 replay chose
2618 T81, finished T84 and recorded seven Innkeeper turns from T95.

The first-maps driver waits for the short replays to close and restore
preferences. It starts 131226127 and 121226117 on price1 if Texcoco,
Faras and a third city hit their targets. Check results before deciding
which candidate to run on the other two maps. The matrix subfolder holds
the new study and references the seven compatible control games by path.
The benchmark driver is lite_investment_benchmark.py. For replays use
the parent PAUSE file and for full games the matrix PAUSE file. Keep the
Dec 13 folders paused. Use the thread game heartbeat at 15-minute intervals.
Review schedule 047446d3-bfbd-4b85-b021-cca044187d99 and game schedule
0a773f28-c112-40c3-8fb5-47bd516d52e7 are specific to this goal.
