-- Workshop repair test. Reuse the single local private forecast for a
-- pillaged producer whose buyer and Base are working. A damaged parent
-- can block a later exchange even when nobody buys from the parent.
-- The normal queue decides whether repair is legal and what to work on.
do
    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or not district:IsComplete() or district:IsPillaged()
                or ring.baseWorking==0 or #ring.hosts==0 then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        local pid=player:GetID()
        local rows=investments[profile.district.Index] or {}
        local stock=city:GetBuildings()
        local sellers
        for _,r in ipairs(rows) do
            local b=r.building
            if r.role=='producer' and r.stage<=3 and stock:HasBuilding(b.Index)
                    and stock:IsPillaged(b.Index) then
                local site=Map.GetPlot(district:GetX(),district:GetY()):GetIndex()
                if stock:GetBuildingLocation(b.Index)==site then
                    -- Only inspect trading partners if damage actually exists.
                    sellers=sellers or operatingBuyers(rows,ring,pid)
                    local direct=sellers[b.Index]
                    local parent=false
                    if not direct then
                        for _,other in ipairs(rows) do
                            local ix=other.building.Index
                            if other.role=='producer' and other.stage<=3 and sellers[ix]
                                    and stock:HasBuilding(ix) and stock:IsPillaged(ix) then
                                for _,needed in ipairs(prerequisites[ix] or {}) do
                                    if needed==b.Index then parent=true;break end
                                end
                            end
                        end
                    end
                    if (direct or parent) and canCityProduce(ui,snapshot,pid,city:GetID(),b.Hash) then
                        -- Local ranks only. A direct restoration takes the slot
                        -- ahead of a new Stage 2 trade (8), then a prerequisite.
                        -- Both use the saved +48 producer amount in native play.
                        local merit=direct and 10 or 9
                        local best=snapshot.readyProducer
                        if not best or best.merit<merit or (best.merit==merit and b.BuildingType<best.building) then
                            snapshot.readyProducer={merit=merit,building=b.BuildingType,plot=site}
                        end
                    end
                end
            end
        end
    end
end
