-- Engine stand-ins. Run the actual CSC adjacency rules, gameplay callbacks,
-- Firaxis timeline layout and CSC notification handler against these fixtures.
local noop = function() end
include = noop
DefenseTypes = {}
DB = {MakeHash = function(s) return s end}
local function rows(data)
    return function()
        local index = 0
        return function() index = index + 1; return data[index] end
    end
end

local moment = definitions.BAKERS
local key = moment.MomentType
local quarter = {DistrictType="DISTRICT_CSC_BAKERS_QUARTER", Index=8}
GameInfo = {
    Moments={[key]=moment, N={InterestLevel=3, BackgroundTexture="n.dds", Description="Stock"}},
    Eras={[0]={Name="Ancient"}, [1]={Name="Classical"}},
    Districts={DISTRICT_CSC_BAKERS_QUARTER=quarter, [8]=quarter,
        [1]={DistrictType="DISTRICT_CITY_CENTER"}, [2]={DistrictType="DISTRICT_COMMERCIAL_HUB"}},
    Resources={{ResourceType="RESOURCE_WHEAT"}, {ResourceType="RESOURCE_SUGAR"},
        {ResourceType="RESOURCE_COTTON"}, {ResourceType="RESOURCE_SILK"},
        {ResourceType="RESOURCE_TEA"}, {ResourceType="RESOURCE_COPPER"}},
    Tags={}, TypeTags=rows(tags), CSC_AdjacencyProviders=rows(providers),
    CSC_AdjacencySources=rows({}), CSC_AdjacencyObjects=rows({}), CSC_AdjacencyRules=rows(rules)
}
for i,name in ipairs({"TAILORS","APOTHECARIES"}) do
    local district={DistrictType="DISTRICT_CSC_"..name.."_QUARTER", Index=i+8}
    GameInfo.Districts[district.DistrictType]=district
    GameInfo.Districts[district.Index]=district
    GameInfo.Moments[definitions[name].MomentType]=definitions[name]
end
for i,name in ipairs({"HARBOR","THEATER","HOLY_SITE","CAMPUS"}) do
    GameInfo.Districts[i+2]={DistrictType="DISTRICT_"..name}
end
for _,tag in ipairs(tags) do
    GameInfo.Tags[tag.Tag] = {Vocabulary=tag.Type:match("^RESOURCE") and "RESOURCE_CLASS" or "DISTRICT_CLASS"}
end
local function properties(t)
    function t:GetProperty(k) return self[k] end
    function t:SetProperty(k,v) self[k]=v end
    return t
end
local owner, site, ring, complete, pillaged = 0, nil, {}, true, false
local city={GetOwner=function() return owner end, GetName=function() return "x" end}
local function plot(i,r,d)
    return {
        GetOwner=city.GetOwner, GetIndex=function() return i end,
        GetX=function() return i end, GetY=function() return 0 end,
        GetResourceType=function() return r or -1 end, GetDistrictType=function() return d or -1 end
    }
end
local center=plot(0,nil,8)
local edges=6 -- Bakers cannot earn Mill Production at construction.
center.GetRiverCrossingCount=function() return edges end
Map={GetPlot=function() return center end, GetAdjacentPlots=function() return ring end,
    GetPlotDistance=function() return 1 end}
CityManager={GetDistrictAt=function() return site end}
local function build(n)
    site=properties({GetCity=function() return city end, IsComplete=function() return complete end,
        IsPillaged=function() return pillaged end})
    ring={plot(1,1),plot(2,2),plot(3,nil,1)}
    if n>=4 then ring[4]=plot(4,nil,2) end
    if n>=5 then ring[5]=plot(5,1) end
end
Players={}
for i=0,2 do
    Players[i]=properties({IsMajor=function() return i~=2 end, IsHuman=function() return i==0 end})
end
local constructed,purchase
GameEvents={OnDistrictConstructed={Add=function(f) constructed=f end}}
EventSubTypes={DISTRICT=3}
Events={CityMadePurchase={Add=function(f) purchase=f end}}
local scores={[0]=0,[1]=0,[2]=0}
local erasAPI={GetCurrentEra=function() return 0 end,
    ChangePlayerEraScore=function(_,p,v) scores[p]=scores[p]+v end}
