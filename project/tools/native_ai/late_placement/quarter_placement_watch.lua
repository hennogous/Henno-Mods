-- Diagnostic-only, read-only lifecycle observer. Installed by the shared test
-- controller after loading the main CSC policy, never as a second AI policy.
-- Wrap Publish transparently to observe accepted packets and drain CE's bounded
-- journal before the next commit resets it. No scores, properties, queues or
-- RNG are changed. Native selection, foundation and completion remain separate.
assert(not CSC_QUARTER_PLACEMENT_WATCH, 'Duplicate placement observer')
-- A lifecycle-only benchmark never reads or wraps the CE publisher.
local B=not CSC_LIFECYCLE_ONLY and assert(CSC_AI_DistrictBridge)
local A=assert(CSC_Adjacency)
local P=assert(CSC_AI_QuarterPlacement)
local watched,offers,lastWrite,seen,managedDefaults={},{},{},{},{}
local publicationVersion
for _,profile in ipairs(P.StageTwoProfiles())do watched[profile.district.Index]=profile end
-- Lite can plan a new Quarter before Full knows its Stage 2 Service.
-- The passive supplier and adjacency readers need only its district and
-- material classes. Do not register these observation rows with Full.
if GameInfo.CSC_QuarterFlowBuildings then
 for row in GameInfo.CSC_QuarterFlowBuildings()do
  local key=row.QuarterKey
  local district=GameInfo.Districts['DISTRICT_CSC_'..key..'_QUARTER']
  if district and not watched[district.Index]then
   watched[district.Index]={district=district,key=key,base='CLASS_CSC_'..key..'_BASE',
     specialty='CLASS_CSC_'..key..'_SPEC'}
  end
 end
end
local function key(player,city,district,plot)
 return table.concat({player,city,district,plot},':')
