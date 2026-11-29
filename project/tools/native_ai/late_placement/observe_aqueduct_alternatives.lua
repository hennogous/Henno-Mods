-- Historical diagnostic at a saved turn. The caller prepends AI Lite's ordinary
-- city map reader. Show what each Aqueduct could legally occupy, whether another
-- supplied Quarter also needs that footprint, and which clues Civ can distinguish.
-- This code registers no events and changes no property or build order.
pairPolicy={guardFrontier=true,vocabulary=true}
servicePolicy={}
local function soleMaterial(p,pid,cache)
    local resource=p:GetResourceType()
    if p:GetOwner()~=pid or not visibleResource(Players[pid],resource,cache) then return false end
    for dir=0,5 do
        local q=Map.GetAdjacentPlot(p:GetX(),p:GetY(),dir)
        local profile=q and profiles[q:GetDistrictType()]
        if profile and q:GetOwner()==pid and (profile.resources[resource] or profile.specialty[resource]) then
            local base,spec=0,0
            for i=0,5 do
                local n=Map.GetAdjacentPlot(q:GetX(),q:GetY(),i)
                if n and n:GetOwner()==pid and n:GetDistrictType()<0
                        and PlayersVisibility[pid]:IsRevealed(n:GetX(),n:GetY())
                        and visibleResource(Players[pid],n:GetResourceType(),cache) then
                    if profile.resources[n:GetResourceType()] then base=base+1 end
                    if profile.specialty[n:GetResourceType()] then spec=spec+1 end
                end
            end
            if (profile.resources[resource] and base==1) or
                    (profile.specialty[resource] and base>0 and spec==1) then return true end
        end
    end
    return false
end
local a=GameInfo.Districts.DISTRICT_AQUEDUCT
local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
for _,case in ipairs({{1,'LOC_CITY_NAME_NAPATA',2454},{2,'LOC_CITY_NAME_STAVANGER',1229}}) do
    local pid,name,target=case[1],case[2],case[3]
    for _,city in Players[pid]:GetCities():Members() do
        if city:GetName()==name then
            local snap=citySites(city,pid)
            local tile=Map.GetPlotByIndex(target)
            -- A sole Aqueduct footprint can still be a sound investment in
            -- a city short of housing. Record that competing need alongside
            -- the supply loss before considering any city-wide deduction.
            local center=Map.GetPlot(city:GetX(),city:GetY())
            local growth=city:GetGrowth()
            print('CSC_AQUEDUCT_HOUSING',Game.GetCurrentGameTurn(),name,city:GetPopulation(),
                growth and growth.GetHousing and growth:GetHousing() or '-',
                growth and growth.GetHousingFromWater and growth:GetHousingFromWater() or '-',
                tostring(center:IsFreshWater()))
            print('CSC_AQUEDUCT_CITY',Game.GetCurrentGameTurn(),pid,city:GetID(),name,target,
                tostring(ui and ui.CanProduceItem and ui.CanProduceItem(pid,city:GetID(),a.Hash)),
                tile:GetOwner(),tile:GetDistrictType(),tile:GetResourceType())
            for group,sites in ipairs({snap.candidates,snap.frontier,snap.coastalFrontier}) do
                for _,s in ipairs(sites) do
                    if s.plot:CanHaveDistrict(a.Index,pid,city:GetID()) then
                        local g=geometry(s,pid,snap.visibleResources)
                        local clues={}
                        for k,n in pairs(g.clues) do clues[#clues+1]=k..'='..n end
                        table.sort(clues)
                        print('CSC_AQUEDUCT_SITE',Game.GetCurrentGameTurn(),name,s.index,group,
                            tostring(soleMaterial(s.plot,pid,snap.visibleResources)),tostring(g.known),table.concat(clues,','))
                    end
                end
            end
        end
    end
end
print('CSC_AQUEDUCT_DONE',Game.GetCurrentGameTurn())