Game={GetEras=function() return erasAPI end, GetCurrentGameTurn=function() return 6 end,
    GetLocalPlayer=function() return 0 end}
ParameterTypes={MESSAGE="m", SUMMARY="s", LOCATION="loc"}
local alerts=0
local note="NOTIFICATION_CSC_SPLENDID_BAKERS"
local expected=moment
NotificationManager={SendNotification=function(p,id,data)
    assert(id==expected.MomentType:gsub("^MOMENT","NOTIFICATION") and p==0 and data.m==expected.Name and data.loc.x==0 and data.s)
    alerts=alerts+1
end}
Locale={Lookup=function(k,a,b,c)
    if k:match("_INSTANCE_DESCRIPTION$") then return a end
    if k=="LOC_HISTORY_MOMENT_EFFECTS" then return c end
    return k
end, ToUpper=function(s) return s end}

function checkConstruction()
    build(3)
    constructed(0,8,0,0)
    assert(site.CSC_BAKERS_STARTING_ADJACENCY==3)
    ring[4]=plot(4,nil,2)
    constructed(0,8,0,0)
    assert(scores[0]==0 and alerts==0 and not Players[0][key])
    build(4)
    complete=false
    constructed(0,8,0,0)
    complete=true
    pillaged=true
    constructed(0,8,0,0)
    pillaged=false
    constructed(0,9,0,0)
    purchase(0,1,0,0,1,8)
    assert(scores[0]==0 and not site.CSC_BAKERS_STARTING_ADJACENCY)
    constructed(0,8,0,0)
    purchase(0,1,0,0,3,8)
    assert(scores[0]==2 and alerts==1 and site.CSC_BAKERS_STARTING_ADJACENCY==4)
    assert(Players[0][key].Turn==6)
    city.GetName=function() return "renamed" end
    print("PASS +3, later improvement, incomplete, pillaged, unrelated, +4, duplicate")
end

function checkReload()
    build(5)
    constructed(0,8,0,0)
    assert(scores[0]==2 and alerts==1 and Players[0][key].CityName=="x")
    owner=1
    purchase(1,1,0,0,3,8)
    assert(scores[1]==2 and alerts==1 and site.CSC_BAKERS_STARTING_ADJACENCY==5)
    owner=2
    build(4)
    constructed(2,8,0,0)
    assert(scores[2]==0 and alerts==1)
    owner=0
    -- Earn the other two awards on the same turn in reverse registration order.
    -- Each actual four-tile scene is also sufficient with no river.
    for i=2,1,-1 do
        local name=i==1 and "TAILORS" or "APOTHECARIES"
        expected=definitions[name]
        local marker="CSC_"..name.."_STARTING_ADJACENCY"
        local kind=i+8
        center=plot(0,nil,kind)
        center.GetRiverCrossingCount=function() return edges end
        local function newSite(n)
            build(0)
            ring={plot(1,2*i+1),plot(2,2*i+2),plot(3,nil,2*i+1)}
            if n==4 then ring[4]=plot(4,nil,2*i+2) end
        end
        city.GetName=function() return i==1 and "y" or "z" end
        edges=1
        newSite(3)
        constructed(0,kind,0,0)
        edges=2
        constructed(0,kind,0,0)
        assert(site[marker]==3 and not Players[0][expected.MomentType])
        newSite(3)
        purchase(0,1,0,0,3,kind)
        constructed(0,kind,0,0)
        assert(site[marker]==4 and Players[0][expected.MomentType].EraScore==2)
        owner=1
        edges=0
        newSite(4)
        constructed(1,kind,0,0)
        assert(site[marker]==4 and Players[1][expected.MomentType].EraScore==2)
        owner=0
    end
    assert(scores[0]==6 and scores[1]==6 and alerts==3)
    print("PASS three independent awards per major, +6 total, river pairs, both illustrated layouts")
    print("PASS script reload with retained properties, AI purchase +5, minor exclusion")
end

