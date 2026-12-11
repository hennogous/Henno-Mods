-- Short replay only. The controller supplies the historical player, city,
-- Quarter and plot. Read the city's entire legal radius, including neutral
-- deposits and the specific tile the city currently expects to gain by culture.
-- The sim's existing site clues, land ownership and production are left alone.
local classes={}
for row in GameInfo.TypeTags() do
    local quarter,kind=row.Tag:match('^CLASS_CSC_(.+)_([A-Z]+)$')
    local resource=GameInfo.Resources[row.Type]
    if resource and (kind=='BASE' or kind=='SPEC') then
        local name='DISTRICT_CSC_'..quarter..'_QUARTER'
        classes[name]=classes[name] or {BASE={},SPEC={}}
        classes[name][kind][resource.Index]=true
    end
end
local function revealed(actor,visibility,p)
    if not visibility:IsRevealed(p:GetX(),p:GetY()) then return end
    local res=GameInfo.Resources[p:GetResourceType()]
    if not res then return end
    local tech=res.PrereqTech and GameInfo.Technologies[res.PrereqTech]
    local civic=res.PrereqCivic and GameInfo.Civics[res.PrereqCivic]
    if tech and not actor:GetTechs():HasTech(tech.Index) then return end
    if civic and not actor:GetCulture():HasCivic(civic.Index) then return end
    return res.Index
end
local function survey(case,turn)
    local pid,cid,quarter,original=unpack(case)
    local city=CityManager.GetCity(pid,cid)
    if not city then print('CSC_LAYOUT_CITY_ABSENT',turn,pid,cid);return end
    local center=Map.GetPlot(city:GetX(),city:GetY())
    local target=center:GetProperty('CSC_AI_VOC_'..quarter..'_TARGET') or -1
    local culture=city:GetCulture()
    local nextPlot,wait=culture:GetNextPlot(),culture:GetTurnsUntilExpansion()
    local actor,vision=Players[pid],PlayersVisibility[pid]
    local district=GameInfo.Districts[quarter].Index
    local mapped=assert(classes[quarter])
    for dy=-3,3 do
        for dx=-3,3 do
            local p=Map.GetPlotXYWithRangeCheck(city:GetX(),city:GetY(),dx,dy,3)
            if p and not p:IsWater() and vision:IsRevealed(p:GetX(),p:GetY()) then
                local base,spec={},{}
                for dir=0,5 do
                    local near=Map.GetAdjacentPlot(p:GetX(),p:GetY(),dir)
                    if near and near:GetDistrictType()<0 then
                        local id=revealed(actor,vision,near)
                        if id and (mapped.BASE[id] or mapped.SPEC[id]) then
                            local entry=near:GetIndex()..':'..near:GetOwner()
                            if mapped.BASE[id] then base[#base+1]=entry end
                            if mapped.SPEC[id] then spec[#spec+1]=entry end
                        end
                    end
                end
                local index=p:GetIndex()
                if (#base>0 and #spec>0) or index==original or index==target then
                    local owner=p:GetOwner()
                    local assigned=owner==pid and Cities.GetPlotPurchaseCity(p)
                    print('CSC_LAYOUT_SITE',turn,pid,cid,quarter,index,owner,
                        assigned and assigned:GetID() or -1,p:GetDistrictType(),
                        tostring(p:CanHaveDistrict(district,pid,cid)),table.concat(base,','),
                        table.concat(spec,','),target,tostring(nextPlot),tostring(wait))
                end
            end
        end
    end
end
local previous
local function sample()
    local turn=Game.GetCurrentGameTurn()
    if turn==previous then return end
    previous=turn
    for _,case in ipairs(layoutCases) do survey(case,turn) end
    print('CSC_LAYOUT_SAMPLE',turn)
end
local function checked()
    local ok,reason=pcall(sample)
    if not ok then print('CSC_LAYOUT_FAULT',Game.GetCurrentGameTurn(),tostring(reason)) end
end
checked()
Events.TurnBegin.Add(checked)
print('CSC_LAYOUT_READY')
