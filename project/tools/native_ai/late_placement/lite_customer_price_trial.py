"""Short matched customer-placement experiment, independent of CE.

The generated overlay is diagnostic only. Limit both the start turn and
the observed city so other players retain the exact pinned policy. The site
is still chosen by Lite's ordinary solver. No plot ID enters this treatment.
"""
from driver import require
from rhai5_delivery import LUA, SQL


# Only the original solver's exact +1 expression is eligible. A speculative
# pair can lose the Quarter footprint to another project, so use the smaller
# existing weight (6), never the established seller's top weight (18).
# This does not raise an empire preference or forecast either building.
OPENING_PRICE = """
                    if pattern and pattern.gain==1 and not pattern.weight and workshop==0
                            and target.priority==4 and focus and focus.step=='layout'
                            and focus.host==host.Index and focus.target==target.site.index
                            and pid==TEST_PLAYER and cid==TEST_CITY and host.DistrictType=='TEST_HOST' then
                        local cache=snapshot.supplierRings and snapshot.supplierRings[focus.quarter]
                        local ring=cache and cache[focus.source]
                        local safe=ring and ring.baseWorking>0 and focus.seller==cid
                        if safe then
                            -- Require equivalent or better ordinary yields on every
                            -- owned alternative, even for mixed-yield districts.
                            -- The ordinary signed search checked frontier spill.
                            for _,row in ipairs(rows) do
                                if row~=target and row.owned then
                                    local other=ordinaryAdjacency(row,ui,pid,cid,host.Index)
                                    if not other or not noWorse(yields,other) or row.sharedPoint then
                                        safe=false;break
                                    end
                                end
                            end
                        end
                        if safe then
                            servicePolicy.priceCustomerSite(pattern,host.DistrictType,true)
                            print('CSC_TEST_OPENING_BUYER_PRICE',Game.GetCurrentGameTurn(),pid,cid,
                                host.DistrictType,target.site.index,focus.source,pattern.weight or 0)
                        end
                    end
"""


def opening_price_trial(payload, player, city, host):
    """Replay only. Reprice the planner's own customer before either district exists.

    The logged city and host bound the experiment. No plot is prescribed.
    Preserve the replay's threshold counts and the original confidence bit.
    """
    import re
    require(re.fullmatch(r'DISTRICT_[A-Z0-9_]+',host)
            and all(type(n) is int and n>=0 for n in (player,city)),'Invalid opening trial')
    code=payload[LUA].decode().replace('\r\n','\n')
    gate='                    if pattern and (not best or target.priority>best.rank or'
    signature='function servicePolicy.priceCustomerSite(pattern,host)'
    grade='    local single=pattern.gain==1'
    require(all(code.count(s)==1 for s in (gate,signature,grade)),'Unknown opening price path')
    trial=OPENING_PRICE.replace('TEST_PLAYER',str(player)).replace('TEST_CITY',str(city)).replace('TEST_HOST',host)
    code=code.replace(signature,signature[:-1]+',opening)').replace(grade,grade+' and not opening')
    return {**payload,LUA:code.replace(gate,trial+gate).encode()}


RULES = """
-- Reprice the signed clues as a unit. Keep old IDs for their saved flags.
-- Positive and negative terms need identical scaling to preserve cancellation.
CREATE TEMP TABLE CSC_TrialCustomerClues AS
SELECT ModifierId AS Source, ModifierId || '_TRIAL' AS Rule, ModifierType
FROM Modifiers WHERE ModifierId GLOB 'CSC_AI_SERVICE_SITE_{host}__*';
INSERT INTO Requirements(RequirementId,RequirementType)
SELECT Rule,'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_TrialCustomerClues;
INSERT INTO RequirementArguments(RequirementId,Name,Value)
SELECT Rule,'PropertyName',Rule FROM CSC_TrialCustomerClues
UNION ALL SELECT Rule,'PropertyMinimum',1 FROM CSC_TrialCustomerClues;
INSERT INTO RequirementSets(RequirementSetId,RequirementSetType)
SELECT Rule,'REQUIREMENTSET_TEST_ALL' FROM CSC_TrialCustomerClues;
INSERT INTO RequirementSetRequirements(RequirementSetId,RequirementId)
SELECT Rule,Rule FROM CSC_TrialCustomerClues;
INSERT INTO Modifiers(ModifierId,ModifierType,SubjectRequirementSetId)
SELECT Rule,ModifierType,Rule FROM CSC_TrialCustomerClues;
INSERT INTO ModifierArguments(ModifierId,Name,Value)
SELECT r.Rule,a.Name,CASE WHEN a.Name='Amount' THEN a.Value*{scale} ELSE a.Value END
FROM CSC_TrialCustomerClues r JOIN ModifierArguments a ON a.ModifierId=r.Source;
DROP TABLE CSC_TrialCustomerClues;
"""

