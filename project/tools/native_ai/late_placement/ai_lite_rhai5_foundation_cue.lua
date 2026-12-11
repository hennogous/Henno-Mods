-- Diagnostic only. Does an adjacency forecast still enter the district
-- comparison after RHAI5 has placed the Quarter? Reuse a private +6 per
-- neighbor from the existing catalogue. No construction or purchase order.
do
    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or district:IsComplete() or district:IsPillaged()
                or ring.baseWorking==0 or #ring.hosts==0 then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        local pid=player:GetID()
        local q=profile.district
        if not ui or not ui.CanProduceItem or not canCityProduce(ui,snapshot,pid,city:GetID(),q.Hash) then return end
        local rows=investments[q.Index] or {}
        local sellers=operatingBuyers(rows,ring,pid)
        for _,row in ipairs(rows) do
            if row.role=='producer' and row.stage==2 and sellers[row.building.Index] then
                local center=Map.GetPlot(city:GetX(),city:GetY())
                -- reviewCity withdraws the previous placement signal for
                -- each founded type before calling advanceChain. Publish
                -- through the same writer so completion, lost supply and
                -- ownership changes all use its usual cleanup. No target
                -- is logged as a new proposal. Check for relocation in
                -- the paired survey, since this clue can match other tiles.
                pairPolicy.update(city,center,pid,profile,{rules={'P_ANY_DISTRICT'}},
                    turn,'CSC_AI_LOCAL_CUE_OWNER')
                print('CSC_LITE_FOUNDATION_CUE',turn,pid,city:GetID(),q.DistrictType)
                return
            end
        end
    end
end
