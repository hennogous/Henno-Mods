-- Diagnostic policy for the interval after RHAI5 places a Quarter.
-- Its aged-foundation switch covers a fixed set of vanilla districts.
-- Reuse Lite's existing player-wide Districts interest for a viable
-- unfinished Quarter. It can affect another city, so measure new starts
-- alongside this foundation's score, contract and progress.
do
    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or district:IsComplete() or district:IsPillaged()
                or ring.baseWorking==0 then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        local pid=player:GetID()
        local q=profile.district
        for _,plot in ipairs(ring.hosts) do
            local kind=plot:GetDistrictType()
            for _,row in ipairs(investments[q.Index] or {}) do
                if row.role=='customer' and row.stage<=3
                        and (row.host==kind or row.host==replacements[kind]) then
                    local partner=Cities.GetPlotPurchaseCity(plot)
                    local host=partner and partner:GetOwner()==pid and partner:GetDistricts():GetDistrict(kind)
                    if host and host:IsComplete() and not host:IsPillaged()
                            and host:GetX()==plot:GetX() and host:GetY()==plot:GetY()
                            and canCityProduce(ui,snapshot,pid,city:GetID(),q.Hash) then
                        -- One matching host suffices. The shared request
                        -- expires after 12 turns unless another ordinary
                        -- review renews it. No order or new plot bid here.
                        servicePolicy.wantDistrict(player,city,turn,q.DistrictType)
                        print('CSC_LITE_RESUME_INTEREST',turn,pid,city:GetID(),q.DistrictType)
                        return
                    end
                end
            end
        end
    end
end
