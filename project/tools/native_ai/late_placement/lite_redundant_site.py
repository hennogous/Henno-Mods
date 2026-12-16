"""Replay-only preference for well-separated Quarter offers with backup Base.

Dumfries priced a two-Plantation Tailors like any other site. Ask the same
bounded solver to prefer an existing +18 expression where one exists.
No new yields, city properties or stored plans. Only the diagnostic pin
changes. A higher local quality number never enters production directly.
"""
from driver import require
from rhai5_delivery import LUA


def variant(payload, seat=None):
    lua=payload[LUA].decode().replace('\r\n','\n')

    def replace(old,new):
        nonlocal lua
        require(lua.count(old)==1,'Unknown Quarter solver near '+old)
        lua=lua.replace(old,new)

    replace('local function patternQuality(gain,flags,unique)',
            '''local function patternQuality(gain,flags,unique,premium)
    -- Keep strong ties and all ordinary single-input decisions as they
    -- were. An extra 600 is the existing quality difference between +6
    -- and +12. Limit the new preference to short expressions.
    local bonus=premium and unique and gain==18 and flags<=5 and 600 or 0''')
    replace('100*math.min(12,gain)-4*flags-gain','100*math.min(12,gain)-4*flags-gain+bonus')
    replace('local function patternFor(rows,keys,target,positive,floor,hits,incumbent)',
            'local function patternFor(rows,keys,target,positive,floor,hits,incumbent,premium)')
    replace('patternQuality(gain,minimumFlags,true)','patternQuality(gain,minimumFlags,true,premium)')
    replace('targets[#targets+1]={index=#rows,value=rank(s,landscape',
            'targets[#targets+1]={index=#rows,premium=workshop==0 and s.baseCount>=2,value=rank(s,landscape')
    replace('positive,floor,hits,best and best.quality)','positive,floor,hits,best and best.quality,t.premium)')
    # No premium if any supplied rival can also earn more than six.
    # The existing deduction loop enforces zero on every weak rival.
    replace('patternQuality(p.gain,n,p.margin>0)',
            'patternQuality(p.gain,n,p.margin>0,t.premium and p.margin>=12)')
    replace('best.gain>=12 and #best.rules<=width',
            'best.gain>=12 and (not t.premium or best.gain==18 and best.margin>=12) and #best.rules<=width')
    # The same rank can be reached with a working deposit or two raw
    # inputs. Mark the threshold separately in the solver's memo key.
    replace('add(site.geometry, supplied, supplied and rank(site,quarterLandscape)\n            or (site.baseCount>0 and -1 or nil))',
            '''add(site.geometry, supplied, supplied and rank(site,quarterLandscape)
            or (site.baseCount>0 and -1 or nil))
        rows[#rows].premium=workshop==0 and supplied and site.baseCount>=2''')
    replace('or a.supplied ~= b.supplied or a.rank ~= b.rank',
            'or a.supplied ~= b.supplied or a.rank ~= b.rank or a.premium ~= b.premium')
    if seat is not None:
        # A short matched experiment can isolate one city's decision.
        # Both the memo key and the search see the same opportunity.
        pid,cid=seat
        require(all(type(i) is int and i>=0 for i in seat),'Invalid comparison seat')
        marker='local rows = searchRows(sites,profile)'
        replace(marker,f'sites.priceTrial=player=={pid} and city:GetID()=={cid}\n    '+marker)
        replace('premium=workshop==0 and s.baseCount','premium=sites.priceTrial and workshop==0 and s.baseCount')
        replace('premium=workshop==0 and supplied','premium=sites.priceTrial and workshop==0 and supplied')
    return {**payload,LUA:lua.encode()}
