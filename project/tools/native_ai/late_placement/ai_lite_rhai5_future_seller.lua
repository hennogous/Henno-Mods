-- Saved replay only. Test whether Civ includes a future producer when
-- deciding to finish a Quarter that RHAI5 has already placed. The paired
-- control has identical SQL, district preferences and legal building bids.
do
    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or district:IsComplete() or district:IsPillaged()
                or ring.baseWorking==0 or #ring.hosts==0 then return end
        local rows=investments[profile.district.Index] or {}
        local sellers=operatingBuyers(rows,ring,player:GetID())
        if not next(sellers) then return end
        local plot=Map.GetPlot(district:GetX(),district:GetY())
        for _,row in ipairs(rows) do
            local b=row.building
            if row.role=='producer' and row.stage==2 and sellers[b.Index]
                    and not city:GetBuildings():HasBuilding(b.Index) then
                -- The district has yet to grant the river flag. Project
                -- that flag from the actual site, never other prerequisites.
                local eligible=true
                local parents=prerequisites[b.Index]
                if parents then
                    eligible=false
                    for _,ix in ipairs(parents) do
                        if city:GetBuildings():HasBuilding(ix) or
                                (GameInfo.Buildings[ix].BuildingType=='BUILDING_CSC_BAKERS_RIVER_ACCESS'
                                 and plot:IsRiver()) then eligible=true;break end
                    end
                end
                local tech=b.PrereqTech and GameInfo.Technologies[b.PrereqTech]
                local civic=b.PrereqCivic and GameInfo.Civics[b.PrereqCivic]
                local current=snapshot.futureSeller
                if eligible and (not tech or player:GetTechs():HasTech(tech.Index))
                        and (not civic or player:GetCulture():HasCivic(civic.Index))
                        and (not current or b.BuildingType<current.building) then
                    snapshot.futureSeller={building=b.BuildingType,plot=plot:GetIndex(),merit=-4}
                end
            end
        end
    end

    -- An immediately buildable partner always gets the one local signal.
    -- Only an otherwise idle slot carries this forecast. The usual writer
    -- removes it on the next review that finds no qualifying transaction.
    local ready=servicePolicy.readyBuyer
    function servicePolicy.readyBuyer(city,pid,snapshot)
        ready(city,pid,snapshot)
        if not snapshot.readyProducer then snapshot.readyProducer=snapshot.futureSeller end
    end
end