GRADE = """
                    -- Trial only. Keep the native seller forecast, legality,
                    -- supply protection and every ordinary placement score.
                    if pattern and pattern.gain>0 and pattern.gain*MAX_SCALE<=MAX_POINTS
                            and target.priority==6 and pid==TEST_PLAYER and cid==TEST_CITY
                            and host.DistrictType=='TEST_HOST' and Game.GetCurrentGameTurn()>=FIRST_TURN then
                        local safe=true
                        for _,term in ipairs(pattern.terms) do if term.id then safe=false end end
                        for _,row in ipairs(rows) do
                            if row~=target then
                                if row.owned then
                                    local other=ordinaryAdjacency(row,ui,pid,cid,host.Index)
                                    if not other or not noWorse(yields,other) then safe=false end
                                end
                                -- Tied sites are allowed one point in an ordinary plan.
                                -- A larger offer requires an exclusive positive footprint.
                                if row.sharedPoint then safe=false end
                            end
                        end
                        if safe then
                            pattern.trial=true
                            pattern.gain=pattern.gain*MAX_SCALE
                        end
                        print('CSC_CUSTOMER_TRIAL',Game.GetCurrentGameTurn(),pid,cid,host.DistrictType,
                            target.site.index,pattern.gain,tostring(safe))
                    end
"""

WEIGHT = """
-- Keep signed clue amounts at one. Civ scales an amount before dividing
-- by TilesRequired. A weight on the resulting yield preserves whole pairs.
INSERT INTO Types(Type,Kind) VALUES('YIELD_CSC_AI_SITE_TRIAL','KIND_YIELD');
INSERT INTO Yields(YieldType,Name,IconString,OccupiedCityChange,DefaultValue)
SELECT 'YIELD_CSC_AI_SITE_TRIAL',Name,IconString,OccupiedCityChange,{scale}
FROM Yields WHERE YieldType='YIELD_CSC_AI_PLACEMENT';
INSERT INTO AiFavoredItems(ListType,Item,Favored,Value)
SELECT ListType,'YIELD_CSC_AI_SITE_TRIAL',Favored,Value FROM AiFavoredItems
WHERE ListType='DefaultYieldBias' AND Item='YIELD_CSC_AI_PLACEMENT';
UPDATE ModifierArguments SET Value='YIELD_CSC_AI_SITE_TRIAL'
WHERE ModifierId GLOB 'CSC_AI_SERVICE_SITE_{host}__*_TRIAL' AND Name='YieldType';
"""

def available_seller_variant(payload, player, city, first):
    """Historical balanced1 replay. Test a buyer one production step earlier.

    The ordinary site solver has already identified the host and working
    inputs. Restrict the earlier offer to a spare building slot. In
    particular the speculative trade cannot pay for lost ordinary yield
    in saleCoversGap. No district type, input or plot is prescribed here.
    """
    require(all(type(n) is int and n>=0 for n in (player,city,first)), 'Invalid seller window')
    lua=payload[LUA].decode().replace('\r\n','\n')
    gate="if not plan or plan.step~='customer' or not plan.working or not plan.ready then return end"
    queued='plan.queuedSeller and plan.queuedSeller==link.seller.Index) then'
    call='local name=futureBuyer(city,pid,snapshot)'
    function='local function futureBuyer(city,pid,snapshot)'
    loop='        local best,priority,sale\n        local function consider(item,rank,deal)'
    require(all(lua.count(k)==1 for k in (gate,queued,call,function,loop)), 'Check buyer forecast gates')
    lua=lua.replace(function,function[:-1]+',prepare)').replace(call,call[:-1]+',true)')
    lua=lua.replace(gate,f"""if not plan or plan.step~='customer' or not plan.working then return end
        -- Diagnostic scope. The valuation comparison still requires the
        -- same isolated, admitted site as in the control. Leave ordinary
        -- sales, queued buildings and other cities' proposals unchanged.
        local earlier=prepare and not plan.ready and workshop==0 and pid=={player}
            and city:GetID()=={city} and Game.GetCurrentGameTurn()>={first}
        if not (plan.ready or earlier) then return end""")
    lua=lua.replace(loop,"""        local function available(link)
            if not earlier or link.stage>3 or source:GetID()~=plan.seller then return false end
            local d=source:GetDistricts():GetDistrict(plan.quarter)
            if not d or not d:IsComplete() or d:IsPillaged() or d:GetX()~=q:GetX()
                    or d:GetY()~=q:GetY() or stock:HasBuilding(link.seller.Index) then return false end
            -- A neighbor may own the producer. Query that city's real queue
            -- eligibility, keeping the result within this review's cache.
            local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
            return ui and ui.CanProduceItem
                and canCityProduce(ui,snapshot,pid,plan.seller,link.seller.Hash)
        end
""" +loop)
    lua=lua.replace(queued,queued[:-6]+' or available(link)) then')
    return {**payload,LUA:lua.encode()}


