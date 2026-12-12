-- Replay only. Observe RHAI5's own cost for covering the watched deposit
-- before a winner is chosen. The Workshop calls this for competing sites
-- too, so a saved supplier can have a measured cost in both arms.
local originalOverCost=RH_DPL.OverCost
local seen={}
RH_DPL.OverCost=function(context,plot,resource,improvement,hidden)
    local cost,description=originalOverCost(context,plot,resource,improvement,hidden)
    if context.ePlayer==observedOwner and plot:GetIndex()==observedMaterialPlot then
        local turn=Game.GetCurrentGameTurn()
        local key=table.concat({turn,resource or '-',improvement or '-',cost,description},'|')
        if not seen[key] then
            seen[key]=true
            print('CSC_WORKSHOP_MATERIAL_COST',turn,observedOwner,observedMaterialPlot,
                resource or '-',improvement or '-',cost,description)
        end
    end
    return cost,description
end