-- Simulate SQL property changes, including multiple customers for one stage.
-- Use the real city refresh callbacks and the same marker for save/reload.
GameInfo.Buildings = {}
for _, row in pairs(definitions) do GameInfo.Moments[row.MomentType]=row end
local research, wonder, repair
GameEvents.BuildingPillageStateChanged={Add=function(f) repair=f end}
Events.ResearchCompleted={Add=function(f) research=f end}
Events.WonderCompleted={Add=function(f) wonder=f end}
local function serviceCity(id,label)
    local districts={
        HasDistrict=function(_,kind) return center:GetDistrictType()==kind end,
        GetDistrict=function() return site end,
        GetDistrictLocation=function() return 0,0 end
    }
    return properties({
        GetID=function() return id end, GetName=function() return label end,
        GetOwner=city.GetOwner, GetDistricts=function() return districts end,
        GetBuildings=function() return {} end,
    })
end
local shops={"THRIVING_BAKERS","THRIVING_TAILORS","THRIVING_APOTHECARIES"}
local records={}
local first,second
local serviceRecord
local serviceKey=definitions.FIRST_SERVICE.MomentType
local function checkFirstService()
    -- Give every supported stage a fresh major. A single positive source,
    -- even with several customers, is sufficient. Stale mirrors never count.
    for i,group in ipairs(serviceKeys) do
        center=plot(0,nil,7+i)
        build(0)
        for stage,source in ipairs(group) do
            owner=3+(i-1)*3+stage
            Players[owner]=properties({IsMajor=function() return true end,IsHuman=function() return false end})
            scores[owner]=0
            local producer=serviceCity(1,"a")
            producer[source.."_ART"]=1
            CSC_RefreshCityArtProperties(producer)
            producer[source]=2
            pillaged=true
            CSC_RefreshCityArtProperties(producer)
            pillaged=false
            complete=false
            CSC_RefreshCityArtProperties(producer)
            complete=true
            assert(scores[owner]==0 and not Players[owner][serviceKey])
            CSC_RefreshCityArtProperties(producer)
            producer[source]=0
            CSC_RefreshCityArtProperties(producer)
            producer[source]=1
            CSC_RefreshCityArtProperties(producer)
            assert(scores[owner]==2 and Players[owner][serviceKey].CityName=="a")
        end
    end
    -- Reversed city iteration. First Service belongs to the lower city ID.
    owner=0
    expected=definitions.FIRST_SERVICE
    first,second=serviceCity(1,"f"),serviceCity(2,"late")
    first[serviceKeys[3][2]]=1
    second[serviceKeys[3][1]]=1
    CSC_RefreshPlayerArtProperties(0)
    serviceRecord=Players[0][serviceKey]
    assert(serviceRecord.CityName=="f" and serviceRecord.EraScore==2 and serviceRecord.Turn==6)
    assert(scores[0]==8 and alerts==4 and not Players[1][serviceKey])
    print("PASS first Service for each of nine stage and Quarter pairs, single payment, city order and reactivation")
end

