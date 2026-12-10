"""Offline input checks for the subscribed Workshop comparison.

Only the assembled SQL and gameplay Lua go into Civ. The controller uses
these checks to exclude policy drift between short replays and full games.
"""
from hashlib import sha256

from driver import require


# Ordered as gameplay Lua, connector SQL. Original controls are exact archive
# bytes. For source files tolerate Git's CRLF conversion, while protocol.json
# still records the exact bytes that actually played each opening.
ORIGINAL = (
    'adbe03b7687d2b7fa14829f14c18815ea6d2fdc2ec00e5aa878b63637cd95cb7',
    '2bbbecc7b0d6d0f9790ceab7958fd9a6135d91b908e7ddb1bde78effef63d68c',
)
# b7524609 applied to the original control. Verified independently by
# replacing only the changed sections in both archived control packages.
REPAIRED = (
    '630fff2edbd703f4d847a42c904bffa0dc07e7ffa8a060e83a6564ef62933961',
    '5fc8696009699786d48f52e72334b1ca9be32e0cfea9634463f854da7e9a90a5',
)
TRIALS = ('shared', 'control', 'seller', 'trait', 'both', 'followthrough')


def compose(script, sql, trial, workshop, producer_value, reference):
    """Hold placement and investment policy fixed while testing production."""
    from lightweight_guidance import ready_producer_sql
    from rhai5_saved_building_replay import opening_policy

    require(trial in TRIALS and reference['mode']=='native'
            and (reference['gameplay_sha256'],reference['active_sha256'])==ORIGINAL,
            'Expected the original qualified Lite policy')
    baseline = sql
    if trial=='shared':
        require(producer_value is None, 'Shared fixes must retain original values')
    else:
        # All three first-building replay arms used the same +12 closer.
        # Only the shared repairs are eligible for a standalone replay.
        overlay = ready_producer_sql(12)
        require(workshop and producer_value==12 and sql.endswith(overlay),
                'Expected the Workshop producer adjustment exactly once')
        baseline = sql[:-len(overlay)]
    digests = tuple(sha256(data.replace(b'\r\n',b'\n')).hexdigest() for data in (script,baseline))
    require(digests==REPAIRED, 'Lite candidate differs outside the declared Workshop experiment')
    if trial=='shared':
        return script,sql
    return opening_policy(script,sql,trial)