def closing_seller_variant(payload,player,city,first, *, include_parent=False):
    """Replay only. Open the spare buyer slot one production decision earlier.

    An exact site already has working supply. A producer which would
    close a real exchange with a different buyer may also support the
    proposed district. The release normally waits for the queue head
    or a completed producer. Keep all existing prices and safety gates.
    """
    require(all(type(n) is int and n>=0 for n in (player,city,first)),'Invalid seller trial')
    lua=payload[LUA].decode().replace('\r\n','\n')
    gate="if not plan or plan.step~='customer' or not plan.working or not plan.ready then return end"
    queued='plan.queuedSeller and plan.queuedSeller==link.seller.Index) then'
    # Current standalone already previews producers that can start now.
    # Isolate the prerequisite trial from that path. Archived balanced1
    # keeps the original insertion points and checksums for reproduction.
    integrated='local preparing=prepare and workshop==0 and not plan.ready' in lua
    if integrated:
        gate='if not (plan.ready or preparing) then return end'
        queued='plan.queuedSeller and plan.queuedSeller==link.seller.Index or'
    require(lua.count(gate)==lua.count(queued)==1,'Unknown future buyer code')
    new=f"""if not plan or plan.step~='customer' or not plan.working then return end
        -- Replay only. This city's real closing producer keeps its first
        -- slot. A speculative or cross-city request never qualifies.
        local lead=snapshot.firstBuilding
        local prepared=pid=={player} and city:GetID()=={city} and Game.GetCurrentGameTurn()>={first}
            and plan.seller==city:GetID() and lead and lead.band==4 and lead.side=='seller'
            and lead.source==plan.source and lead.target~=site.plot and lead.name
        if not (plan.ready or prepared) then return end"""
    match="""plan.queuedSeller and plan.queuedSeller==link.seller.Index or
                         prepared and prepared==link.seller.BuildingType) then"""
    if include_parent:
        # In Tenochtitlan the producer that can activate a different
        # Service is also the prerequisite for the Market's actual seller.
        # A future buyer must only use the spare forecast slot. Keep it
        # out of saleCoversGap, which can accept inferior terrain.
        new+="""
        local function followsLead(link)
            if not prepared or link.stage~=3 then return false end
            for _,id in ipairs(prerequisites[link.seller.Index] or {}) do
                local parent=GameInfo.Buildings[id]
                if parent and parent.BuildingType==prepared and link.producers[id] then
                    return true
                end
            end
            return false
        end"""
        match=match.replace('link.seller.BuildingType) then','link.seller.BuildingType or followsLead(link)) then')
    if integrated:
        new=new.split('\n',1)[1].lstrip().replace('local prepared=pid==','local prepared=prepare and pid==')
        new=new.replace('if not (plan.ready or prepared)','if not (plan.ready or preparing or prepared)')
        match=match.removesuffix(') then')+' or'
    return {**payload,LUA:lua.replace(gate,new).replace(queued,match).encode()}


