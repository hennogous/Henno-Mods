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
# Faras submitted a 2,241-point Bakery contract and paid for it in the
# +48 replay. +12 left the same city with no Bakery request. Test this
# amount for the *next legal producer*, including prerequisites, in a full
# game. This is a private forecast, never an award of spendable yields.
LOCAL_SELLER_TRIALS = {'seller48': 48, 'dual48': 48, 'paired48': 48, 'prepareBoth': 48, 'closeTrade': 48}
TWO_LOCAL_OFFERS = ('dual48','paired48','prepareBoth','closeTrade')
LOCAL_BUYER_TRIALS = {'prepareBoth':48, 'closeTrade':48}
TRIALS = ('shared', 'control', 'seller', 'trait', 'both', 'followthrough', *LOCAL_SELLER_TRIALS)


def compose(script, sql, trial, workshop, producer_value, reference):
    """Hold placement and investment policy fixed while testing production."""
    from lightweight_guidance import ready_buyer_sql, ready_producer_sql
    from rhai5_saved_building_replay import opening_policy, paired_start_policy, second_building_policy

    require(trial in TRIALS and reference['mode']=='native'
            and (reference['gameplay_sha256'],reference['active_sha256'])==ORIGINAL,
            'Expected the original qualified Lite policy')
    baseline = sql
    if trial=='shared':
        require(producer_value is None, 'Shared fixes must retain original values')
    else:
        # Strip exactly one declared adjustment before checking the base.
        # Only the shared repairs are eligible for a standalone replay.
        expected = LOCAL_SELLER_TRIALS.get(trial,12)
        overlay = ready_producer_sql(expected)
        require(workshop and producer_value==expected and sql.endswith(overlay),
                'Expected the Workshop producer adjustment exactly once')
        baseline = sql[:-len(overlay)]
    digests = tuple(sha256(data.replace(b'\r\n',b'\n')).hexdigest() for data in (script,baseline))
    require(digests==REPAIRED, 'Lite candidate differs outside the declared Workshop experiment')
    if trial=='shared':
        return script,sql
    if trial in LOCAL_SELLER_TRIALS:
        # The single-signal trial changes only the amount. In the paired
        # trial a second legal exchange can compete alongside the first.
        # Use the exact same slot ordering and writer as the short replay.
        script,sql=opening_policy(script,sql,'followthrough')
        if trial=='closeTrade':
            # Reuse the actual T150–180 policy, including both early
            # slots at +48. Only a direct exchange can open the extra
            # +96 rule. The replay composer includes the buyer SQL once.
            return opening_policy(script,sql,trial)
        if trial=='dual48':
            script=second_building_policy(script)
        if trial in ('paired48','prepareBoth'):
            # Keep exactly the seller48 database. The saved replay's
            # unrelated Stage 3 observer rows are unnecessary in a game.
            script=paired_start_policy(script,early=trial=='prepareBoth')
        if trial in LOCAL_BUYER_TRIALS:
            sql+=ready_buyer_sql(LOCAL_BUYER_TRIALS[trial])
        return script,sql
    return opening_policy(script,sql,trial)
