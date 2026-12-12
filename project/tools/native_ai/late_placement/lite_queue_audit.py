"""Compare read-only Lua bindings on the same paused replay opening.

The UI returns a numeric amount. Gameplay returns a boolean. Keep all
observations and separate positive work from untouched foundations. A
collection of zeros alone cannot distinguish the two argument forms.
"""
from collections import Counter

from driver import HERE, lua, read, write_json


def summarize(lines):
    rows = {}
    ended = set()
    for line in lines:
        if 'CSC_QUEUE_API_END\t' in line:
            turn, context = line.split('CSC_QUEUE_API_END\t', 1)[1].split()
            ended.add((int(turn), context))
        if 'CSC_QUEUE_API\t' not in line:
            continue
        turn, context, pid, cid, kind, ix, amount, one, two = line.split('CSC_QUEUE_API\t', 1)[1].split()
        key = int(turn), int(pid), int(cid), kind, int(ix)
        row = rows.setdefault(key, dict(turn=int(turn), player=int(pid), city=int(cid), kind=kind, index=int(ix)))
        if context == 'UI' and amount != '-':
            row['amount'] = float(amount)
        elif context == 'Gameplay':
            for name, result in [('one', one), ('two', two)]:
                if result in ('true', 'false'):
                    row[name] = result == 'true'
    counts = {}
    for key, row in rows.items():
        cohort = counts.setdefault(row['kind'], Counter())
        if not all((key[0], k) in ended for k in ('UI', 'Gameplay')) or not {'amount','one','two'} <= row.keys():
            cohort['incomplete'] += 1
            continue
        positive = row['amount'] > 0
        cohort['positive' if positive else 'zero'] += 1
        for form in ('one', 'two'):
            cohort[form + '_mismatch'] += int(row[form] != positive)
    return dict(completed=sorted(ended), counts=counts, observations=list(rows.values()))


def observe(controller, seats, out):
    # One sample before autoplay. Never add a gameplay listener, change a
    # queue or use one context's answer as an input to the other.
    lines = []
    for name, context in [('Gameplay', 'CSC_AI_BakersGameplay'), ('UI', 'PlotInfo')]:
        script = ('local auditSeats=' + lua({i: True for i in seats}) +
                  '\nlocal auditContext=' + lua(name) + '\n' + read(HERE/'observe_lite_queue.lua'))
        reply = controller.cmd(script, context, 'audit-queue-' + name)
        lines.extend(reply.splitlines())
    write_json(out/'queue-bindings.json', summarize(lines))
