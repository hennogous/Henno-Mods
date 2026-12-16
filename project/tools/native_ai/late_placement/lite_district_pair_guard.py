"""Replay a single district-count deduction against a threatened last Base.

The three Hub losses shared two neighboring districts on the deposit
and fewer on the safe +2 rival. Test the native count and the AI's
response before considering any live change. The overlay names no plot.
"""
from driver import require
from rhai5_delivery import LUA, SQL


def variant(payload, seats):
    """Keep the original guard lifecycle and limit the trial to observed cities."""
    require(seats and all(type(p) is int and type(c) is int and min(p,c)>=0
                          for p,c in seats), 'Invalid replay seats')
    code = payload[LUA].decode().replace('\r\n', '\n')
    sql = payload[SQL].decode().replace('\r\n', '\n')
    # One new modifier per mapped customer. Use the same one-unit, weight-six
    # currency as the signed protection fallback. Its threshold is two,
    # unlike the existing ANY_DISTRICT single-match rule.
    table = 'CSC_AI_LiteCustomerGuardThresholds'
    marker = 'FROM Hosts CROSS JOIN Terrains CROSS JOIN Counts;'
    require(sql.count(marker)==1, 'Check terrain guard catalogue')
    sql = sql.replace(marker, marker[:-1]+"""
UNION ALL
SELECT 'CSC_AI_GUARD_' || District || '__ANY_DISTRICT_AT_2', District, NULL, 2 FROM Hosts;""")
    start = sql.index(marker[:-1])
    end = sql.index('DROP TABLE '+table, start)
    section = sql[start:end]
    for old,new in [
        ("'MODIFIER_CSC_VOC_TERRAIN'", "CASE WHEN TerrainType IS NULL THEN 'MODIFIER_CSC_VOC_DISTRICT' ELSE 'MODIFIER_CSC_VOC_TERRAIN' END"),
        ("'TerrainType', TerrainType FROM "+table, "'TerrainType', TerrainType FROM "+table+" WHERE TerrainType IS NOT NULL"),
        ("'YIELD_CSC_AI_PLACEMENT'", "CASE WHEN TerrainType IS NULL THEN 'YIELD_CSC_AI_CUSTOMER_SITE' ELSE 'YIELD_CSC_AI_PLACEMENT' END")]:
        require(section.count(old)==1, 'Check guard modifier near '+old)
        section = section.replace(old,new)
    sql = sql[:start]+section+sql[end:]
    # The existing guard handles incomplete visibility, unowned sites after
    # purchase, traceability and collisions with active positive offers.
    # Never choose this deduction over an established terrain guard.
    def replace(old,new):
        nonlocal code
        require(code.count(old)==1, 'Unexpected last-Base policy near '+old)
        code = code.replace(old,new)

    check = ' or '.join(f'(pid=={p} and cid=={c})' for p,c in sorted(set(seats)))
    marker = 'local function consider(target,anchor,clue,threshold,deficit)'
    replace(marker, f"""local pairTrial=workshop==0 and ({check})
    local pairOnly=false
    """+marker)
    marker = 'or not joinsPreservedQuarter(anchor.site,target.site.lastBase,host.Index) then return end'
    replace(marker,"""or not pairOnly and not joinsPreservedQuarter(anchor.site,target.site.lastBase,host.Index) then return end
        if pairOnly then
            -- A counted district only applies on owned plots. With one
            -- negative term, both ownership states are safe to evaluate
            -- using the larger, after-purchase count. A foundation can
            -- become a completed neighbor without another survey.
            if (anchor.geometry.clues.ANY_DISTRICT or 0)>=2 then return end
            local plan=snapshot.chosenExchange
            if plan and (anchor.site.index==plan.source or anchor.site.index==plan.target) then return end
        end""")
    marker = 'if deficit>1 then return end\n        for clue,count in pairs(target.geometry.clues) do'
    replace(marker,"""if deficit>1 then return end
        if pairOnly then
            consider(target,anchor,'ANY_DISTRICT',2,deficit)
            return
        end
        for clue,count in pairs(target.geometry.clues) do""")
    marker = 'if best then return best.rule,best.target,best.anchor,best.deficit,best.spill end'
    replace(marker,"""if not best and pairTrial then
        pairOnly=true
        for _,target in ipairs(rows) do
            if target.owned and target.site.lastBase and target.geometry.known and
                    (target.geometry.clues.ANY_DISTRICT or 0)>=2 then
                for _,quarter in pairs(target.site.lastBase) do
                    if partners[quarter] and partners[quarter][host.Index] then
                        for _,anchor in ipairs(rows) do compare(target,anchor) end
                        break
                    end
                end
            end
        end
        if best then
            print('CSC_TRIAL_PAIR_GUARD',Game.GetCurrentGameTurn(),pid,cid,host.DistrictType,
                best.target,best.anchor,best.deficit,best.spill)
        end
    end
    """+marker)
    return {**payload,LUA:code.encode(),SQL:sql.encode()}
