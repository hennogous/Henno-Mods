"""Short matched customer-placement experiment, independent of CE.

The generated overlay is diagnostic only. Limit both the start turn and
the observed city so other players retain the exact pinned policy. The site
is still chosen by Lite's ordinary solver. No plot ID enters this treatment.
"""
from driver import require
from rhai5_delivery import LUA, SQL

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

def closing_seller_variant(payload,player,city,first):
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


def exchange_variant(payload,player,city,host,first):
    """Test a one-point gap when the actual sale would repay that same yield.

    The only hand-picked inputs are the experiment window and city. Reuse
    the gameplay catalogue and the release's native buyer eligibility. No
    bonus for promised currency, a hypothetical Service or other cities.
    """
    import re
    require(re.fullmatch(r'DISTRICT_[A-Z0-9_]+',host)
            and all(type(n) is int and n>=0 for n in (player,city,first)),'Invalid exchange trial')
    lua = payload[LUA].decode().replace('\r\n','\n')
    marker = '    function servicePolicy.finishBuildings(city,pid,turn,snapshot)'
    pricing = '                            if row~=target and (row.sharedPoint or (row.owned and not dominates)) then'
    veto = 'if better and strictly and not destroys then'
    require(all(lua.count(k)==1 for k in (marker,pricing,veto)),'Unknown admission or pricing code')
    helper = """
    -- Replay only. The site solver already excludes resource tiles. Require
    -- one ordinary point on the proposed site and a same-city sale capable
    -- of replacing the exact lost yield. Retain the native land cost and
    -- require two additional projected units on an improved site. This
    -- conservative test does not estimate the value of a specific Farm.
    function servicePolicy.repaidGap(city,pid,host,snapshot,target,row,yields,other)
        if not target.ready or not row.owned or not other or row.priority then return false end
        local total,loss,kind=0,0
        for _,id in ipairs(ordinaryYields) do
            local delta=other[id]-yields[id]
            if delta<0 then return false end
            if delta>0 then kind=id;loss=loss+delta end
            total=total+other[id]
        end
        if total~=2 or loss~=1 then return false end
        local site={host=host.Index,plot=target.site.index,admitted=true,confident=true}
        local plan=snapshot.links[site.host] and snapshot.links[site.host][site.plot]
        if not plan or plan.seller~=city:GetID() or plan.queuedSeller then return false end
        local buyer=futureBuyer(city,pid,{actualCustomer=site,links=snapshot.links})
        if not buyer then return false end
        local q=Map.GetPlotByIndex(plan.source)
        for deal in GameInfo.CSC_BuildingTransactions() do
            if deal.SpatialRule=='ADJACENT_OWNED' and deal.QuantityKind=='PARTNER_POPULATION'
                    and deal.PartnerBuildingType==buyer and
                    operating(city:GetBuildings(),GameInfo.Buildings[deal.SourceBuildingType],q) then
                local units,matched=0,0
                for leg in GameInfo.CSC_BuildingTransactionYields() do
                    if leg.TransactionId==deal.TransactionId then
                        local n=math.floor(city:GetPopulation()*deal.QuantityAmount*leg.AmountPerUnit)
                        units=units+n
                        if leg.YieldType==kind then matched=matched+n end
                    end
                end
                local buffer=target.site.plot:GetImprovementType()>=0 and 2 or 1
                if matched>=loss and units>=loss+buffer then
                    print('CSC_EXCHANGE_TRIAL',Game.GetCurrentGameTurn(),pid,city:GetID(),
                        deal.TransactionId,kind,site.plot,row.site.index,city:GetPopulation())
                    return true
                end
            end
        end
        return false
    end
"""
    match = f"""
                            local repaid=workshop==0 and host.DistrictType=='{host}' and
                                pid=={player} and cid=={city} and Game.GetCurrentGameTurn()>={first} and
                                row~=target and not dominates and
                                servicePolicy.repaidGap(city,pid,host,snapshot,target,row,yields,other)
"""
    lua=lua.replace(marker,helper+marker).replace(pricing,match+pricing.replace(
        'not dominates','not dominates and not repaid')).replace(veto,'if better and strictly and not destroys and not repaid then')
    return {**payload,LUA:lua.encode()}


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
