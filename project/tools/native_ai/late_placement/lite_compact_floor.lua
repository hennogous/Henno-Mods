-- Offline and short-replay experiment only. Missing Base has its own
-- citywide penalty. Try fewer of the existing negative terrain terms.
-- No supplied or incompletely surveyed city should reach this code.
-- Each row counts the terrain around one potential land footprint.
-- Include even presently illegal and foreign sites so the signal stays
-- safe through a purchase, unlock or transfer between ordinary reviews.
local function compactFloor(rings)
    if #rings==0 then return end
    local gaps,selected={},{}
    local remaining=0
    for i,ring in ipairs(rings) do
        local n=0
        for _,value in pairs(ring) do n=n+value end
        if n==0 then return end
        -- X deducts four per neighbor, N six. Cover the old magnitude,
        -- rounding UP on map edges. On a normal hex the resulting price
        -- lies between -24 and -36. Never combine X with N here.
        gaps[i]=math.ceil(4*n/6)
        remaining=remaining+gaps[i]
    end
    while remaining>0 do
        local coverage={}
        for i,ring in ipairs(rings) do
            if gaps[i]>0 then
                for terrain,n in pairs(ring) do
                    if not selected[terrain] then
                        coverage[terrain]=(coverage[terrain] or 0)+math.min(n,gaps[i])
                    end
                end
            end
        end
        local best,gain=nil,0
        for terrain,n in pairs(coverage) do
            if n>gain or (n>0 and n==gain and terrain<best) then
                best,gain=terrain,n
            end
        end
        if not best then return end
        selected[best]=true
        remaining=remaining-gain
        for i,ring in ipairs(rings) do gaps[i]=math.max(0,gaps[i]-(ring[best] or 0)) end
    end
    return selected
end

-- Only called after the existing four-ring check has established coverage.
-- Reuse the terrain signature collected in that pass. No plot handles,
-- resource IDs or ownership data survive a callback. A map change or a
-- reload recomputes the same answer using stable terrain names for ties.
local floorMemo={}
local function compactTerrainTypes(city,pid,snapshot,present)
    if snapshot.compactTypes~=nil then return snapshot.compactTypes end
    snapshot.compactTypes=false
    local x,y=city:GetX(),city:GetY()
    local id=x..':'..y
    local previous=floorMemo[id]
    local key=table.concat(snapshot.floorSignature,':')
    if previous and previous.key==key then
        snapshot.compactTypes=previous.types
        return previous.types
    end
    local vision=PlayersVisibility[pid]
    local rings={}
    for dy=-3,3 do
        for dx=-3,3 do
            local site=Map.GetPlotXYWithRangeCheck(x,y,dx,dy,3)
            if site and (site:GetX()~=x or site:GetY()~=y) and not site:IsWater() then
                local ring={}
                for dir=0,5 do
                    local near=Map.GetAdjacentPlot(site:GetX(),site:GetY(),dir)
                    if near then
                        if not vision:IsRevealed(near:GetX(),near:GetY()) then return end
                        local terrain=GameInfo.Terrains[near:GetTerrainType()].TerrainType
                        ring[terrain]=(ring[terrain] or 0)+1
                    end
                end
                rings[#rings+1]=ring
            end
        end
    end
    local selected=compactFloor(rings)
    if selected then
        for terrain in pairs(present) do
            if not selected[terrain] then snapshot.compactTypes=selected;break end
        end
    end
    floorMemo[id]={key=key,types=snapshot.compactTypes}
    return snapshot.compactTypes
end
