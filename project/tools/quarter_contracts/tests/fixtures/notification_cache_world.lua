-- Execute the shipped notification handler against live and serialized caches.
function include() end
function print() end
DB = {MakeHash=function(value)
    local result=0; for i=1,#value do result=(result*31+string.byte(value,i))%2147483647; end
    return result;
end};
-- Retain interpolation arguments to verify signs, stack deltas and plural
-- counts without requiring the game's localization database.
Locale={Lookup=function(value,...)
    if select('#',...)==0 then return value end
    return table.concat({value,...},'|')
end};
local effect='TEST_EFFECT';
GameInfo={CSC_AbilityAttachModifiers=function()
    local ids={'TEST_ATTACH','OTHER_SELLER','UNRESOLVED'}
    local i=0
    return function()
        i=i+1
        if not ids[i] then return nil end
        if i==3 then return {ModifierId=ids[i]} end
        return {ModifierId=ids[i],AbilityEffectModifierId=effect,AbilityArgumentAmount=2,
            AbilityDesc='Desc',AbilityNewDesc='New',AbilityIncreasedDesc='Increased',
            AbilityDecreasedDesc='Decreased',AbilityRemovedDesc='Removed',NotificationQuarter='TEST'};
    end;
end};
Events=setmetatable({}, {__index=function() return {Add=function() end}; end});
Game={GetLocalPlayer=function() return 0; end};
ParameterTypes={MESSAGE=1,SUMMARY=2,LOCATION=3};
local cache=nil;
function ReadCustomData() return cache; end
function WriteCustomData(key,value) cache=value; end
local sent={};
local expected={
    {'NEW','New|+4|+2|2'},
    {'INCREASED','Increased|+2|+1|1'},
    {'DECREASED','Decreased|-4|-2|2'},
    {'REMOVED','Removed|-2|-1|1'},
}
NotificationManager={SendNotification=function(player,kind,data,x,y)
    local event,amount=table.unpack(expected[#sent+1])
    local prefix='LOC_NOTIFICATION_HENNO_'..event..'_CITY_QUARTER_ABILITY_'
    assert(player==0 and kind==DB.MakeHash('NOTIFICATION_CSC_TEST_EFFECT_'..event))
    assert(data[ParameterTypes.MESSAGE]==prefix..'MESSAGE')
    assert(data[ParameterTypes.SUMMARY]==prefix..'SUMMARY|Test|'..amount)
    local location=data[ParameterTypes.LOCATION]
    assert(data.AlwaysUnique and x==1 and y==2 and location.x==x and location.y==y)
    table.insert(sent,kind)
end};
local count=2;
local city={GetID=function() return 7; end,GetX=function() return 1; end,GetY=function() return 2; end,GetName=function() return 'Test'; end};
Players={[0]={GetCities=function() return {Members=function()
    local done=false;return function() if done then return nil; end;done=true;return 1,city;end;
end};end}};
GameEffects={
    GetModifiers=function() return {1}; end,
    GetModifierDefinition=function() return {Id='TEST_ATTACH'}; end,
    GetModifierActive=function() return count>0; end,
    GetModifierSubjectCount=function() return count; end,
    GetModifierSubjects=function() local values={};for i=1,count do values[i]=i;end;return values;end,
    GetObjectType=function() return 'District'; end,
    GetObjectString=function() return 'District: 1, Owner: 0, City: 7'; end,
};
local function serialize(value)
    if type(value)~='table' then return value; end
    local result={};for key,child in pairs(value) do result[type(key)=='string' and DB.MakeHash(key) or key]=serialize(child);end
    return result;
end
function TestNotificationCache()
    OnRefreshCityQuarters();assert(#sent==1,'first ability should notify once');
    cache=serialize(cache);OnRefreshCityQuarters();assert(#sent==1,'reload must not emit a false removal/new notification');
    count=3;OnRefreshCityQuarters();assert(#sent==2 and sent[2]==DB.MakeHash('NOTIFICATION_CSC_TEST_EFFECT_INCREASED'),'loaded cache must preserve increase comparison');
    cache=serialize(cache);count=1;OnRefreshCityQuarters();assert(#sent==3 and sent[3]==DB.MakeHash('NOTIFICATION_CSC_TEST_EFFECT_DECREASED'),'loaded cache must preserve decrease comparison');
    cache=serialize(cache);count=0;OnRefreshCityQuarters();assert(#sent==4 and sent[4]==DB.MakeHash('NOTIFICATION_CSC_TEST_EFFECT_REMOVED'),'loaded cache must preserve removal comparison');
    cache={[7]={[DB.MakeHash('RETIRED_EFFECT')]={[DB.MakeHash('StackAmount')]=2}}};
    OnRefreshCityQuarters();assert(#sent==4,'unknown historical effect must not crash or create a bogus removal');
end

-- A separate world so the one-city save/reload test also runs against the
-- old per-city reader. City and district IDs repeat across owners.
function TestNotificationScan()
    local scans,reads,writes=0,0,0
    local owner=0
    local towns={}
    Game.GetLocalPlayer=function() return owner end
    Players[0].GetCities=function() return {Members=function() return ipairs(towns) end} end
    local inputs={
        {id='TEST_ATTACH',who=0,city=7},
        {id='OTHER_SELLER',who=0,city=7},
        {id='TEST_ATTACH',who=1,city=7},
        {id='TEST_ATTACH',who=0,city=9},
        {id='UNRESOLVED',who=0,city=9},
        {id='TEST_ATTACH',who=0,city=9,disabled=true},
        {id='TEST_ATTACH',who=0,city=9,kind='Plot'},
    }
    local ids={}
    for i=1,10000 do ids[i]=i end
    GameEffects.GetModifiers=function() scans=scans+1;return ids end
    GameEffects.GetModifierDefinition=function(i)
        reads=reads+1
        return {Id=inputs[i] and inputs[i].id or 'UNRELATED'}
    end
    GameEffects.GetModifierActive=function(i) return not inputs[i].disabled end
    GameEffects.GetModifierSubjectCount=function() return 1 end
    GameEffects.GetModifierSubjects=function(i) return {i} end
    GameEffects.GetObjectType=function(i) return inputs[i].kind or 'District' end
    GameEffects.GetObjectString=function(i)
        return string.format('District: 1, Owner: %d, City: %d', inputs[i].who, inputs[i].city)
    end
    cache=nil
    WriteCustomData=function(key,value)
        assert(key=='CSC_AbilitiesCaching_Player0')
        writes=writes+1
        cache=value
    end
    sent={}
    NotificationManager.SendNotification=function(player,kind,data,x,y)
        assert(player==0 and data.AlwaysUnique and data[3].x==x and data[3].y==y)
        sent[#sent+1]={kind,x,data[2]}
    end
    OnRefreshCityQuarters()
    assert(scans==0 and writes==0,'cityless player')
    towns={city,{GetID=function() return 9 end,GetX=function() return 4 end,
                 GetY=function() return 5 end,GetName=function() return 'Next' end}}
    owner=-1
    OnRefreshCityQuarters()
    assert(scans==0 and writes==0,'no local player')
    owner=0
    OnRefreshCityQuarters()
    assert(scans==1 and reads==#ids,'one world scan regardless of city count')
    assert(#sent==2 and sent[1][2]==1 and sent[2][2]==4 and writes==1)
    assert(cache[7][effect].StackAmount==2 and cache[9][effect].StackAmount==1)
    for _,effects in pairs(cache) do
        for id,entry in pairs(effects) do
            assert(id==effect)
            for key in pairs(entry) do assert(key=='StackAmount','leaked presentation metadata') end
        end
    end
    cache=serialize(cache)
    OnRefreshCityQuarters()
    assert(scans==2 and #sent==2 and writes==1,'no repeat after load')
    inputs[2].disabled=true
    inputs[4].who=1
    OnRefreshCityQuarters()
    assert(scans==3 and writes==2 and #sent==4)
    assert(sent[3][1]==DB.MakeHash('NOTIFICATION_CSC_TEST_EFFECT_DECREASED'))
    assert(sent[4][1]==DB.MakeHash('NOTIFICATION_CSC_TEST_EFFECT_REMOVED'))
    inputs[2].disabled=false
    towns[2]=nil
    OnRefreshCityQuarters()
    assert(scans==4 and writes==3 and #sent==5 and cache[9]==nil)
    assert(sent[5][1]==DB.MakeHash('NOTIFICATION_CSC_TEST_EFFECT_INCREASED'))
end
