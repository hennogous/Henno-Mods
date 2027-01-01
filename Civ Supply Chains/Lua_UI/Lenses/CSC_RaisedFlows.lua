-- Distance-two purchases in the Quarter lens. The pins context owns these
-- non-interactive world anchors and ticks only while such links are visible.
CSC_RaisedFlows = {}
local R = CSC_RaisedFlows
local pool = InstanceManager:new("RaisedChevron", "Anchor", Controls.RaisedFlows)
local pitch, speed, height = 8.8, 1.75, 26
local lines, elapsed, running, closed = {}, 0, false, false
local cx, cy, depth, period

local function Length(x, y)
    return math.sqrt(x*x + y*y)
end

local function Nearest(dx)
    if not period then return dx end
    return dx - period * math.floor(dx / period + 0.5)
end

-- Recover the horizontal camera basis, tilt and perspective from four
-- ground intersections. Unwrapped samples stay continuous across the seam.
local function Camera()
    local width, screenHeight = UIManager:GetScreenSizeVal()
    local ray = UI.GetWorldFromNormalizedScreenPos_NoWrap
    cx, cy = ray(0, 0)
    local x, y = ray(.5, 0)
    local u, v = ray(0, .5)
    local b, c = ray(0, -.5)
    local span = Length(x-cx, y-cy)
    local up, down = Length(u-cx, v-cy), Length(b-cx, c-cy)
    if math.min(span, up, down, width) < .001 then
        depth = 100000
        return 1, 0, .60, .8
    end
    local flat = math.min(1, span * screenHeight / width * .5 * (1/up + 1/down))
    local vert = math.sqrt(1 - flat*flat)
    depth = vert / math.max(.000001, .5 * (1/down - 1/up))
    return (x-cx)/span, (y-cy)/span, flat, vert
end

-- Project a world-space tangent into the billboard's screen coordinates.
local function Heading(x, y, z, dx, dy, dz, rx, ry, flat, vert)
    local r = (x-cx)*rx + (y-cy)*ry
    local f = (y-cy)*rx - (x-cx)*ry
    local dr, df = dx*rx + dy*ry, dy*rx - dx*ry
    local scale = (df*vert - dz*flat) / math.max(1, depth + f*vert - z*flat)
    return dr - r*scale, -df*flat - dz*vert + (f*flat + z*vert)*scale
end

-- Cancel the component of lift along the projected ground span. Otherwise
-- the tips appear to reverse direction when looking straight down the line.
-- Correction per unit of lift is affine, so sample only the two endpoints.
local function Compensation(line, t, rx, ry, flat, vert)
    local x, y = line.x + line.dx*t, line.y + line.dy*t
    local gx, gy = Heading(x, y, 1, line.dx, line.dy, 0, rx, ry, flat, vert)
    local ux, uy = Heading(x, y, 1, 0, 0, 1, rx, ry, flat, vert)
    return -(gx*ux + gy*uy) / math.max(.000001, gx*gx + gy*gy)
end

local function RenderLine(line, rx, ry, flat, vert)
    line.x = cx + Nearest(line.startX + line.dx*.5 - cx) - line.dx*.5
    local a = Compensation(line, 0, rx, ry, flat, vert)
    local b = Compensation(line, 1, rx, ry, flat, vert)
    -- Ease down the crest for end-on views to keep the curve inside its span.
    local slope = 4 * height * math.max(math.abs(a), math.abs(b))
    local h = height / (1 + (slope/.91)^6)^(1/6)
    local offset = (.4*pitch + elapsed*speed) % pitch
    for i, node in ipairs(line.dots) do
        local dist = offset + (i-1)*pitch
        local alpha = math.min(1, dist/10, (line.len-dist)/10)
        node.Anchor:SetHide(alpha <= 0)
        if alpha > 0 then
            local t = dist / line.len
            local lift, rise = 4*h*t*(1-t), 4*h*(1-2*t)
            local correction = a + (b-a)*t
            local u = t + lift*correction
            local tangent = 1 + rise*correction + lift*(b-a)
            local x, y, z = line.x + line.dx*u, line.y + line.dy*u, 1 + lift
            local vx, vy = Heading(x, y, z, line.dx*tangent, line.dy*tangent, rise, rx, ry, flat, vert)
            node.Anchor:SetWorldPositionVal(x, y, z)
            -- Fade crowded chevrons smoothly without holes at the tile border.
            local stretch = Length(vx, vy) / line.len
            node.Anchor:SetAlpha(.88 * alpha * line.alpha * math.max(.48, math.min(1, stretch/.70)))
            local angle = math.atan(vy / math.max(.0001, math.abs(vx)))
            if vx < 0 then angle = math.pi - angle end
            local head = math.floor(angle*32/math.pi + .5) % 64
            if node.head ~= head then
                node.Fill:SetTextureOffsetVal((head%8)*128, math.floor(head/8)*128)
                node.head = head
            end
        end
    end
end

local function Render(dt)
    if closed or not running then return end
    elapsed = elapsed + dt
    local rx, ry, flat, vert = Camera()
    for _, line in ipairs(lines) do RenderLine(line, rx, ry, flat, vert) end
end

function R.Clear()
    ExposedMembers.CSC_RaisedFlows = nil
    if not running then return end
    running = false
    ContextPtr:ClearUpdate()
    pool:ResetInstances()
    lines, elapsed = {}, 0
end

local function Update(links)
    if closed then return end
    if not links or #links == 0 then R.Clear(); return end
    -- Hover changes brightness only. Keep the existing positions and clock.
    local same = #lines == #links
    for i, link in ipairs(links) do
        local line = lines[i]
        if not line or line.source ~= link.source or line.target ~= link.target then
            same = false
            break
        end
        line.alpha = link.alpha
    end
    if same then return end
    pool:ResetInstances()
    lines = {}
    for _, link in ipairs(links) do
        local x, y = UI.GridToWorld(link.source)
        local tx, ty = UI.GridToWorld(link.target)
        -- Leave 4% at the supplier and 6% at the Quarter for their icons.
        local dx, dy = Nearest(tx-x), ty-y
        local line = {source=link.source, target=link.target, alpha=link.alpha, dots={},
            startX=x+.04*dx, y=y+.04*dy, dx=.90*dx, dy=.90*dy, len=.90*Length(dx, dy)}
        for i = 1, math.ceil(line.len / pitch) do line.dots[i] = pool:GetInstance() end
        lines[#lines + 1] = line
    end
    if not running then
        running = true
        ContextPtr:SetUpdate(Render)
    end
    Render(0)
end

function R.Initialize()
    if not ExposedMembers or not UI.GetWorldFromNormalizedScreenPos_NoWrap then return end
    if Map.IsWrapX and Map.IsWrapX() then
        local width = Map.GetGridSize()
        local x0 = UI.GridToWorld(0)
        local x1 = UI.GridToWorld(1)
        period = width * math.abs(x1-x0)
    end
    LuaEvents.CSC_RaisedFlows_Update.Add(Update)
    ExposedMembers.CSC_RaisedFlowsReady = true
    if ExposedMembers.CSC_RaisedFlows then Update(ExposedMembers.CSC_RaisedFlows) end
end

function R.Shutdown()
    closed = true
    LuaEvents.CSC_RaisedFlows_Update.Remove(Update)
    -- Native controls are already tearing down. Only release Lua state here.
    if ExposedMembers then ExposedMembers.CSC_RaisedFlowsReady = nil end
    lines = {}
end
