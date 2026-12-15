-- Replay diagnostics only. Use Lite's gameplay legality check and the UI's
-- native adjacency preview so pantheons, unique districts and other loaded
-- bonuses contribute naturally. Terrain counts help explain a score. They
-- never add a second bonus. Keep all private planning yields separate.
local district=assert(GameInfo.Districts[kind])
local ui=assert(ExposedMembers.CSC_Adjacency)
local ordinary={'YIELD_FOOD','YIELD_PRODUCTION','YIELD_GOLD','YIELD_SCIENCE','YIELD_CULTURE','YIELD_FAITH'}
local last={}
local function survey()
    local city=CityManager.GetCity(pid,cid)
    if not city then return end
    local now={}
    for dy=-3,3 do
        for dx=-3,3 do
            local p=Map.GetPlotXYWithRangeCheck(city:GetX(),city:GetY(),dx,dy,3)
            local owner=p and p:GetOwner()==pid and Cities.GetPlotPurchaseCity(p)
            if owner and owner:GetID()==cid and p:GetDistrictType()<0 and p:CanHaveDistrict(district.Index,pid,cid) then
                local index=p:GetIndex()
                local read=ui.GetDistrictAdjacency(pid,cid,index,district.Index)
                local y=read.yields or {}
                local mountains,woods,quarters=0,0,0
                for dir=0,5 do
                    local n=Map.GetAdjacentPlot(p:GetX(),p:GetY(),dir)
                    if n then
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
                now[index]=table.concat(row,'\t')
            end
        end
    end
    local turn=Game.GetCurrentGameTurn()
    for i,details in pairs(now) do
        if last[i]~=details then print('CSC_CUSTOMER_ALTERNATIVE',turn,pid,cid,kind,i,details) end
    end
    for i in pairs(last) do
        if not now[i] then print('CSC_CUSTOMER_ALTERNATIVE_END',turn,pid,cid,kind,i) end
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
