-- Controller-only observation in PlotInfo. A failed replacement can strip
-- a working supplier several turns before a Builder removes the resource.
-- Preserve the private yield independently of the physical improvement.
local function watchInput()
    local p=Map.GetPlotByIndex(trackedInput)
    local resource=GameInfo.Resources[p:GetResourceType()]
    local host=GameInfo.Improvements[p:GetImprovementType()]
    local private=GameInfo.Yields.YIELD_CSC_AI_PLACEMENT
    local occupants={}
    for _,unit in ipairs(Units.GetUnitsInPlot(p) or {}) do
        occupants[#occupants+1]=unit:GetOwner()..'/'..unit:GetID()..'/'..unit:GetType()
    end
    table.sort(occupants)
    print('CSC_TEST_INPUT_OCCUPIED',Game.GetCurrentGameTurn(),trackedInput,table.concat(occupants,','))
    -- One census per affected player, even when two of its deposits
    -- are tracked. Movement points at this boundary can already be spent.
    if surveyBuilders then
        local kind=GameInfo.Units.UNIT_BUILDER.Index
        for _,unit in Players[surveyPlayer]:GetUnits():Members() do
            if unit:GetType()==kind then
                print('CSC_TEST_INPUT_BUILDER',Game.GetCurrentGameTurn(),surveyPlayer,
                    unit:GetID(),unit:GetX(),unit:GetY(),unit:GetBuildCharges(),unit:GetMovesRemaining())
            end
        end
    end
    print('CSC_TEST_INPUT_STATE', Game.GetCurrentGameTurn(),trackedInput,p:GetOwner(),
        resource and resource.ResourceType or '-',host and host.ImprovementType or '-',
        tostring(p:IsImprovementPillaged()),p:GetDistrictType(),
        private and p:GetYield(private.Index) or '-')
end
watchInput()
Events.TurnBegin.Add(watchInput)
