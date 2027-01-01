-- Leave the stock chooser responsible for yields and sorting. Tourism is
-- conditional on the origin's other suppliers and belongs in its tooltip.
include("TradeRouteChooser")
include("CSC_ExhibitionSupport")
local BaseGetYieldsForRoute = GetYieldsForRoute
function GetYieldsForRoute(origin,destination,returnDestination)
    local result = BaseGetYieldsForRoute(origin,destination,returnDestination)
    if result and not returnDestination then
        local text = CSC_ExhibitionGoods.Preview(origin,destination)
        if text ~= "" then
            local current = result.TooltipText or ""
            result.TooltipText = current .. (current ~= "" and "[NEWLINE]" or "") .. text
        end
    end
    return result
end
