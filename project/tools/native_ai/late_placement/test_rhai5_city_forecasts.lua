-- Two Quarters share a city. A customer can be on its own side
-- of the border. Fixtures deliberately use a unique buyer on a
-- replacement host and a later sale with a producer prerequisite.
-- Mask bits vary ownership, completion, damage, supply, built items
-- and legality. Reuse the same city objects between reviews so stale
-- property switches and repeated attachments surface in the assertions.
function values(rows)
    return function()
        local i=0
        return function()i=i+1; return rows[i] end
    end
end
function val(v)return function()return v end end
function props(obj)
    obj.GetProperty=function(o,k)if o[k]~=nil then return o[k] end end
    obj.SetProperty=function(o,k,v)o[k]=v end
    return obj
end
function makeKind(i,name) return {Index=i,Hash=i,BuildingType=name} end
local b={}
for i,name in ipairs({'Mill','Bakery','Shop','OrdinaryBuyer','Buyer','Market','Light'}) do
    local row=makeKind(i,name)
    b[i]=row
    b[name]=row
end
function link(s,t)return {SpatialRule='ADJACENT_OWNED',SourceBuildingType=s,PartnerBuildingType=t}end
GameInfo={Buildings=b,CSC_BuildingTransactions=values({
    link('Mill','OrdinaryBuyer'),link('Bakery','Market'),link('Shop','Light')}),
    BuildingReplaces=values({{ReplacesBuildingType='OrdinaryBuyer',CivUniqueBuildingType='Buyer'}})}
replacements={[7]=4}
function include(name)assert(name=='CSC_AI_EconomyFacts')end
CSC_AI_EconomyFacts={ServiceCatalogue=val({replacements={Buyer='OrdinaryBuyer'},byProducer={}})}
prerequisites={[2]={1}}
function item(role,stage,host,i)return {role=role,stage=stage,host=host,building=b[i]}end
investments={
    [1]={item('producer',2,1,1),item('producer',3,1,2),item('customer',2,4,5),item('customer',3,5,6)},
    [2]={item('customer',2,6,7),item('producer',2,2,3)}}
profiles={[1]={district={Hash=11,Index=1}},[2]={district={Hash=12,Index=2}}}
Game={GetCurrentGameTurn=val(10)}
player={GetID=val(1)}
function district(i,kind)
    return props({GetX=val(i),GetY=val(0),GetOwner=val(1),GetType=val(kind),
        GetDistrictType=val(kind),GetIndex=val(i),
        IsComplete=function()return not incomplete[i]end,
        IsPillaged=function()return damaged[i]end})
end
plots={[0]=district(0,0),district(1,1),district(2,2),district(3,7),district(4,5),district(5,6),district(6,0)}
function town(id)
    local city=props({GetOwner=val(1),GetID=val(id),GetX=val(id==1 and 0 or 6),GetY=val(0)})
    city.GetDistricts=function()
        return {GetDistrict=function(_,kind)
            for i=1,5 do if owner[i]==id and plots[i]:GetType()==kind then return plots[i] end end
        end,GetNumDistricts=val(5),GetDistrictByIndex=function(_,i)if owner[i+1]==id then return plots[i+1]end end}
    end
    city.GetBuildings=function()
        return {HasBuilding=function(_,ix)return owner[location[ix]]==id and present[ix]end,
            IsPillaged=function(_,ix)return pillaged[ix]end,
            GetBuildingLocation=function(_,ix)return location[ix]end}
    end
    city.AttachModifierByID=function(o,rule)
        assert(not o[rule..'_BOUND'],'attached twice')
    end
    return city
end
towns={town(1),town(2)}
location={1,1,2,3,3,4,5}
Map={GetPlot=function(x,y)return plots[x]end,GetPlotByIndex=function(x)return plots[x]end,
    GetAdjacentPlot=function(x,y,dir)if dir==0 then return plots[x==5 and 2 or 1] end end}
Cities={GetPlotPurchaseCity=function(plot)return towns[owner[plot:GetIndex()]] end}
ExposedMembers={CSC_Adjacency={CanProduceItem=val(true)}}
function canCityProduce(ui,snapshot,pid,id,hash)
    if hash>=11 then return not blocked[hash] end
    return owner[location[hash]]==id and not present[hash] and not blocked[hash]
        and (hash~=2 or present[1])
end
function inspectRing(q)
    local i=q:GetIndex()
    return {baseWorking=supply[i],hosts=i==1 and {plots[3],plots[4]} or {plots[5]}}
end
function noop()end
print=noop
Players={[1]=player}
servicePolicy={advanceChain=noop,clear=noop,requestInvestments=noop}
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    if city~=towns[1] then return end
    for i=1,2 do
        local index=reverse and 3-i or i
        if servicePolicy.offerLocalTrades then
            -- Run the same dispatcher as a live city, including its
            -- working-supply gate. The archived control wrapped advanceChain.
            reviewIndustry(city,pid,turn,index,profiles[index],snapshot)
        else
            servicePolicy.advanceChain(city,player,turn,profiles[index],inspectRing(plots[index]),plots[index],snapshot)
        end
    end
end
function exercise(mask,other,backwards,withGrade)
    reverse=backwards
    local function flag(i)return math.floor(mask/2^i)%2==1 end
    owner={1,1,flag(0) and 2 or 1,1,1}
    incomplete={flag(1),flag(2)}
    damaged={flag(3),false,flag(4)}
    supply={flag(5) and 0 or 1,flag(6) and 0 or 1}
    present={flag(7),flag(7) and flag(8),flag(9),false,flag(10),flag(11),flag(12)}
    blocked={[5]=flag(13),[11]=flag(14),[1]=flag(15)}
    pillaged={[5]=flag(16),[1]=flag(17)}
    local city=towns[other and 2 or 1]
    local center=plots[city:GetX()]
    -- This fixture substitutes the city survey. The archived planner
    -- wrapped it, while the current pipeline calls these two phases explicitly.
    local snapshot={}
    if servicePolicy.readBuildingPlan then servicePolicy.readBuildingPlan(center,1,snapshot) end
    servicePolicy.review(city,center,1,10,snapshot,{})
    if servicePolicy.selectBuildings then servicePolicy.selectBuildings(city,center,1,10,snapshot) end
    local a=center.CSC_AI_LITE_READY_BUILDING
    local b=center.CSC_AI_LITE_SECOND_READY_BUILDING
    for _,name in ipairs({'Mill','Bakery','Shop','Buyer','Light','Market'})do
        assert(((center['CSC_AI_READY_'..name] or 0)>=1)==(a==name or b==name),'stale '..name)
    end
    if withGrade then
        return (a or '-')..':'..(a and center['CSC_AI_READY_'..a] or 0)..'/'..
               (b or '-')..':'..(b and center['CSC_AI_READY_'..b] or 0)
    end
    return (a or '-')..'/'..(b or '-')
end
