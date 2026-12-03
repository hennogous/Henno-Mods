-- Trial helper for geometry() inside one synchronous city review. A tile
-- can appear in several proposed district rings. Reuse its revealed facts
-- while continuing to read each ring's footprint, order and legal options.
local function revealedTileFacts(near, vision, cache)
    local byPlot = cache.geometryTiles
    if not byPlot then
        byPlot = {}
        cache.geometryTiles = byPlot
    end
    local index = near:GetIndex()
    local facts = byPlot[index]
    if facts == nil then
        -- False distinguishes a hidden tile from a tile still to be read.
        -- The cache belongs to this city's current native map survey. It
        -- never carries visibility, native objects or fog into a later turn.
        facts = false
        if vision:IsRevealed(near:GetX(), near:GetY()) then
            facts = {
                terrain=GameInfo.Terrains[near:GetTerrainType()].TerrainType,
                owner=near:GetOwner(), district=near:GetDistrictType(), resource=near:GetResourceType(),
                featureType=near:GetFeatureType(), improvementType=near:GetImprovementType(),
            }
        end
        byPlot[index] = facts
    end
    return facts
end