def ceiling_variant(payload,player,city,host,first):
    """Reprice a two-unit isolated offer at 36 instead of 12 for one city.

    Replay only. Keep the same native count thresholds, solver, forecasts
    and demand. Reuse the production priority yield on BOTH signed terms.
    A missing priority rule leaves the ordinary six-weight bundle intact.
    """
    import re
    require(re.fullmatch(r'DISTRICT_[A-Z0-9_]+',host)
            and all(type(n) is int and n>=0 for n in (player,city,first)),'Invalid ceiling trial')
    lua=payload[LUA].decode().replace('\r\n','\n')
    gate='                    if pattern and precise then\n                        servicePolicy.priceCustomerSite(pattern,host.DistrictType)'
    signature='function servicePolicy.priceCustomerSite(pattern,host)'
    grade='    local single=pattern.gain==1'
    require(all(lua.count(k)==1 for k in (gate,signature,grade)),'Unknown customer pricing')
    # Keep gain=2 throughout. The code under test resolves all IDs before
    # changing any terms, so a failed lookup can use the regular path.
    replacement=f"""                    if pattern and precise then
                        local test=pattern.gain==2 and pid=={player} and cid=={city}
                            and host.DistrictType=='{host}' and Game.GetCurrentGameTurn()>={first}
                        if test then servicePolicy.priceCustomerSite(pattern,host.DistrictType,true) end
                        if test and pattern.weight==18 then
                            print('CSC_CEILING_TRIAL',Game.GetCurrentGameTurn(),pid,cid,host.DistrictType,
                                target.site.index,pattern.gain,pattern.weight)
                        else
                            servicePolicy.priceCustomerSite(pattern,host.DistrictType)
                        end"""
    lua=lua.replace(signature,signature[:-1]+',ceiling)').replace(grade,grade+' or ceiling==true')
    return {**payload,LUA:lua.replace(gate,replacement).encode()}


def exact_variant(payload,player,city,host,first):
    """Replay only. Keep the one-point terrain solution at the original price.

    The ordinary catalogue already covers either sign at one and a positive
    pair. The exact solver also needs negative pairs and both signs at three
    and four. Leave the existing six-weight definitions for supplier guards.
    No placement, amount, threshold, strategy or buyer forecast is authored
    by the test. The additional definitions cover one district family.
    """
    import re
    require(re.fullmatch(r'DISTRICT_[A-Z0-9_]+',host)
            and all(type(n) is int and n>=0 for n in (player,city,first)),'Invalid exact trial')
    sql = payload[SQL].decode().replace('\r\n','\n')
    marker = 'DROP TABLE CSC_AI_LiteServiceSiteRules;'
    require(sql.count(marker)==1,'Unknown price catalogue')
    extra = f"""
INSERT INTO CSC_AI_WeightedServiceSiteRules (Source, Rule, ModifierType, Amount, TilesRequired, SiteYield)
SELECT Source, REPLACE(Rule, 'SITE_WEIGHTED_', 'SITE_PRIORITY_'),
       ModifierType, Amount, TilesRequired, 'YIELD_CSC_AI_SITE_PRIORITY'
FROM CSC_AI_WeightedServiceSiteRules
WHERE Rule GLOB 'CSC_AI_SERVICE_SITE_WEIGHTED_{host}__*'
    AND ModifierType IN ('MODIFIER_CSC_VOC_TERRAIN', 'MODIFIER_CSC_VOC_FEATURE')
    AND (TilesRequired IN (3, 4) OR (TilesRequired = 2 AND Amount = -1))
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0);
"""
    lua = payload[LUA].decode().replace('\r\n','\n')
    gate = '                    if pattern and precise then'
    require(lua.count(gate)==1,'Unknown exact site gate')
    trial = f"""
                    -- Replay only. Price a copy so a missing catalogue
                    -- entry leaves the current signed expression untouched.
                    if precise and pattern and pattern.gain==1 and pattern.terms[1].id
                            and pid=={player} and cid=={city} and host.DistrictType=='{host}'
                            and Game.GetCurrentGameTurn()>={first} then
                        local proposal={{terms={{}},gain=1}}
                        local valid=true
                        for i,term in ipairs(pattern.terms) do
                            if not term.id or term.id:find('CSC_AI_SERVICE_SITE_WEIGHTED_',1,true)~=1 then
                                valid=false;break
                            end
                            proposal.terms[i]={{clue=term.clue,tiles=term.tiles,negative=term.negative}}
                        end
                        if valid then
                            servicePolicy.priceCustomerSite(proposal,host.DistrictType)
                            if proposal.weight==18 then
                                pattern.terms=proposal.terms
                                pattern.weight=proposal.weight
                                print('CSC_EXACT_PRICE_TRIAL',Game.GetCurrentGameTurn(),pid,cid,host.DistrictType,
                                    target.site.index,pattern.gain,pattern.weight)
                            end
                        end
                    end
"""
    return {**payload,LUA:lua.replace(gate,trial+gate).encode(),SQL:sql.replace(marker,extra+marker).encode()}


