-- ============================================================================
-- Show actual Wonder-hosted Services in City Breakdown.
--
-- The base CitySupport code discards DISTRICT_WONDER after extracting Wonders,
-- so ordinary co-located buildings are otherwise invisible in this panel. This
-- context reads every Service's actual stored plot and nests it beneath the
-- Wonder on that plot. Rows follow actual engine locations.
-- ============================================================================

include('InstanceManager');
include('ToolTipHelper');
include('CSC_ServicePresentation');

local SERVICE_HOSTS :table = {
    { ServiceType = 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI', HostType = 'BUILDING_BOLSHOI_THEATRE' },
    { ServiceType = 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY', HostType = 'BUILDING_BROADWAY' },
    { ServiceType = 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY', HostType = 'BUILDING_SYDNEY_OPERA_HOUSE' },
};

local PILLAGED_ICON :string = '[ICON_Pillaged]';

local m_WondersStack:table = nil;
local m_ServiceIM:table = InstanceManager:new('CSC_WonderServiceInstance', 'Top');
local m_PendingCity:table = nil;
local m_WaitingForLoad:boolean = false;

-- CityBuildings:GetBuildingLocation is exposed to gameplay scripts but not to
-- this UI context. Resolve the stored location the same way CitySupport does:
-- inspect every city-district plot's building list.
local function FindServicePlot(pCity:table, serviceType:string)
    local pBuildings:table = pCity:GetBuildings();

    for _, pDistrict in pCity:GetDistricts():Members() do
        local pPlot:table = Map.GetPlot(pDistrict:GetX(), pDistrict:GetY());
        if pPlot ~= nil then
            local plotIndex:number = pPlot:GetIndex();
            if CSC_ServicePresentation.FindServiceOnPlot(pBuildings:GetBuildingsAtLocation(plotIndex), serviceType) then
                return plotIndex;
            end
        end
    end

    return -1;
end

local function CollectCompletedWonders(pCity:table)
    local wonders:table = {};
    local pBuildings:table = pCity:GetBuildings();

    for _, pDistrict in pCity:GetDistricts():Members() do
        local pPlot:table = Map.GetPlot(pDistrict:GetX(), pDistrict:GetY());
        if pPlot ~= nil then
            local plotIndex:number = pPlot:GetIndex();
            for _, buildingIndex in ipairs(pBuildings:GetBuildingsAtLocation(plotIndex)) do
                local building:table = GameInfo.Buildings[buildingIndex];
                if building ~= nil and building.IsWonder and pBuildings:HasBuilding(building.Index) then
                    table.insert(wonders, {
                        Type = building.BuildingType,
                        Name = Locale.Lookup(building.Name),
                        PlotIndex = plotIndex,
                    });
                end
            end
        end
    end

    return wonders;
end

local function FindWonderByType(wonders:table, buildingType:string)
    for index, wonder in ipairs(wonders) do
        if wonder.Type == buildingType then
            return wonder, index;
        end
    end
    return nil, -1;
end

local function FindWonderByPlot(wonders:table, plotIndex:number)
    for index, wonder in ipairs(wonders) do
        if wonder.PlotIndex == plotIndex then
            return wonder, index;
        end
    end
    return nil, -1;
end

local function ConfigureServiceRow(instance:table, pCity:table, service:table, displayName:string, tooltip:string)
    local pBuildings:table = pCity:GetBuildings();
    local name:string = displayName;

    if pBuildings:IsPillaged(service.Index) then
        name = name .. PILLAGED_ICON;
    end

    instance.BuildingName:SetText(name);
    instance.Icon:SetIcon('ICON_' .. service.BuildingType);
    instance.Top:SetToolTipString(tooltip);
    instance.Top:RegisterCallback(Mouse.eRClick, function()
        LuaEvents.OpenCivilopedia(service.BuildingType);
    end);
end

local function Render()
    local pCity:table = m_PendingCity or UI.GetHeadSelectedCity();
    m_PendingCity = nil;

    if pCity == nil or m_WondersStack == nil then
        return;
    end

    m_ServiceIM:ResetInstances();

    -- Stock Wonder rows are Grids without SetVoid1. Simple UI uses buttons
    -- whose callback data belongs to that mod. Keep the order local to this
    -- refresh and ignore hidden rows left in either instance pool.
    local visibleChildren:table = {};
    for _, child in ipairs(m_WondersStack:GetChildren()) do
        if not child:IsHidden() then
            table.insert(visibleChildren, child);
        end
    end

    local wonders:table = CollectCompletedWonders(pCity);
    local serviceRows:table = {};
    local pBuildings:table = pCity:GetBuildings();
    for _, pair in ipairs(SERVICE_HOSTS) do
        local service:table = GameInfo.Buildings[pair.ServiceType];
        if service ~= nil and pBuildings:HasBuilding(service.Index) then
            local servicePlot:number = FindServicePlot(pCity, service.BuildingType);
            local actualWonder:table, actualIndex:number = FindWonderByPlot(wonders, servicePlot);
            if actualWonder ~= nil and visibleChildren[actualIndex] ~= nil then
                local instance:table = m_ServiceIM:GetInstance();
                ConfigureServiceRow(
                    instance, pCity, service,
                    Locale.Lookup(service.Name),
                    ToolTipHelper.GetBuildingToolTip(service.Hash, pCity:GetOwner(), pCity)
                );
                serviceRows[actualIndex] = instance.Top;
            end
        end
    end

    -- SortChildren passes fresh Lua wrappers for the same controls. They
    -- compare equal but cannot be used interchangeably as table keys.
    local function RowOrder(control:table)
        for index, host in ipairs(visibleChildren) do
            if control == host then return index * 2; end
            if control == serviceRows[index] then return index * 2 + 1; end
        end
        return math.huge;
    end
    if next(serviceRows) ~= nil then
        m_WondersStack:SortChildren(function(a, b) return RowOrder(a) < RowOrder(b); end);
    end
    m_WondersStack:CalculateSize();
    m_WondersStack:ReprocessAnchoring();
end

local function QueueRender(pCity:table)
    -- Wait for the native panel to finish rebuilding its children, then insert
    -- our rows. Several selection/panel events can share the same refresh.
    m_PendingCity = pCity or UI.GetHeadSelectedCity();
    ContextPtr:RequestRefresh();
end

local function OnSukWonders(_, data:table)
    QueueRender(data ~= nil and data.City or nil);
end

-- The stock panel rebuilds its Wonder instances while the same city stays
-- selected. Reinsert our rows after that rebuild, including supply changes.
local function OnLiveCityDataChanged(data:table, isSelected:boolean)
    if isSelected then
        QueueRender(data and data.City);
    end
end

local function OnPlayerDataChanged(playerID:number)
    local city:table = UI.GetHeadSelectedCity();
    if city and city:GetOwner() == playerID then
        QueueRender(city);
    end
end

local function OnSelectedCityChanged()
    QueueRender(UI.GetHeadSelectedCity());
end

local function OnInit()
    m_WondersStack = ContextPtr:LookUpControl('/InGame/CityPanelOverview/WondersStack');
    if m_WondersStack == nil then
        Events.LoadScreenClose.Add(OnInit);
        m_WaitingForLoad = true;
        return;
    end

    if m_WaitingForLoad then
        Events.LoadScreenClose.Remove(OnInit);
        m_WaitingForLoad = false;
    end
    m_ServiceIM.m_ParentControl = m_WondersStack;
    ContextPtr:SetRefreshHandler(Render);
    LuaEvents.Suk_CityPanelOverview_Wonders.Add(OnSukWonders);
    LuaEvents.CityPanelOverview_Opened.Add(OnSelectedCityChanged);
    LuaEvents.CityPanel_LiveCityDataChanged.Add(OnLiveCityDataChanged);
    Events.CitySelectionChanged.Add(OnSelectedCityChanged);
    Events.ResearchCompleted.Add(OnPlayerDataChanged);
    Events.GovernmentPolicyChanged.Add(OnPlayerDataChanged);
    Events.GovernmentPolicyObsoleted.Add(OnPlayerDataChanged);
    Events.GreatWorkCreated.Add(OnPlayerDataChanged);
    Events.GreatWorkMoved.Add(OnPlayerDataChanged);
    print('CSC Wonder Services: City Breakdown UI loaded');
end

local function OnShutdown()
    if m_WaitingForLoad then
        Events.LoadScreenClose.Remove(OnInit);
    end
    LuaEvents.Suk_CityPanelOverview_Wonders.Remove(OnSukWonders);
    LuaEvents.CityPanelOverview_Opened.Remove(OnSelectedCityChanged);
    LuaEvents.CityPanel_LiveCityDataChanged.Remove(OnLiveCityDataChanged);
    Events.CitySelectionChanged.Remove(OnSelectedCityChanged);
    Events.ResearchCompleted.Remove(OnPlayerDataChanged);
    Events.GovernmentPolicyChanged.Remove(OnPlayerDataChanged);
    Events.GovernmentPolicyObsoleted.Remove(OnPlayerDataChanged);
    Events.GreatWorkCreated.Remove(OnPlayerDataChanged);
    Events.GreatWorkMoved.Remove(OnPlayerDataChanged);
    m_ServiceIM:DestroyInstances();
end

function Initialize()
    ContextPtr:SetInitHandler(OnInit);
    ContextPtr:SetShutdown(OnShutdown);
    ContextPtr:SetHide(false);
end

Initialize();