function checkServices()
    assert(#CSC_QuarterMoments==7)
    local ids={}
    for _,card in ipairs(CSC_QuarterMoments) do
        assert(card.CardID < -1 and not ids[card.CardID])
        ids[card.CardID]=true
    end
    Players[0].GetID=function() return 0 end
    Players[0].GetCities=function() return {Members=function() return ipairs({second,first}) end} end
    PlayerManager={GetAlive=function() return {Players[0]} end}
    checkFirstService()
    for i,group in ipairs(serviceKeys) do
        local stage2,stage3,stage4=unpack(group)
        expected=definitions[shops[i]]
        local marker=expected.MomentType
        local before=scores[0]
        center=plot(0,nil,7+i)
        build(0)
        first=serviceCity(1,({"u","v","w"})[i])
        second=serviceCity(2,"late")
        first[stage2],first[stage3],second[stage4]=2,1,1
        first[serviceKeys[i%3+1][3]]=1
        first[stage4.."_ART"]=1
        CSC_RefreshPlayerArtProperties(0)
        assert(first[stage4.."_ART"]==0 and scores[0]==before)
        first[stage3],first[stage4]=0,1
        CSC_RefreshCityArtProperties(first)
        assert(not Players[0][marker])
        first[stage3]=1
        pillaged=true
        CSC_RefreshCityArtProperties(first)
        pillaged=false
        complete=false
        CSC_RefreshCityArtProperties(first)
        complete=true
        assert(scores[0]==before)
        second[stage2],second[stage3]=1,1
        -- Reverse city enumeration. The earlier city ID always owns the story.
        if i==2 then wonder(17,18) elseif i==3 then research(0,51)
        else repair(0,2,123,false) end -- repaired customer belongs to the later city
        local award=Players[0][marker]
        assert(award.CityName==first:GetName() and award.EraScore==3 and award.Turn==6)
        assert(scores[0]==before+3 and alerts==4+i)
        first[stage2]=0
        CSC_RefreshCityArtProperties(first)
        first[stage2]=1
        CSC_RefreshPlayerArtProperties(0)
        assert(scores[0]==before+3 and alerts==4+i)
        owner=2
        CSC_RefreshCityArtProperties(first)
        assert(scores[2]==0 and not Players[2][marker] and not Players[2][serviceKey])
        owner=1
        Players[1][definitions[({"BAKERS","TAILORS","APOTHECARIES"})[i]].MomentType]=nil
        CSC_RefreshCityArtProperties(first)
        -- This major's first snapshot already has all stages. Both pay.
        assert(scores[1]==before+3 and alerts==4+i)
        assert(Players[1][serviceKey].CityName=="u" and Players[1][marker].EraScore==3)
        owner=0
        records[i]=award
    end
    assert(scores[0]==17 and scores[1]==17 and alerts==7)
    print("PASS single Quarter, simultaneous Services, no stale art, damaged district, city order, Wonder and research callbacks, AI and minor")
end

function checkServiceReload()
    CSC_RefreshPlayerArtProperties(0)
    assert(scores[0]==17 and alerts==7 and Players[0][serviceKey]==serviceRecord)
    Players[0][serviceKey]=nil
    for _,key in ipairs(shops) do Players[0][definitions[key].MomentType]=nil end
    print("PASS persistent service awards after refresh script reload")
end

-- Drive the installed screen through its public entry points. The history
-- stand-in deliberately has no GetMomentData for the CSC notification.
local native, texts, eras, textures, anim, effects
function HasCapability() return false end
table.count=function(t) return #t end
MomentDataTypes=setmetatable({}, {__index=function(_,k) return k end})
Options={GetAppOption=function() return 0 end,GetUserOption=function() return 1 end}
local function control(k) return setmetatable({
    GetSizeX=function() return 20 end,
    SetText=function(_,s)
        if k=="Description" then texts[#texts+1]=s end
        if k=="Effect" then effects[#effects+1]=s end
        if k=="EraTitle" then eras[#eras+1]=s end
    end,
    SetTexture=function(_,s) if k=="Root" then textures[#textures+1]=s end end,
    Play=function() if k=="Root" then anim[#anim+1]=texts[#texts] end end
}, {__index=function() return noop end}) end
Controls=setmetatable({}, {__index=function(_,k) return control(k) end})
InstanceManager={new=function() return {ResetInstances=noop,GetInstance=function() return Controls end} end}
GameConfiguration={IsHotseat=function() return false end}
UIManager={GetScreenSizeVal=function() return 1280 end}
UI={PlaySound=noop,DataError=error}
LuaEvents={GovPan_PostOpen=noop}
Calendar={MakeYearStr=tostring}
PlayerConfigurations={[0]={GetCivilizationDescription=function() return "player" end}}

local history={}
history.GetAllMomentsData=function(self,p,i) assert(self==history and p==0 and i==1); return native end
Game.GetHistoryManager=function() return history end
local original=Game
local onClick
LuaEvents.CSC_ShowQuarterMoment=setmetatable({Add=function(f) onClick=f end},
    {__call=function(_,id) onClick(id) end})
RegisterHandlers=noop
local dismissed=0
MakeDefaultHandlers=function() return {TryDismiss=function() dismissed=dismissed+1 end} end
g_notificationHandlers={}

function checkTimeline()
    RegisterHandlers()
    local handlers=g_notificationHandlers[note]
    local entry={m_PlayerID=0,m_kHandlers=handlers}
    Show=noop
    ContextPtr={IsHidden=function() return true end}
    local function row(id,t,name)
        return {ID=id,Type="N",ActingPlayer=0,GameEra=t<10 and 0 or 1,
            Turn=t,EraScore=2,InstanceDescription=name,ExtraData={}}
    end
    local function check(expected,target,eraNames)
        texts,eras,textures,anim,effects={},{},{},{},{}
        if type(target)=="string" then
            local h=g_notificationHandlers["NOTIFICATION_CSC_"..((target=="FIRST_SERVICE" or target:match("^THRIVING_")) and target or "SPLENDID_"..target)]
            h.Activate({m_PlayerID=0,m_kHandlers=h},3,true)
        elseif target then ShowNewTimelineMoment({momentID=target,showAnim=true})
        else ToggleHistoricMomentsScreen(false) end
        assert(Game==original and Game.GetHistoryManager()==history)
        assert(table.concat(texts)==expected,expected.." got "..table.concat(texts))
        assert(table.concat(eras)==eraNames)
        assert(#textures==#texts)
        for i,name in ipairs(texts) do
            local card=({f=definitions.FIRST_SERVICE,x=moment,y=definitions.TAILORS,z=definitions.APOTHECARIES,
                u=definitions.THRIVING_BAKERS,v=definitions.THRIVING_TAILORS,w=definitions.THRIVING_APOTHECARIES})[name]
            assert(effects[i]=="+"..(card and card.EraScore or 2))
            assert(textures[i]==(card and card.BackgroundTexture or "n.dds"))
        end
        assert(table.concat(anim)==(target and expected:sub(-1) or ""))
    end
    native={row(0,6,"A"),row(1,7,"B"),row(2,12,"C")}
    local tailors,apothecaries=definitions.TAILORS.MomentType,definitions.APOTHECARIES.MomentType
    local second,third=Players[0][tailors],Players[0][apothecaries]
    Players[0][tailors],Players[0][apothecaries]=nil,nil
    local award=Players[0][key]
    Players[0][key]=nil
    check("ABC",nil,"AncientClassical")
    Players[0][key]=award
    check("AxBC",nil,"AncientClassical")
    check("AxB",1,"Ancient")
    handlers.Activate(entry,3,false)
    handlers.Activate({m_PlayerID=1},3,true)
    assert(dismissed==0)
    check("Ax","BAKERS","Ancient")
    assert(dismissed==1 and #native==3)
    check("AxBC",nil,"AncientClassical")
    Players[0][tailors],Players[0][apothecaries]=second,third
    check("AxyzBC",nil,"AncientClassical")
    check("Ax","BAKERS","Ancient")
    check("Axy","TAILORS","Ancient")
    check("Axyz","APOTHECARIES","Ancient")
    assert(dismissed==4 and #native==3)
    for i,k in ipairs(shops) do Players[0][definitions[k].MomentType]=records[i] end
    Players[0][serviceKey]=serviceRecord
    check("AxyzfuvwBC",nil,"AncientClassical")
    check("Axyzf","FIRST_SERVICE","Ancient")
    check("Axyzfu","THRIVING_BAKERS","Ancient")
    check("Axyzfuv","THRIVING_TAILORS","Ancient")
    check("Axyzfuvw","THRIVING_APOTHECARIES","Ancient")
    assert(dismissed==8 and #native==3)
    for _,k in ipairs(shops) do Players[0][definitions[k].MomentType]=nil end
    for _,k in ipairs({key,tailors,apothecaries}) do Players[0][k]=nil end
    check("Af","FIRST_SERVICE","Ancient")
    Players[0][serviceKey]=nil
    Players[0][key],Players[0][tailors],Players[0][apothecaries]=award,second,third
    print("PASS all seven cards, same turn, First Service alone and individual notification selection")
    second.Turn,second.GameEra=13,1
    check("AxzBCy",nil,"AncientClassical")
    check("AxzB",1,"Ancient")
    native={}
    check("xzy",nil,"AncientClassical")
    Players[0][tailors],Players[0][apothecaries]=nil,nil
    check("x",nil,"Ancient")
    local option=Options.GetUserOption
    Options.GetUserOption=function() error("simulate UI failure") end
    assert(not pcall(DisplayTimeline,true) and Game==original)
    Options.GetUserOption=option
    Players[0][key]=nil
    check("",nil,"")
    print("PASS stock, same turn, native selection, click, reopen, CSC alone, UI error cleanup, empty")
end
