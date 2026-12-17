-- Replay diagnostics only. Use Lite's gameplay legality check and the UI's
-- native adjacency preview so pantheons, unique districts and other loaded
-- bonuses contribute naturally. Terrain counts help explain a score. They
-- never add a second bonus. Keep all private planning yields separate.
local district=assert(GameInfo.Districts[kind])
local ui=assert(ExposedMembers.CSC_Adjacency)
local ordinary={'YIELD_FOOD','YIELD_PRODUCTION','YIELD_GOLD','YIELD_SCIENCE','YIELD_CULTURE','YIELD_FAITH'}
local last,lastAppeal={},{}
-- Batch replays compare the cost of sparing a deposit across cities. Save
-- the terrain and feature counts available to Lite's signed solver. Include
-- revealed frontier competitors, whose private bonus may change on purchase.
-- These extra columns are absent from ordinary single-city replays.
local function describeSite(p)
    local parts={}
    local resource=GameInfo.Resources[p:GetResourceType()]
    local imp=GameInfo.Improvements[p:GetImprovementType()]
    local vision=PlayersVisibility[pid]
    for dir=0,5 do
        local n=Map.GetAdjacentPlot(p:GetX(),p:GetY(),dir)
        if n and vision:IsRevealed(n:GetX(),n:GetY()) then
            local f=GameInfo.Features[n:GetFeatureType()]
            parts[#parts+1]=GameInfo.Terrains[n:GetTerrainType()].TerrainType
            if f then parts[#parts+1]=f.FeatureType end
            if n:GetDistrictType()>=0 then parts[#parts+1]='ANY_DISTRICT' end
        elseif n then parts[#parts+1]='unknown' end
    end
    table.sort(parts)
    return table.concat({p:GetOwner(),resource and resource.ResourceType or '-',
        imp and imp.ImprovementType or '-',tostring(p:IsRiver()),table.concat(parts,',')},'|')
end
local function survey()
    local city=CityManager.GetCity(pid,cid)
    if not city then return end
    local now={}
    for dy=-3,3 do
        for dx=-3,3 do
            local p=Map.GetPlotXYWithRangeCheck(city:GetX(),city:GetY(),dx,dy,3)
            local owner=p and p:GetOwner()==pid and Cities.GetPlotPurchaseCity(p)
            local frontier=detailed and p and p:GetOwner()<0 and not p:IsImpassable()
                and PlayersVisibility[pid]:IsRevealed(p:GetX(),p:GetY())
            if ((owner and owner:GetID()==cid) or frontier) and p:GetDistrictType()<0 and p:CanHaveDistrict(district.Index,pid,cid) then
                local index=p:GetIndex()
                local read=ui.GetDistrictAdjacency(pid,cid,index,district.Index)
                local y=read.yields or {}
                local mountains,woods,quarters=0,0,0
                for dir=0,5 do
                    local n=Map.GetAdjacentPlot(p:GetX(),p:GetY(),dir)
                    if n and (not detailed or PlayersVisibility[pid]:IsRevealed(n:GetX(),n:GetY())) then
                        local terrain=GameInfo.Terrains[n:GetTerrainType()]
                        if terrain and (terrain.Mountain==true or terrain.Mountain==1) then mountains=mountains+1 end
                        if n:GetFeatureType()==GameInfo.Features.FEATURE_FOREST.Index then woods=woods+1 end
                        local host=GameInfo.Districts[n:GetDistrictType()]
                        if host and host.DistrictType:match('^DISTRICT_CSC_.+_QUARTER$') then quarters=quarters+1 end
                    end
                end
                local row={mountains,woods,quarters,tostring(read.available)}
                for _,key in ipairs(ordinary) do row[#row+1]=tostring(y[key]) end
                row[#row+1]=tostring(y.YIELD_CSC_AI_CUSTOMER_SITE)
                row[#row+1]=tostring(y.YIELD_CSC_AI_PLACEMENT)
                if y.YIELD_CSC_AI_SITE_TRIAL then row[#row+1]=tostring(y.YIELD_CSC_AI_SITE_TRIAL) end
                if y.YIELD_CSC_AI_SITE_PRIORITY then row[#row+1]=tostring(y.YIELD_CSC_AI_SITE_PRIORITY) end
                if detailed then
                    row[#row+1]=describeSite(p)
                    -- Replay only. Appeal can change when a neighboring
                    -- improvement or district arrives. Keep its own change
                    -- log so the existing geometry columns stay comparable.
                    -- The native effect accepts nonnegative thresholds,
                    -- but an actual negative observation still matters.
                    if p.GetAppeal then
                        local appeal=p:GetAppeal()
                        if type(appeal)=='number' and lastAppeal[index]~=appeal then
                            print('CSC_CUSTOMER_APPEAL',Game.GetCurrentGameTurn(),pid,cid,kind,index,appeal)
                            lastAppeal[index]=appeal
                        end
                    end
                end
                now[index]=table.concat(row,'\t')
            end
        end
    end
    local turn=Game.GetCurrentGameTurn()
    for i,details in pairs(now) do
        if last[i]~=details then print('CSC_CUSTOMER_ALTERNATIVE',turn,pid,cid,kind,i,details) end
    end
    for i in pairs(last) do
        if not now[i] then
            lastAppeal[i]=nil
            print('CSC_CUSTOMER_ALTERNATIVE_END',turn,pid,cid,kind,i)
        end
    end
    last=now
end
local function report()
    local ok,err=pcall(survey)
    if not ok then print('CSC_ALTERNATIVES_FAULT',Game.GetCurrentGameTurn(),tostring(err)) end
end
report()
GameEvents.OnGameTurnStarted.Add(report)
print('CSC_ALTERNATIVES_READY')
