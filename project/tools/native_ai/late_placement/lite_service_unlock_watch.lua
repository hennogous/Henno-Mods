-- Controller-only. Read the player's current path and progress for all
-- research gates in the loaded Service definitions. Leave queue ownership
-- and the choice of the next civic or technology entirely with the AI.
include('CSC_AI_EconomyFacts')
-- One read-only census while the save is still paused, before any
-- timed turns. A city's signed vocabulary keeps old bindings after a
-- property switches off. Count modifiers with a subject separately,
-- since the owner's active flag alone can stay true for all of them.
if GameEffects and GameEffects.GetModifierSubjectCount then
    local totals,applied={},{}
    for _,id in pairs(GameEffects.GetModifiers()) do
        local definition=GameEffects.GetModifierDefinition(id)
        local name=definition and definition.Id
        local sign=type(name)=='string' and name:match('^CSC_AI_VOC_.-__([A-Z])_')
        if sign then
            totals[sign]=(totals[sign] or 0)+1
            if GameEffects.GetModifierActive(id) and GameEffects.GetModifierSubjectCount(id)>0 then
                applied[sign]=(applied[sign] or 0)+1
            end
        end
    end
    for _,sign in ipairs({'F','X','B','P','N','U','D'}) do
        print('CSC_TEST_VOCAB_BINDINGS',Game.GetCurrentGameTurn(),sign,totals[sign] or 0,applied[sign] or 0)
    end
end
local goals={}
for _,service in pairs(CSC_AI_EconomyFacts.ServiceCatalogue().byService) do
    for _,effect in ipairs(service.effects) do
        for key in pairs(effect.owner.techs) do goals[key]='tech' end
        for key in pairs(effect.owner.civics) do goals[key]='civic' end
    end
end
-- Some Services are implemented by gameplay scripts and have no yield
-- amount in the economic forecast catalogue. Keep those unlocks visible.
if GameInfo.CSC_AI_ServiceResearch then
    for row in GameInfo.CSC_AI_ServiceResearch() do
        goals[row.Topic]=GameInfo.Civics[row.Topic] and 'civic' or 'tech'
    end
end
local keys={}
for key in pairs(goals) do keys[#keys+1]=key end
table.sort(keys)
local function report()
    local player=Players[observedPlayer]
    local turn=Game.GetCurrentGameTurn()
    local culture,science=player:GetCulture(),player:GetTechs()
    local now=GameInfo.Civics[culture:GetProgressingCivic()]
    local tech=GameInfo.Technologies[science:GetResearchingTech()]
    print('CSC_UNLOCK_PATH',turn,observedPlayer,now and now.CivicType or '-',tech and tech.TechnologyType or '-')
    for _,item in ipairs(keys) do
        local civic=goals[item]=='civic'
        local def=(civic and GameInfo.Civics or GameInfo.Technologies)[item]
        if def then
            local owned,progress
            if civic then
                owned=culture:HasCivic(def.Index)
                progress=culture:GetCulturalProgress(def.Index)
            else
                owned=science:HasTech(def.Index)
                progress=science:GetResearchProgress(def.Index)
            end
            print('CSC_UNLOCK_GATE',turn,observedPlayer,item,tostring(owned),progress)
        end
    end
end
report()
Events.TurnBegin.Add(report)
print('CSC_UNLOCK_WATCH_READY',#keys)