def peer_variant(payload,player,city,host,first):
    """Diagnostic only. Price two viable sites before an existing request.

    Start from the integrated release. Keep district strategy and building
    demand unchanged to isolate placement. The solver already permits at
    most one unit on each approved peer. Only reprice a two- or three-unit
    target, so the secondary site can receive at most six weighted points.
    """
    import re
    require(re.fullmatch(r'DISTRICT_[A-Z0-9_]+',host)
            and all(type(n) is int and n>=0 for n in (player,city,first)),'Invalid peer trial')
    lua = payload[LUA].decode().replace('\r\n','\n')
    gate = '                    if pattern and precise then'
    require(lua.count(gate)==1,'Unknown price gate')
    trial = f"""
                    -- Replay only. Test a valid tie between customers of
                    -- the same working seller. No target plot is specified.
                    if workshop==0 and pattern and not precise and target.priority==6
                            and pattern.gain>=2 and pattern.gain<=3
                            and pid=={player} and cid=={city} and host.DistrictType=='{host}'
                            and Game.GetCurrentGameTurn()>={first} then
                        local plans=snapshot.links and snapshot.links[host.Index]
                        local plan=plans and plans[target.site.index]
                        local safe,shared=plan and plan.working,false
                        for _,row in ipairs(rows) do
                            if row~=target and row.owned then
                                local other=ordinaryAdjacency(row,ui,pid,cid,host.Index)
                                if not other or not noWorse(yields,other) then safe=false end
                                if row.sharedPoint then
                                    shared=true
                                    local peer=plans and plans[row.site.index]
                                    if not peer or not peer.working or not plan
                                            or peer.source~=plan.source then safe=false end
                                end
                            end
                        end
                        if safe and shared then
                            servicePolicy.priceCustomerSite(pattern,host.DistrictType)
                            print('CSC_PEER_TRIAL',Game.GetCurrentGameTurn(),pid,cid,host.DistrictType,
                                target.site.index,pattern.gain,pattern.weight or 0)
                        end
                    end
"""
    return {**payload,LUA:lua.replace(gate,trial+gate).encode()}


def variant(payload,player,city,host,first,scale,*,weighted=False):
    import re
    require(re.fullmatch(r'DISTRICT_[A-Z0-9_]+',host) and scale in (1,3,6,12,18)
            and all(type(n) is int and n>=0 for n in (player,city,first)),'Invalid pilot')
    data=dict(payload)
    data[SQL]+=RULES.format(host=host,scale=1 if weighted else scale).encode()
    if weighted:
        data[SQL]+=WEIGHT.format(host=host,scale=scale).encode()
    lua=data[LUA].decode().replace('\r\n','\n')
    gate='                    if pattern and (not best or target.priority>best.rank or'
    marker='            local hash=DB.MakeHash(id)\n            if not patternIds[hash]'
    require(lua.count(gate)==1 and lua.count(marker)==1,'Unknown customer code')
    grade=(GRADE.replace('MAX_SCALE',str(scale)).replace('MAX_POINTS','18' if weighted else '12')
           .replace('TEST_PLAYER',str(player))
           .replace('TEST_CITY',str(city)).replace('TEST_HOST',host).replace('FIRST_TURN',str(first)))
    # Calibrate against the ordinary expression even if the source already
    # includes the production pricing pass. Only the diagnostic can reprice it.
    lua=lua.replace('servicePolicy.priceCustomerSite(pattern,host.DistrictType)', 'do end')
    lua=lua.replace(gate,grade+gate).replace(marker,"            if pattern.trial then id=id..'_TRIAL' end\n"+marker)
    data[LUA]=lua.encode()
    return data
