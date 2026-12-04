-- Native plot placement can admit a rival civilization's replacement before
-- the stock queue checks its faction. Resolve the real district family for
-- site guidance without requiring the district to be producible this turn.
local availableByPlayer={}
function servicePolicy.nativeDistrictType(pid,district)
    local types=availableByPlayer[pid]
    if not types then
        -- Civilization and inherited leader traits are fixed for the seat.
        -- Cache the selected family types for this loaded game only.
        local traits,unique={},{}
        local config=PlayerConfigurations and PlayerConfigurations[pid]
        if config then
            local civ,leader=config:GetCivilizationTypeName(),config:GetLeaderTypeName()
            for row in GameInfo.CivilizationTraits() do
                if row.CivilizationType==civ then traits[row.TraitType]=true end
            end
            local visited={}
            while leader and not visited[leader] do
                visited[leader]=true
                for row in GameInfo.LeaderTraits() do
                    if row.LeaderType==leader then traits[row.TraitType]=true end
                end
                local def=GameInfo.Leaders[leader]
                leader=def and def.InheritFrom
            end
            for def in GameInfo.Districts() do
                local parent=replacements[def.Index]
                if parent and (not def.TraitType or def.TraitType=='' or traits[def.TraitType]) then
                    -- Multiple replacements for one seat leave the early
                    -- policy without a unique native type to protect.
                    if unique[parent]~=nil then unique[parent]=false else unique[parent]=def.Index end
                end
            end
        end
        types={traits=traits,unique=unique}
        availableByPlayer[pid]=types
    end
    if district.TraitType and district.TraitType~='' and not types.traits[district.TraitType] then return false end
    local family=replacements[district.Index] or district.Index
    local chosen=types.unique[family]
    return chosen==nil or chosen==district.Index
end