end
local function emit(kind,row)
 local fields={}
 for name,value in pairs(row)do
  if value~=nil then fields[#fields+1]=name..'='..tostring(value):gsub('[\t\r\n]',' ')end
 end
 table.sort(fields)
 print('CSC_QUARTER_WATCH_'..kind..'\t'..table.concat(fields,'\t'))
end
local function number(record,name)return tonumber(record:match('"'..name..'":(-?%d+)'))end
local function drain()
 local status=assert(CE_AIDistrictScoresStatus())
 local generation=assert(number(status,'generation'))
 local total=assert(number(status,'trace_count'))
 local writes,best={},{}
 for offset=0,total-1,64 do
  local page=assert(CE_AIDistrictScoresTraceRead(offset,64,generation))
  assert(not page:find('"stale":true',1,true),'Publication changed during journal read')
  if CSC_CUSTOMER_PLACEMENT_WATCH then
   assert(number(page,'offset')==offset and number(page,'total')==total,'Customer shared journal page bounds differ')
  end
  local ordinal=0
  for record in page:gmatch('{[^{}]+}')do
   local kind=record:match('"k":"([^"]+)"')
   if kind then ordinal=ordinal+1 end
   -- Optional customer diagnostics reuse this journal pass. Forward the raw
   -- flat record so early residual writes retain their own native kind/units,
   -- instead of being confused with the Quarter-only late final-score writes.
   if kind and CSC_CUSTOMER_PLACEMENT_WATCH then
    local safeCustomer=pcall(CSC_CUSTOMER_PLACEMENT_WATCH.Record,record,offset+ordinal,generation)
    if not safeCustomer then emit('FAULT',{turn=Game.GetCurrentGameTurn(),error='Customer journal dispatch failed'})end
   end
   if kind=='final'or kind=='best'or kind=='location'or kind=='request'or kind=='pv'or kind=='decline'then
    local row={}
    for _,name in ipairs({'version','generation','player','city','district','plot','base','result','reason','eligible'})do
     row[name]=assert(number(record,name))
    end
    row.nativeOrdinal=offset+ordinal
    row.reservationId=number(record,'reservationId');row.phase=number(record,'phase')
    row.observedTurn=Game.GetCurrentGameTurn()
    -- The same CE drain contains vanilla winners. Dispatch before the Quarter
    -- filter, without another drain or native call. This is a cached district
    -- comparison total, not a fresh score at foundation. existingDistrict is
    -- only qualified by CE for managed Quarters, never for vanilla districts.
    row.nativeKind=kind
    if (kind=='best'or kind=='decline')and CSC_AI_PLANNING_WATCH then
     local ok,error=pcall(CSC_AI_PLANNING_WATCH.Native,row)
     if not ok then emit('FAULT',{turn=Game.GetCurrentGameTurn(),error=error})end
    end
    if watched[row.district]and kind~='decline'then
     -- Physical district presence is qualified on selection records only.
     -- A native PV's default field is not a fresh footprint observation.
     if kind=='best'or kind=='location'then row.existingDistrict=number(record,'existingDistrict')end
     row.observedTurn=Game.GetCurrentGameTurn()
     local id=key(row.player,row.city,row.district,row.plot)
     if kind=='final'then
      -- Last native write for this identity, not an assertion that this write
      -- caused a later choice. Retained plans may outlive a packet.
      lastWrite[id]=row;writes[id]=row
     else
      local bid=offers[id];local write=lastWrite[id]
      row.bidVersion=bid and bid.version;row.bidQ8=bid and bid.finalQ8
      row.bidAdjacency=bid and bid.adjacency
      row.bidEconomicQ8=bid and bid.economicQ8;row.bidPreferenceQ8=bid and bid.preferenceQ8
      -- These are the facts at publication, not a fresh admission result at
      -- comparison or at this later drain. The actual native bid/write/result
      -- remains separate from eligibility and eventual construction.
      row.bidCapacityUsed=bid and bid.capacityUsed;row.bidCapacityAllowed=bid and bid.capacityAllowed
      row.bidCapacityPopulation=bid and bid.capacityPopulation
      row.bidCapacityState=bid and bid.capacityState
      if not bid and managedDefaults[row.player..':'..row.district]then
       row.bidVersion=publicationVersion;row.bidQ8=managedDefaults[row.player..':'..row.district];row.fallback=true
      end
      row.lastWriteVersion=write and write.version;row.lastWriteQ8=write and write.result
      row.lastWriteOrdinal=write and write.nativeOrdinal
      if kind=='pv'and row.plot==-1 then row.aggregate=true end
      if kind=='best'then best[#best+1]=row
      else emit(kind=='location'and'LOCATION'or kind=='request'and'REQUEST'or'VALUE',row)end
     end
    end
   end
  end
  if CSC_CUSTOMER_PLACEMENT_WATCH then
   assert(ordinal==math.min(64,total-offset),'Customer shared journal record count differs')
  end
 end
 for _,row in pairs(writes)do emit('WRITE',row)end
 for _,row in ipairs(best)do
  emit('BEST',row)
 end
 emit('DRAIN',{turn=Game.GetCurrentGameTurn(),generation=generation,total=total})
end
local function snapshot(kind,player,cityID,districtID,x,y,districtType,complete)
 local profile=watched[districtType];if not profile then return end
 local city=CityManager.GetCity(player,cityID);local plot=Map.GetPlot(x,y)
 assert(city and plot,'Missing lifecycle city/plot')
 -- Use the live planner's completed-customer filter. An empty district
 -- footprint earns no customer adjacency; Mill geometry is explicitly future.
 local completed={}
 for _,c in Players[player]:GetCities():Members()do
  local districts=c:GetDistricts()
  for i=0,districts:GetNumDistricts()-1 do
   local d=districts:GetDistrictByIndex(i)
   if d and d:IsComplete()then completed[Map.GetPlot(d:GetX(),d:GetY()):GetIndex()]=true end
  end
 end
 local value=CSC_AI_QuarterAdjacencyValue(profile.district.DistrictType,plot,city,player,false,completed)
 local supply=P.ReadSuppliers(Players[player],plot,profile)
 local baseWorking,specWorking=0,0
 for _,v in ipairs(supply.base)do if v.working then baseWorking=baseWorking+1 end end
 for _,v in ipairs(supply.specialty)do if v.working then specWorking=specWorking+1 end end
 local index=plot:GetIndex();local bid=offers[key(player,cityID,districtType,index)]
 emit('SITE',{event=kind,turn=Game.GetCurrentGameTurn(),player=player,city=cityID,
  district=districtType,districtID=districtID,quarterType=profile.district.DistrictType,plot=index,complete=complete,
  base=#supply.base,spec=#supply.specialty,baseWorking=baseWorking,specWorking=specWorking,
  river=plot:IsRiver(),hills=plot:IsHills(),
  eligibleProduction=value.current.production,eligibleGold=value.current.gold,
  millForecastProduction=value.production,millForecastGold=value.gold,millForecastTotal=value.total,
  mill=value.requiresBuilding,bidVersion=bid and bid.version,bidQ8=bid and bid.finalQ8,
  bidAdjacency=bid and bid.adjacency})
 -- Eligible rule totals are geometry, not realised output from an incomplete
 -- or pillaged Quarter. Record each nonzero source to explain +1/+2 sites.
 for _,rule in ipairs(value.details)do
  emit('RULE',{event=kind,turn=Game.GetCurrentGameTurn(),player=player,city=cityID,plot=index,
   rule=rule.rule,yield=rule.yield,count=rule.count,amount=rule.amount,
   activeNow=rule.activeNow,inPlan=rule.inPlan,requiresBuilding=rule.requiresBuilding})
 end
 for _,near in ipairs(Map.GetAdjacentPlots(x,y))do
  local resource=GameInfo.Resources[near:GetResourceType()]
  local improvement=GameInfo.Improvements[near:GetImprovementType()]
  local terrain=GameInfo.Terrains[near:GetTerrainType()]
  local feature=GameInfo.Features[near:GetFeatureType()]
  emit('NEIGHBOR',{event=kind,turn=Game.GetCurrentGameTurn(),plot=index,neighbor=near:GetIndex(),
   owner=near:GetOwner(),resource=resource and resource.ResourceType or '-',
   terrain=terrain and terrain.TerrainType or '-',feature=feature and feature.FeatureType or '-',
   improvement=improvement and improvement.ImprovementType or '-',
   pillaged=near:IsImprovementPillaged(),district=near:GetDistrictType()})
 end
end
-- Physical customer and competing foundations for the benchmark. A Lite
-- review identifies the proposed pair by plot, whereas an operating
-- Service identifies each end by owner and district ID. Retain the bridge
-- even for ordinary districts that never appear in a Quarter's census.
-- Only inspect changed districts after the opening scan. Progress ticks
-- for a known completed district require no additional object lookups.
local ordinary={}
local function ordinarySite(kind,player,districtID,cityID,x,y,districtType,district)
 if not CSC_OBSERVE_SUPPLIER_LOSS or not CSC_OBSERVE_SUPPLIER_LOSS[player] then return end
 local tile=Map.GetPlot(x,y)
 if not tile then return end
 local index=tile:GetIndex()
 local old=ordinary[index]
 local same=old and old.player==player and old.city==cityID and old.id==districtID
 if same and old.complete then return end
 district=district or (Players[player] and Players[player]:GetDistricts():FindID(districtID))
 if not district then return end
 local complete=district:IsComplete()
 if same and not complete then return end
 local event
 if kind=='seed' then event='loaded'
 elseif same then event='completion'
 elseif old and (old.player~=player or old.city~=cityID) then event='ownership-change'
 elseif kind=='added' then event='foundation'
 else event='first-observed' end
 ordinary[index]={player=player,city=cityID,id=districtID,complete=complete}
 emit('OTHER_DISTRICT',{event=event,turn=Game.GetCurrentGameTurn(),player=player,
  city=cityID,plot=index,district=districtType,districtID=districtID,complete=complete})
end
local function inspect(kind,player,districtID,cityID,x,y,districtType)
 if not watched[districtType]then
  ordinarySite(kind,player,districtID,cityID,x,y,districtType)
  return
 end
 local city=CityManager.GetCity(player,cityID)
 local district=Players[player]and Players[player]:GetDistricts():FindID(districtID)
 if not city or not district then
  -- Ownership/city bookkeeping may invalidate an event's old identity before
  -- Gameplay receives it. Do not invent a foundation or abort the policy.
  -- Keep the raw clock/identity and let the next live census discover the
  -- surviving object, explicitly as first-observed/ownership-change.
  emit('DEFERRED',{event=kind,turn=Game.GetCurrentGameTurn(),player=player,city=cityID,
   district=districtType,districtID=districtID,x=x,y=y,reason=not city and'city-unavailable'or'district-unavailable'})
  return
 end
 local index=Map.GetPlot(x,y):GetIndex();local previous=seen[index]
 local complete=district:IsComplete()
 if previous and(previous.player~=player or previous.city~=cityID)then
  snapshot('ownership-change',player,cityID,districtID,x,y,districtType,complete)
 elseif not previous or previous.districtID~=districtID then
  snapshot(kind=='added'and'foundation'or'first-observed',player,cityID,districtID,x,y,districtType,complete)
  -- Purchases/instant construction can first appear already complete. Keep
  -- both lifecycle clocks; a later progress callback must not count it twice.
  if kind=='added'and complete then
   snapshot('completion',player,cityID,districtID,x,y,districtType,complete)
  end
 elseif not previous.complete and complete then
  snapshot('completion',player,cityID,districtID,x,y,districtType,complete)
 end
 seen[index]={player=player,city=cityID,districtID=districtID,complete=complete}
end
local function safe(callback,...)
 local ok,error=pcall(callback,...)
 if not ok then emit('FAULT',{turn=Game.GetCurrentGameTurn(),error=error})end
end
-- Optional benchmark observer. Compare the six neighbors of each existing
-- Quarter at successive turn boundaries. Keep the previous footprint so a
-- district covering the last working supplier can be distinguished from
-- pillage, lost ownership, or a resource disappearing. A captured Quarter
-- starts a new history. This observer never participates in a Builder bid.
local supplierHistory={}
if CSC_OBSERVE_SUPPLIER_LOSS and GameInfo.Districts then
 -- Native district indices vary with the loaded mods. Record this world's
 -- lookup once so an unrelated Campus can be distinguished from a customer.
 for district in GameInfo.Districts() do
  emit('DISTRICT_INDEX',{index=district.Index,districtType=district.DistrictType})
 end
end
-- A harvested resource can disappear between two supplier censuses. Capture
-- the stock operation and the acting unit's tile while the unit still exists.
-- A last-charge unit may already be gone; the boundary census still records
-- that loss. This subscription is only installed by the benchmark.
local harvest=UnitOperationTypes and UnitOperationTypes.HARVEST_RESOURCE
if CSC_OBSERVE_SUPPLIER_LOSS and harvest and Events.UnitOperationStarted then
 Events.UnitOperationStarted.Add(function(player,unitID,operation)
  if operation~=harvest or not CSC_OBSERVE_SUPPLIER_LOSS[player] then return end
  safe(function()
   local unit=Players[player]:GetUnits():FindID(unitID)
   local plot=unit and Map.GetPlot(unit:GetX(),unit:GetY())
   if plot then
    emit('HARVEST',{turn=Game.GetCurrentGameTurn(),player=player,unit=unitID,plot=plot:GetIndex()})
   end
  end)
 end)
 emit('HARVEST_OBSERVER',{operation=harvest,turn=Game.GetCurrentGameTurn()})
end
local function observeSuppliers(player,district,profile)
 local site=Map.GetPlot(district:GetX(),district:GetY())
 local id=site:GetIndex()
 local owner=player:GetID()
 local supply=P.ReadSuppliers(player,site,profile)
 local turn=Game.GetCurrentGameTurn()
 local past=supplierHistory[id]
 if past and past.owner==owner and past.turn==turn-1 and past.district==district:GetID() then
  for _,class in ipairs({'base','specialty'})do
   local working,wasWorking=false,false
   for _,material in ipairs(supply[class])do working=working or material.working end
   for _,old in ipairs(past.supply[class])do
    wasWorking=wasWorking or old.working
    -- All former working suppliers are listed when several disappear in a
    -- single interval. Count one loss per turn, Quarter and material class.
    if (#supply[class]==0 or (old.working and not working)) then
     local plot=Map.GetPlotByIndex(old.plot)
     local newResource=GameInfo.Resources[plot:GetResourceType()]
     emit('SUPPLIER_LOSS',{turn=turn,player=owner,quarter=id,quarterType=profile.district.DistrictType,class=class,supplier=old.plot,
      resource=old.resource,district=plot:GetDistrictType(),ownerAfter=plot:GetOwner(),
      resourceAfter=newResource and newResource.ResourceType or '-',pillaged=plot:IsImprovementPillaged(),
      improvementAfter=plot:GetImprovementType(),wonderAfter=plot.GetWonderType and plot:GetWonderType(),
      districtID=district:GetID(),lastDeposit=#supply[class]==0,
      lastWorking=old.working and not working})
    end
   end
   -- Record transitions only. The first working input can be a new
   -- development or a recovery. Join it to an earlier loss by owner,
   -- district and class before calling it a recovery. Keep every working
   -- plot so a second supplier never looks like a repair of the old one.
   if working and not wasWorking then
    for _,material in ipairs(supply[class])do
     if material.working then
      emit('SUPPLIER_ONLINE',{turn=turn,player=owner,quarter=id,districtID=district:GetID(),
       class=class,supplier=material.plot,resource=material.resource})
     end
    end
   end
  end
 end
 supplierHistory[id]={owner=owner,turn=turn,district=district:GetID(),supply=supply}
end
local function scan(kind)
 -- Seed city-states too: a later captured Quarter must not look newly founded
 -- merely because its original owner was outside the Lua/CE scoring cohort.
 for _,player in ipairs(PlayerManager.GetAlive())do
  for _,city in player:GetCities():Members()do
   local districts=city:GetDistricts()
   for i=0,districts:GetNumDistricts()-1 do
    local d=districts:GetDistrictByIndex(i)
    if d and watched[d:GetType()]then
     if CSC_OBSERVE_SUPPLIER_LOSS and CSC_OBSERVE_SUPPLIER_LOSS[player:GetID()] then
      observeSuppliers(player,d,watched[d:GetType()])
     end
     if kind=='seed'then
      local index=Map.GetPlot(d:GetX(),d:GetY()):GetIndex()
      seen[index]={player=player:GetID(),city=city:GetID(),districtID=d:GetID(),complete=d:IsComplete()}
      snapshot('loaded',player:GetID(),city:GetID(),d:GetID(),d:GetX(),d:GetY(),d:GetType(),d:IsComplete())
     else inspect('poll',player:GetID(),d:GetID(),city:GetID(),d:GetX(),d:GetY(),d:GetType())end
    elseif d and kind=='seed' and CSC_OBSERVE_SUPPLIER_LOSS then
     ordinarySite(kind,player:GetID(),d:GetID(),city:GetID(),d:GetX(),d:GetY(),d:GetType(),d)
    end
   end
  end
 end
end
local publish=B and B.Publish
local function observedPublication(version,width,height,count,players,entries,...)
 safe(drain)
 local accepted,message=publish(version,width,height,count,players,entries,...)
 if accepted then
  offers={}
  publicationVersion=version;managedDefaults={}
  for _,scope in ipairs(select(14,...)or{})do
   managedDefaults[scope.player..':'..scope.district]=scope.fallbackQ8
  end
  for _,entry in ipairs(entries)do
   if watched[entry.district]then
    offers[key(entry.player,entry.city,entry.district,entry.plot)]={version=version,
     finalQ8=entry.finalQ8,adjacency=entry.adjacency,economicQ8=entry.economicQ8,preferenceQ8=entry.preferenceQ8,
     capacityUsed=entry.capacityUsed,capacityAllowed=entry.capacityAllowed,capacityPopulation=entry.capacityPopulation,
     capacityState=entry.capacityState}
   end
  end
 end
 return accepted,message
end
-- Timing replays need physical district events. They leave the publisher
-- untouched so transferring CE's journal cannot dominate the measured pass.
if not CSC_LIFECYCLE_ONLY then B.Publish=observedPublication end
safe(scan,'seed')
Events.DistrictAddedToMap.Add(function(...)safe(inspect,'added',...)end)
Events.DistrictBuildProgressChanged.Add(function(player,district,city,x,y,kind)
 safe(inspect,'progress',player,district,city,x,y,kind)
end)
-- Poll only existing Quarters once per turn as an explicit fallback. A missed
-- event is labelled first-observed, never silently called a foundation.
GameEvents.OnGameTurnStarted.Add(function()safe(scan,'poll')end)
CSC_QUARTER_PLACEMENT_WATCH={Drain=function()safe(drain)end}
print('CSC_QUARTER_WATCH_INSTALLED',Game.GetCurrentGameTurn())
