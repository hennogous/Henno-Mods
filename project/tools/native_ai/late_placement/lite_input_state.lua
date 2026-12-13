-- Controller-only observation in PlotInfo. A failed replacement can strip
-- a working supplier several turns before a Builder removes the resource.
-- Preserve the private yield independently of the physical improvement.
local function watchInput()
    local p=Map.GetPlotByIndex(trackedInput)
    local resource=GameInfo.Resources[p:GetResourceType()]
    local host=GameInfo.Improvements[p:GetImprovementType()]
    local private=GameInfo.Yields.YIELD_CSC_AI_PLACEMENT
    print('CSC_TEST_INPUT_STATE', Game.GetCurrentGameTurn(),trackedInput,p:GetOwner(),
        resource and resource.ResourceType or '-',host and host.ImprovementType or '-',
        tostring(p:IsImprovementPillaged()),p:GetDistrictType(),
        private and p:GetYield(private.Index) or '-')
end
watchInput()
Events.TurnBegin.Add(watchInput)
