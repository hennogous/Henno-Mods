-- AI Lite's city-attached building trial. The shared producer selector finds
-- an operating buyer. Look in the opposite direction for a missing Stage 2
-- customer building whose seller and Base already operate next door. Choose
-- at most one building for this city's next stock production comparison.
servicePolicy.cityBuildingValue=true
local customerBuildings={}
for quarter,rows in pairs(investments) do
    for _,r in ipairs(rows) do
        if r.role=='customer' and r.stage==2 then
            customerBuildings[r.host]=customerBuildings[r.host] or {}
            table.insert(customerBuildings[r.host],{quarter=quarter,building=r.building})
        end
    end
end

local function hasTradingSeller(host,pid,row,snapshot)
    local ix=row.building.Index
    local direct=sellerForBuyer[ix] or {}
    local inherited=sellerForBuyer[baseBuilding[ix]] or {}
    for direction=0,5 do
        local q=Map.GetAdjacentPlot(host:GetX(),host:GetY(),direction)
        if q and q:GetOwner()==pid and q:GetDistrictType()==row.quarter then
            local city=Cities.GetPlotPurchaseCity(q)
            local d=city and city:GetDistricts():GetDistrict(row.quarter)
            if d and city:GetOwner()==pid and d:IsComplete() and not d:IsPillaged()
                    and d:GetX()==q:GetX() and d:GetY()==q:GetY() then
                local buildings=city:GetBuildings()
                for _,source in ipairs(investments[row.quarter]) do
                    local seller=source.building.Index
                    if source.role=='producer' and source.stage==2
                            and (direct[seller] or inherited[seller] or direct[baseBuilding[seller]] or inherited[baseBuilding[seller]])
                            and buildings:HasBuilding(seller) and not buildings:IsPillaged(seller)
                            and buildings:GetBuildingLocation(seller)==q:GetIndex() then
                        if inspectRing(q,profiles[row.quarter],pid,snapshot,false).baseWorking>0 then return true end
                    end
                end
            end
        end
    end
    return false
end

function servicePolicy.readyBuyer(city,pid,snapshot)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    local buildings=city:GetBuildings()
    -- The gameplay city collection exposes zero-based district slots,
    -- including the City Center where the Granary is built.
    local districts=city:GetDistricts()
    for i=0,districts:GetNumDistricts()-1 do
        local host=districts:GetDistrictByIndex(i)
        if host and host:IsComplete() and not host:IsPillaged() then
            local kind=host:GetType()
            local function consider(rows)
                for _,r in ipairs(rows or {}) do
                    local b=r.building
                    local best=snapshot.readyProducer
                    -- Eight is the selector's existing rank for a direct
                    -- Stage 2 building. It orders mutually exclusive local
                    -- signals; the native adjustment itself is in yield units.
                    if (not best or best.merit<8 or (best.merit==8 and b.BuildingType<best.building))
                            and not buildings:HasBuilding(b.Index)
                            and canCityProduce(ui,snapshot,pid,city:GetID(),b.Hash)
                            and hasTradingSeller(host,pid,r,snapshot) then
                        snapshot.readyProducer={merit=8,building=b.BuildingType,
                            plot=Map.GetPlot(host:GetX(),host:GetY()):GetIndex()}
                    end
                end
            end
            consider(customerBuildings[kind])
            if replacements[kind] then consider(customerBuildings[replacements[kind]]) end
        end
    end
end
print('CSC_LITE_CITY_BUILDING_RULES')
