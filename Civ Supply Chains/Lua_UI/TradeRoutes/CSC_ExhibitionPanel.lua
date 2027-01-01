-- Attach one collection to the common stock / Simple UI Adjustments stack.
-- Keep it outside the district and Wonder lists rebuilt by those panels.
include("CSC_ExhibitionSupport")
local E = CSC_ExhibitionGoods
local stack, section
local entries = {}

local function Render()
    if not stack then return end
    local city = UI.GetHeadSelectedCity()
    local visible = city and city:GetOwner() == Game.GetLocalPlayer() and E.Open(city)
    if not visible and not section then return end
    if not section then
        section = {}
        ContextPtr:BuildInstanceForControl("ExhibitionSection",section,stack)
    end
    section.Root:SetHide(not visible)
    if visible then
        local rows, count = E.Read(city)
        E.Describe(city,rows)
        section.Title:SetText(Locale.Lookup("LOC_CSC_EXHIBIT_TITLE",count,#rows,count*5))
        for i,row in ipairs(rows) do
            local entry = entries[i]
            if not entry then
                entry = {}
                ContextPtr:BuildInstanceForControl("ExhibitionRow",entry,section.Rows)
                entries[i] = entry
                entry.Icon:SetIcon(row.item.icon)
                entry.Goods:SetText(E.Name(row))
            end
            entry.Top:SetAlpha(row.present and 1 or 0.6)
            entry.Top:SetToolTipString(row.source)
            local state = row.made and (row.imports > 0 and "BOTH" or "LOCAL")
                or (row.present and "IMPORTED" or "MISSING")
            entry.Source:SetText(Locale.Lookup("LOC_CSC_EXHIBIT_" .. state))
            entry.Tourism:SetText(row.present and "+5 [ICON_Tourism]" or "")
        end
        section.Rows:CalculateSize()
        section.Root:CalculateSize()
    end
    stack:CalculateSize()
    stack:ReprocessAnchoring()
end

local function Queue()
    if UI.GetHeadSelectedCity() or (section and not section.Root:IsHidden()) then ContextPtr:RequestRefresh() end
end

-- Supply and accepted import totals are mirrored on the City Center.
-- Ignore unrelated property traffic from other cities and improvements.
local function OnPlotPropertyChanged(x,y)
    local city = UI.GetHeadSelectedCity()
    if city and city:GetX()==x and city:GetY()==y then Queue() end
end

local function Listen(action)
    Events.PlotPropertyChanged[action](OnPlotPropertyChanged)
    for _,event in ipairs({LuaEvents.CityPanelOverview_Opened, LuaEvents.CityPanel_LiveCityDataChanged,
        LuaEvents.Suk_CityPanelOverview_Wonders, Events.CitySelectionChanged, Events.TradeRouteActivityChanged,
        Events.PlayerTurnActivated}) do
        event[action](Queue)
    end
    for _,name in ipairs({"GovernorAssigned","GovernorEstablished","GovernorPromoted",
        "GovernorEjected","CityPropertyChanged"}) do
        if Events[name] then Events[name][action](Queue) end
    end
end

local function Init()
    stack = ContextPtr:LookUpControl("/InGame/CityPanelOverview/BreakdownStack")
    if stack then
        Events.LoadScreenClose.Remove(Init)
        ContextPtr:SetRefreshHandler(Render)
        Listen("Add")
    end
end
ContextPtr:SetShutdown(function()
    Events.LoadScreenClose.Remove(Init)
    if stack then Listen("Remove") end
end)
ContextPtr:SetInitHandler(function()
    Events.LoadScreenClose.Add(Init)
    Init()
end)
ContextPtr:SetHide(false)
