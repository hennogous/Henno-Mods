"""Bounded five-turn autoplay/telemetry mixin, independent of any trial folder.

The caller supplies its existing native interfaces, diagnostics and boundary
decision. This module does not launch Civ, host worlds, choose seeds, install
assets, place foundations or implement restart policy.
"""
import json,os,re,time
from pathlib import Path
from .transport import receive_command,MissingAcknowledgment,NativeLuaFailure
from .presentation_playback import install as install_playback_guard
RESOURCE_ROOT=Path(__file__).resolve().parent
HANDOFF='print("CSC_SHARED_STATE",Game.GetCurrentGameTurn(),AutoplayManager.IsActive(),AutoplayManager.GetTurns(),Game.GetLocalPlayer(),Players[0]:IsHuman(),Players[0]:IsAlive());'
DISASTER_TEMPLATE=(RESOURCE_ROOT/'disaster_playback.lua').read_text(encoding='utf-8')
GUARD=DISASTER_TEMPLATE.replace('__MAX_TURNS__','5')
DIPLOMACY_GUARD=(RESOURCE_ROOT/'diplomacy_playback.lua').read_text(encoding='utf-8')
WONDER_TEMPLATE=(RESOURCE_ROOT/'wonder_playback.lua').read_text(encoding='utf-8')
WONDER_GUARD=WONDER_TEMPLATE.replace('__MAX_TURNS__','5')

def make_controller(base_class,*,diagnostics,boundary_decision,tuner_port,prepare_output=None,state_discovery=None):
 """Compose with validated capture/config/planner interfaces; no native work here.

 base_class must provide __init__(output), states(), state/required_state/seq,
 and its experiment-specific config/capture/scan/Menu/restore methods. Diagnostics
 supplies write(path,value), sha(path), journal(event,**fields), checkpoint(label).
 boundary_decision(turn,target,inactive_count) returns ("wait"|"done",new_count).
 prepare_output(output) optionally binds legacy diagnostic roots before init.
 """
 return type('Controller',(FullGameController,base_class),{
  'diagnostics':diagnostics,'boundary_decision':staticmethod(boundary_decision),
  'tuner_port':staticmethod(tuner_port)if callable(tuner_port)else tuner_port,'prepare_output':staticmethod(prepare_output or(lambda out:None)),
  'state_discovery':staticmethod(state_discovery)if state_discovery else None})

# Stock declaration data and the loaded RHAI5 database give AI colonial war the
# same exit-only selection as formal and surprise war. The Lua guard still
# checks that war is already active and no response can be selected.
EXIT_ONLY_OBSERVER_WARS=frozenset(('DECLARE_SURPRISE_WAR','DECLARE_FORMAL_WAR','DECLARE_COLONIAL_WAR'))
FIRST_MEET_OBSERVER_STATEMENTS=frozenset(('FIRST_MEET_NEAR_RECIPIENT','FIRST_MEET_NEAR_INITIATOR','FIRST_MEET_NO_MANS'))
PASSIVE_OBSERVER_STATEMENTS=frozenset(('WARNING_TOO_MANY_TROOPS_NEAR_ME','DIPLOMATIC_KUDO','DIPLOMATIC_WARNING','DIPLOMATIC_HIDDEN_AGENDA_KUDO','DIPLOMATIC_HIDDEN_AGENDA_WARNING'))
# Choice-bearing prompts are NOT passive messages. This narrow opt-in uses the
# shipped Escape/ExitConversationMode cancellation semantics for the artificial
# observer only; no positive/negative/ignore response is selected. Cancellation
# may have implicit diplomatic effects and is journaled separately as such.
CANCELLABLE_OBSERVER_PROMPTS=frozenset(('WARNING_STOP_SPYING_ON_ME',))

class ObserverEliminated(RuntimeError):
 """The original return player is dead; an inactive counter cannot stop AI-only flow."""

class SourceUpdateHandoff(Exception):
 """Validated read-only ownership handoff, not native failure."""

class StateDiscoveryUnavailable(RuntimeError):
 """Reviewed state discovery exhausted before any Lua command was transmitted."""

class FullGameController:
 def __init__(self,out):
  out=Path(out).resolve();self.prepare_output(out)
  super().__init__(out);self.root=out;self.last_interval_turn=1
  self.session_token='CSC_FULL_ACK_'+str(os.getpid())+'_'
  install_playback_guard(self)
 def states(self):
  if self.state_discovery is None:return super().states()
  # Fresh discovery for EVERY command; only its fixed receive delay is removed.
  # Keep the existing bounded read-only discovery retry when simulation is busy.
  # No Lua command has been transmitted at this point.
  for attempt in range(3):
   try:
    self.discovery_port,self.state=self.state_discovery(self.required_state)
    return self.state
   except RuntimeError as error:
    if str(error)!='No responsive tuner states':raise
    if attempt==2:raise StateDiscoveryUnavailable(str(error))from error
    self.diagnostics.journal('readonly-state-discovery-retry',attempt=attempt+1,no_command_sent=True)
    time.sleep(2)
 def _metadata(self,path,value,warning_event):
  # Optional metadata only. The fsynced journal and unique raw command/reply
  # artifacts remain authoritative; no native command is retried here.
  for attempt in range(5):
   try:
    self.diagnostics.write(path,value)
    return True
   except PermissionError as error:
    if attempt<4:time.sleep(.1)
    else:self.diagnostics.journal(warning_event,path=str(path),number=value.get('number'),phase=value.get('phase'),error=str(error),no_native_command_replayed=True)
  return False
 def publish_active(self,value):
  return self._metadata(self.root/'active-command.json',value,'active-command-metadata-warning')
 def cmd(self,code,state='GameCore_Tuner',label='command',wait=2,check=True):
  # Exactly one send. A missing ACK is ambiguous for controls and mutations;
  # caller must inspect postconditions or fail, never blindly replay them.
  self.seq+=1;n=self.seq;token=self.session_token+str(n)
  artifact_label=re.sub(r'[^A-Za-z0-9_-]','_',str(label))[:64]or'command'
  path=self.root/'pending-commands'/('%04d-%s.lua'%(n,artifact_label));path.parent.mkdir(exist_ok=True);path.write_text(code,encoding='utf-8')
  record={'number':n,'label':label,'artifact_label':artifact_label,'state':state,'lua_sha256':self.diagnostics.sha(path),'source':str(path),'started_unix':time.time(),'sent_at_most_once':True,'ack_token':token}
  self.publish_active(dict(record,phase='discovering'))
  previous=self.required_state;self.required_state=state
  text=''
  try:
   self.states();assert state in self.state,'Required native context unavailable: '+state
   record['discovery_seconds']=time.time()-record['started_unix']
   port=self.discovery_port if self.state_discovery else(self.tuner_port()if callable(self.tuner_port)else self.tuner_port)
   record['port']=port
   self.diagnostics.journal('command-begin',**record) # fsync BEFORE transmission.
   self.publish_active(dict(record,phase='issuing',port=port))
   try:text,ack=receive_command(code,self.state[state],token,port,timeout=max(15,float(wait)),check=check)
   except(MissingAcknowledgment,NativeLuaFailure)as error:text=error.text;raise
   evidence=self.root/'commands'/('%04d-%s'%(n,artifact_label));evidence.parent.mkdir(exist_ok=True)
   evidence.with_suffix('.lua').write_text(code,encoding='utf-8');evidence.with_suffix('.txt').write_text(text,encoding='utf-8')
   phase='acknowledged'if ack else'sent-unconfirmed-requires-postcondition'
   self.publish_active(dict(record,phase=phase,completed_unix=time.time(),port=port))
   self.diagnostics.journal('command-end',number=n,label=label,acknowledged=ack,reply_bytes=len(text));return text
  except BaseException as error:
   evidence=self.root/'commands'/('%04d-%s'%(n,artifact_label));evidence.parent.mkdir(exist_ok=True)
   evidence.with_suffix('.lua').write_text(code,encoding='utf-8');evidence.with_suffix('.txt').write_text(text,encoding='utf-8')
   self.publish_active(dict(record,phase='exception',error=str(error),completed_unix=time.time()))
   self.diagnostics.journal('command-error',number=n,label=label,error=str(error));raise
  finally:self.required_state=previous
 def handoff_for_update(self,turn,details=None):
  """Archive an inactive boundary for a new source owner; no Menu or controls.

  Caller must exit after this receipt and independently verify owner absence
  before changing source. capture() must be its validated read-only observer.
  """
  path=self.root/'source-update-handoff.json'
  assert not path.exists(),'Never replace an archived source handoff'
  self.ready(turn,'source-update-handoff')
  proof=self.state_read('source-update-proof')
  assert proof['turn']==turn and not proof['active']and proof['local_player']==0 and proof['player0_human'],proof
  self.preserve_telemetry();self.capture('source-update-handoff')
  self.diagnostics.checkpoint('source-update-handoff-'+str(turn))
  receipt={'verified':True,'native_turn':turn,'native_pid':self.game_pid,
           'worker_pid':os.getpid(),'proof':proof,'details':details or {},
           'native_controls_issued':0,'world_reloaded':False,'owner_exit_required':True}
  self.diagnostics.journal('source-update-handoff',turn=turn,native_pid=self.game_pid,no_native_control=True)
  self.diagnostics.write(path,receipt)
  return receipt
 def handoff_active_for_update(self,target):
  """Archive the existing finite operation and yield ownership without controls."""
  path=self.root/'source-update-handoff.json'
  assert not path.exists(),'Never replace an ownership receipt'
  proof=self.state_read('active-source-update-proof')
  if not(proof['active']and proof['local_player']==-1 and not proof['player0_human']and target-proof['turn']==proof['remaining']and 0<proof['remaining']<=5):
   self.diagnostics.journal('active-source-update-deferred',proof=proof,no_control=True)
   return {'verified':False,'continue_owner':True,'reason':'Native phase moved before handoff; finish existing operation'}
  self.preserve_telemetry();self.capture('active-source-update-handoff');self.capture_blocker(target)
  final=self.state_read('active-source-update-final')
  if not all(proof[k]==final[k]for k in('turn','active','remaining','local_player','player0_human')):
   self.diagnostics.journal('active-source-update-deferred',proof=proof,final=final,no_control=True)
   return {'verified':False,'continue_owner':True,'reason':'Native phase moved; finish current operation and hand off inactive'}
  self.diagnostics.checkpoint('active-source-update-handoff-'+str(proof['turn']))
  receipt={'verified':True,'kind':'active-finite-operation','native_turn':proof['turn'],'target':target,
           'native_pid':self.game_pid,'worker_pid':os.getpid(),'proof':final,
           'native_controls_issued':0,'world_reloaded':False,'second_activation':False,'owner_exit_required':True}
  self.diagnostics.journal('active-source-update-handoff',**receipt)
  self.diagnostics.write(path,receipt)
  return receipt
 def state_read(self,label):
  for attempt in range(3):
   try:
    raw=self.cmd(HANDOFF,'GameCore_Tuner',label+'-'+str(attempt),wait=1)
    t,a,n,p,h,alive=re.findall(r'CSC_SHARED_STATE\s+(\d+)\s+(true|false)\s+(-?\d+)\s+(-?\d+)\s+(true|false)(?:[ \t]+(true|false))?',raw)[-1]
    row={'turn':int(t),'active':a=='true','remaining':int(n),'local_player':int(p),'player0_human':h=='true','time':time.time()}
    if alive:row['player0_alive']=alive=='true'
    return row
   except(MissingAcknowledgment,OSError,EOFError,IndexError,StateDiscoveryUnavailable):
    if attempt==2:raise
    self.diagnostics.journal('readonly-state-query-retry',label=label,attempt=attempt+1,no_control_replayed=True);time.sleep(2)
 def ready(self,expected,label):
  rows=[];good=0
  for _ in range(12):
   row=self.state_read(label);rows.append(row)
   if row.get('player0_alive')is False:raise ObserverEliminated('Original observer eliminated; native AI-only flow is not bounded by the autoplay counter')
   self.diagnostics.write(self.root/'handoff-readbacks'/(label+'.json'),{'expected_turn':expected,'samples':rows,'read_only':True})
   assert row['turn']==expected,('Unexpected native handoff clock',expected,row)
   good=good+1 if not row['active']and row['local_player']==0 and row['player0_human']else 0
   if good==3:return
   time.sleep(.15) # Three separate native replies, without two-second idle gaps.
  raise RuntimeError('Native handoff did not settle within bounded read-only checks')
 def release_disaster(self,target):
  # Known presentation contexts are independent; absence of one cannot skip another.
  self.states()
  for context,template,marker in [('NaturalDisasterPopup',GUARD,'CSC_DISASTER_RELEASE_REQUESTED'),('DiplomacyActionView',DIPLOMACY_GUARD,'CSC_DIPLOMACY_PLAYBACK_RELEASE_REQUESTED'),('WonderBuiltPopup',WONDER_GUARD,'CSC_WONDER_PLAYBACK_RELEASE_REQUESTED')]:
   if context not in self.state:continue
   proof=self.state_read('playback-core-proof-'+context)
   if not proof['active'] or proof['remaining']<=0 or target-proof['turn']!=proof['remaining']:continue
   if proof['remaining']>5:
    # A save can reopen a disaster or completed Wonder presentation.
    # In Valencia the UI still showed seat zero at T125 while Core had
    # already handed all 33 turns to the observer. Scope the larger
    # budget to these cosmetic handlers in the current replay only.
    span=getattr(self,'_continuous_replay',None)
    if (context not in ('NaturalDisasterPopup','WonderBuiltPopup') or not span or span[1]!=target or
        proof['turn']<span[0] or proof['local_player']!=-1 or proof['player0_human']):continue
    source=WONDER_TEMPLATE if context=='WonderBuiltPopup' else DISASTER_TEMPLATE
    template=source.replace('__MAX_TURNS__',str(span[1]-span[0]))
   if context in ('DiplomacyActionView','WonderBuiltPopup')and(proof['local_player']!=-1 or proof['player0_human']):continue
   code=template
   for name,value in {'CORE_TURN':proof['turn'],'TARGET_TURN':target,'CORE_ACTIVE':proof['active'],'CORE_LOCAL':proof['local_player'],'CORE_HUMAN':proof['player0_human']}.items():code=code.replace('__'+name+'__',str(value).lower())
   raw=self.cmd(code,context,'guarded-playback-'+context+'-'+str(proof['turn']),wait=1)
   row={'context':context,'core_proof':proof,'target':target,'raw':raw,'requested':marker in raw,'gameplay_response_submitted':False,'time':time.time()}
   with(self.root/'playback-recoveries.ndjson').open('a',encoding='utf-8')as f:f.write(json.dumps(row)+'\n')
   if row['requested']:self.diagnostics.checkpoint('playback-release-'+context+'-'+str(self.seq))
  self.dismiss_congress_review(target)
 def dismiss_congress_review(self,target):
  if not getattr(self,'allow_observer_congress_review',False):return
  proof=self.state_read('congress-review-core-proof')
  if not proof['active']or proof['local_player']!=-1 or proof['player0_human']or target-proof['turn']!=proof['remaining']or not(0<proof['remaining']<=5):return
  self.states()
  if 'WorldCongressPopup'not in self.state:return
  if not hasattr(self,'congress_review_attempts'):self.congress_review_attempts=set()
  key=(proof['turn'],target)
  if key in self.congress_review_attempts:return
  code=(RESOURCE_ROOT/'congress_review.lua').read_text(encoding='utf-8')
  for name,value in {'CORE_TURN':proof['turn'],'TARGET_TURN':target,'CORE_ACTIVE':proof['active'],'CORE_LOCAL':proof['local_player'],'CORE_HUMAN':proof['player0_human'],'REMAINING':proof['remaining']}.items():code=code.replace('__'+name+'__',str(value).lower())
  self.congress_review_attempts.add(key) # Reserve before transmission; ambiguity never resends.
  raw=self.cmd(code,'WorldCongressPopup','congress-results-review-'+str(proof['turn']))
  skipped='CSC_CONGRESS_REVIEW_SKIP'in raw and 'CSC_CONGRESS_REVIEW_BEGIN'not in raw
  if skipped:self.congress_review_attempts.remove(key)
  self.diagnostics.write(self.root/'congress-reviews'/f'{proof["turn"]}-{target}.json',dict(core=proof,raw=raw,requested='CSC_CONGRESS_REVIEW_REQUESTED'in raw,shipped_results_acknowledgement=True,votes_or_proposals_submitted=False))
 def capture_blocker(self,target):
  # Capture native session/context state BEFORE any cosmetic view teardown.
  # Diagnostic failures do not trigger controls or hide the original stall.
  try:
   self.states();proof=self.state_read('blocker-core-proof')
   for context in ('DiplomacyActionView','WonderBuiltPopup','NaturalDisasterPopup'):
    if context not in self.state:continue
    raw=self.cmd((RESOURCE_ROOT/'blocker_diagnostics.lua').read_text(encoding='utf-8'),context,'blocker-'+context)
    match=re.search(r'CSC_BLOCKER_DIAGNOSTICS=([^\r\n]+)',raw)
    value=json.loads(match[1])if match else {'raw':raw}
    self.diagnostics.write(self.root/'blocker-diagnostics'/(str(self.seq)+'-'+context+'.json'),{'core':proof,'target':target,'context':context,'native':value,'read_only':True})
  except Exception as error:self.diagnostics.write(self.root/'blocker-diagnostic-warning.json',{'error':str(error),'no_control_replayed':True})
 def dismiss_observer_warning(self,target):
  if not getattr(self,'allow_observer_warning_dismissal',False):return
  proof=self.state_read('warning-dismiss-core-proof')
  if not proof['active']or proof['local_player']!=-1 or proof['player0_human']or target-proof['turn']!=proof['remaining']or proof['remaining']<=0:return
  # A single uninterrupted replay can hit an observer warning on the
  # loaded turn, before even its first five turns have elapsed. Only that
  # controller-owned interval may extend the passive warning window.
  replay=getattr(self,'_continuous_replay',None)
  extended=proof['remaining']>5
  if extended and not (replay and replay[1]==target and replay[0]<=proof['turn'] and 0<target-replay[0]<=50):return
  import csv
  log=self.diagnostics.USER/'Logs/DiplomacyManager.csv'
  if not log.exists():return
  candidates=[];seen_from=set()
  # The caller pins the original AI seats for its map size. Existing
  # Small-map controllers retain their original five-sender scope.
  senders={str(seat) for seat in getattr(self,'observer_warning_senders',range(1,6))}
  for row in reversed(list(csv.reader(log.read_text(encoding='utf-8-sig',errors='replace').splitlines()))):
   row=[v.strip()for v in row]
   if len(row)<5 or row[0]!=str(proof['turn'])or row[1]not in senders or row[2]!='0':continue
   if row[1]in seen_from:continue
   seen_from.add(row[1]) # A newer deal/demand prevents fallback to an old warning.
   if extended and row[4]not in PASSIVE_OBSERVER_STATEMENTS:continue
   cancellable=row[4]in CANCELLABLE_OBSERVER_PROMPTS
   first_meet=row[4]in FIRST_MEET_OBSERVER_STATEMENTS
   # Keep the newest row authoritative even when its phase is ineligible. A
   # pending/response/deal record must never expose an older initial warning.
   # Processing Immediately is the reviewed hidden-view stall; other log phases
   # remain diagnostic. The CSV initiator is not a native session identifier.
   if (cancellable or first_meet) and(len(row)<8 or row[5]!='NONE' or row[6]!='INITIAL'
                      or row[7].replace(' ','')!='ProcessingImmediately'):continue
   if row[4]in PASSIVE_OBSERVER_STATEMENTS or row[4]in EXIT_ONLY_OBSERVER_WARS or first_meet or cancellable:
    candidates.append({'turn':int(row[0]),'from':int(row[1]),'to':0,'initiator_raw':row[3],'statement':row[4],
                       'subtype':row[5]if len(row)>5 else None,'response':row[6]if len(row)>6 else None,
                       'processing':row[7]if len(row)>7 else None})
  if not hasattr(self,'warning_dismissals'):self.warning_dismissals=set()
  if not hasattr(self,'warning_guard_checks'):self.warning_guard_checks={}
  for warning in candidates:
   key=(self.game_pid,proof['turn'],warning['from'],warning['statement'])
   if key in self.warning_dismissals:continue
   checks=self.warning_guard_checks.get(key,0)
   if checks>=4:continue
   self.states()
   if 'DiplomacyActionView'not in self.state:return
   cancellable=warning['statement']in CANCELLABLE_OBSERVER_PROMPTS
   resource=('spy_warning_cancellation.lua'if cancellable else'first_meet_session_dismissal.lua'if warning['statement']in FIRST_MEET_OBSERVER_STATEMENTS else'war_session_dismissal.lua'if warning['statement']in EXIT_ONLY_OBSERVER_WARS else'session_dismissal.lua')
   code=(RESOURCE_ROOT/resource).read_text(encoding='utf-8').replace('__STATEMENT__',warning['statement'])
   code=code.replace('__REPLAY_START__',str(replay[0]) if extended else '')
   for name,value in {'FROM':warning['from'],'CORE_TURN':proof['turn'],'TARGET_TURN':target,'CORE_ACTIVE':proof['active'],'CORE_LOCAL':proof['local_player'],'CORE_HUMAN':proof['player0_human']}.items():code=code.replace('__'+name+'__',str(value).lower())
   self.diagnostics.journal('observer-conversation-cancellation-begin'if cancellable else'observer-warning-dismissal-begin',warning=warning,core=proof,native_pid=self.game_pid,no_response_selected=True,
                            escape_equivalent=cancellable,possible_implicit_diplomatic_effects=cancellable)
   self.warning_dismissals.add(key);self.warning_guard_checks[key]=checks+1
   raw=self.cmd(code,'DiplomacyActionView','dismiss-observer-warning-from-'+str(warning['from']))
   match=re.search(r'CSC_OBSERVER_WARNING_DISMISS_SKIPPED\s+([a-z_]+)',raw)
   explicit_skip=bool(match)and 'CSC_OBSERVER_WARNING_DISMISS_BEGIN'not in raw and 'CSC_OBSERVER_WARNING_DISMISS_REQUESTED'not in raw
   if explicit_skip:self.warning_dismissals.remove(key)
   self.diagnostics.journal('observer-warning-guard-result',key=key,check=checks+1,explicit_skip=explicit_skip,may_recheck=key not in self.warning_dismissals)
   self.diagnostics.write(self.root/'session-dismissals'/(str(self.seq)+'.json'),{'warning':warning,'core':proof,'raw':raw,'requested':'CSC_OBSERVER_WARNING_DISMISS_REQUESTED'in raw,
    'cancelled_observer_conversation':'CSC_OBSERVER_CONVERSATION_CANCELLED'in raw,
    'possible_implicit_diplomatic_effects':cancellable,
    'intervention':('Esc-equivalent observer conversation cancellation; no explicit response/promise/refusal/war/deal selected; possible implicit diplomatic effects'if cancellable else'standard CHOICE_EXIT declines observer first-meet invitation; no AddResponse/statement/turn change'if warning['statement']in FIRST_MEET_OBSERVER_STATEMENTS else'standard exit-only conversation dismissal; no AddResponse/statement/turn change'),
    'guard_resource':resource})
   # A closed newest session must not hide another participant's open one.
   # One mutation maximum per pass; ambiguous transmissions never resend.
   if not(explicit_skip and match[1]in('no_session','session_closed')):return
 def continue_after_victory(self,target,proof):
  """Opt-in fixed endpoint: shipped One More Turn, then remaining budget only.

  A victory can end a finite operation early. This is a separately journaled
  continuation, not a resend: require visible/enabled native UI and a winner,
  then reuse its exact positive remaining budget without SetTurns or replay.
  """
  if not getattr(self,'allow_one_more_turn',False):return False
  endpoint=getattr(self,'study_endpoint',0)
  if proof['active']or not(0<target-proof['turn']==proof['remaining']<=5)or target>endpoint:return False
  if proof['local_player']!=0 or not proof['player0_human']:return False
  if not hasattr(self,'endgame_continuations'):self.endgame_continuations=set()
  key=(proof['turn'],target)
  if key in self.endgame_continuations:return False
  self.states()
  if 'EndGameMenu'not in self.state:return False
  code=(RESOURCE_ROOT/'endgame_playback.lua').read_text(encoding='utf-8')
  for name,value in {'CORE_ACTIVE':proof['active'],'CORE_TURN':proof['turn'],'TARGET':target,'ENDPOINT':endpoint,'REMAINING':proof['remaining'],'CORE_LOCAL':proof['local_player'],'CORE_HUMAN':proof['player0_human']}.items():code=code.replace('__'+name+'__',str(value).lower())
  # Reserve before transmission. Only an explicit guard skip proves that no
  # click occurred and allows a later fresh presentation check.
  self.endgame_continuations.add(key)
  raw=self.cmd(code,'EndGameMenu','one-more-turn-'+str(target))
  requested='CSC_ENDGAME_CONTINUE_REQUESTED'in raw
  self.diagnostics.write(self.root/'endgame-continuations'/f'{target}.json',dict(core=proof,target=target,raw=raw,requested=requested,shipped_one_more_turn=True))
  if not requested:
   if 'CSC_ENDGAME_SKIP'in raw and 'CSC_ENDGAME_CONTINUE_BEGIN'not in raw:self.endgame_continuations.remove(key)
   return False
  after=self.state_read('after-one-more-turn')
  assert proof['turn']<=after['turn']<=target,('One More Turn clock changed unexpectedly',after)
  if after['turn']==target or after['active']:return True
  assert not after['active']and after['local_player']==0 and after['player0_human']and after['remaining']==target-after['turn']and after['remaining']>0,('Remaining operation no longer proven',after)
  self.cmd('assert(not AutoplayManager.IsActive()and Game.GetCurrentGameTurn()=='+str(after['turn'])+' and AutoplayManager.GetTurns()=='+str(after['remaining'])+');AutoplayManager.SetReturnAsPlayer(0);AutoplayManager.SetObserveAsPlayer(-1);AutoplayManager.SetActive(true);print("CSC_ENDGAME_RESUMED_REMAINING",AutoplayManager.GetTurns());','GameCore_Tuner','resume-remaining-after-victory-'+str(target))
  return True
 def resume_active(self,target):
  proof=self.state_read('existing-finite-operation')
  assert proof['active']and target-proof['turn']==proof['remaining']and 0<proof['remaining']<=5,proof
  self.diagnostics.write(self.root/'existing-operation.json',dict(proof,target=target,no_second_activation=True))
  self.capture_blocker(target);self.dismiss_observer_warning(target)
  return self._await_target(target)
 def play_replay(self,target):
  """One short, continuous diagnostic from an already verified save."""
  start=self.last_interval_turn
  if not 0<target-start<=50 or getattr(self,'_continuous_replay',None):
   raise ValueError('Expected one finite replay of at most 50 turns')
  self._continuous_replay=(start,target)
  try:return self.play(target)
  finally:self._continuous_replay=None
 def play(self,target):
  start=self.last_interval_turn
  self.ready(start,'before-'+str(target))
  try:
   self.cmd('Automation.SetActive(false);AutoplayManager.SetDisableAssertsForAutoplay(true);AutoplayManager.SetTurns('+str(target)+'-Game.GetCurrentGameTurn());AutoplayManager.SetReturnAsPlayer(0);AutoplayManager.SetObserveAsPlayer(-1);AutoplayManager.SetActive(true);print("CSC_DIAG_AUTOPLAY",Game.GetCurrentGameTurn(),AutoplayManager.GetTurns(),AutoplayManager.IsActive());','GameCore_Tuner','autoplay-'+str(target),wait=2)
  except MissingAcknowledgment:
   # Civ can enter AI turns before its console sends the acknowledgement.
   # Inspect the existing operation once. Resending SetActive could start a
   # second interval or take control away from a different player.
   proof=self.state_read('verify-transmitted-autoplay-'+str(target))
   if proof.get('player0_alive') is False:raise ObserverEliminated('Original observer eliminated during activation')
   running=(proof['active'] and start<=proof['turn']<target and proof['remaining']==target-proof['turn']
            and proof['local_player']==-1 and not proof['player0_human'])
   finished=(proof['turn']==target and not proof['active'] and proof['remaining']==0
             and proof['local_player']==0 and proof['player0_human'])
   if proof.get('player0_alive') is not True or not (running or finished):raise
   self.diagnostics.journal('autoplay-confirmed-after-missing-reply',start=start,target=target,proof=proof)
  return self._await_target(target)
 def _await_target(self,target):
  interval_seconds=getattr(self,'autoplay_interval_seconds',1800)
  deadline=time.monotonic()+interval_seconds;last=None;changed=time.monotonic();release=0;inactive=0
  while time.monotonic()<deadline:
   time.sleep(.5 if last is None else 1) # Poll state only; never resend activation.
   if(self.root/'native-fault-signal.json').exists():raise RuntimeError('Watchdog observed native fault')
   try:row=self.state_read('progress')
   except StateDiscoveryUnavailable:
    # LSQ failed before any Lua was sent. A busy native turn may outlast the
    # short discovery attempts; keep observing the existing finite operation.
    # Neither its activation nor a potentially transmitted command is retried.
    # The original interval deadline and ten-minute progress bound still apply.
    self.diagnostics.journal('autoplay-readonly-discovery-deferred',target=target,phase='progress',no_control_replayed=True)
    if time.monotonic()-changed>600:raise RuntimeError('No confirmed progress for ten minutes; tuner discovery unavailable')
    continue
   turn=row['turn']
   if row.get('player0_alive')is False:raise ObserverEliminated('Original observer eliminated; preserve and exit without another activation')
   if turn!=last:last=turn;changed=time.monotonic()
   self._metadata(self.root/'live-status.json',dict(row,target=target,endpoint=getattr(self,'study_endpoint',250),worker_pid=os.getpid()),'live-status-metadata-warning')
   request=self.root/'source-update-request.json'
   if request.exists()and row['active']and 0<row['remaining']<=5 and target-turn==row['remaining']and row['local_player']==-1 and not row['player0_human']and json.loads(request.read_text(encoding='utf-8-sig')).get('allow_active_handoff'):
    if getattr(self,'active_handoff_deferred_target',None)!=target:
     receipt=self.handoff_active_for_update(target)
     if receipt['verified']:raise SourceUpdateHandoff('Validated live-operation handoff; exit current owner')
     self.active_handoff_deferred_target=target # Native progress is normal; let the caller hand off inactive.
   if not row['active']:
    if self.continue_after_victory(target,row):inactive=0;changed=time.monotonic();continue
    action,inactive=self.boundary_decision(turn,target,inactive)
    if action=='done':break
   if turn>target:raise RuntimeError('Native autoplay overrun')
   if time.monotonic()-changed>35 and time.monotonic()-release>35:
    try:
     self.capture_blocker(target);self.dismiss_observer_warning(target);self.release_disaster(target)
    except StateDiscoveryUnavailable:
     # Optional presentation checks can race resumed simulation after a popup
     # closes. Return to fresh progress discovery instead of abandoning a
     # healthy game. Guards retain their at-most-once command reservations;
     # ambiguous sends and native Lua errors deliberately remain fatal.
     self.diagnostics.journal('autoplay-readonly-discovery-deferred',target=target,phase='presentation',no_control_replayed=True)
    release=time.monotonic()
   if time.monotonic()-changed>600:raise RuntimeError('Native ten-minute turn stall')
  else:raise TimeoutError(f'Native autoplay exceeded its {interval_seconds}-second interval bound')
  self.ready(target,'after-'+str(target));self.last_interval_turn=target
 def snapshot(self,i,target):
  raw=self.cmd('CSCBASE.snapshot('+str(target)+');','CSC_AdjacencyGameplay','primary-'+str(target),wait=4)
  value=json.loads(re.search(r'CSCBASE_SNAPSHOT=([^\r\n]+)',raw)[1]);assert value['turn']==target
  self.diagnostics.write(self.root/'game-01'/('turn-%03d.json'%target),value);return value
 def supplemental(self,label):
  raw=self.cmd('CSC_SERIES_RESEARCH.Export();','CSC_AdjacencyGameplay','research-'+label,wait=3)
  value=json.loads(re.search(r'CSC_SERIES_RESEARCH=([^\r\n]+)',raw)[1]);assert not value['errors']
  self.diagnostics.write(self.root/'research-latest.json',value);return value
 def preserve_telemetry(self):
  # Best effort BEFORE Menu destroys Lua observer state. Independent failures
  # are recorded so one unavailable export does not suppress all other evidence.
  self.states()
  if'CSC_AdjacencyGameplay'not in self.state:return
  for name,code,pattern in[
   ('research','if CSC_SERIES_RESEARCH then CSC_SERIES_RESEARCH.Export()end;',r'CSC_SERIES_RESEARCH=([^\r\n]+)'),
   ('primary-current','if CSCBASE then CSCBASE.snapshot(Game.GetCurrentGameTurn())end;',r'CSCBASE_SNAPSHOT=([^\r\n]+)'),
   ('builders-current','if CSC_BUILDERS then CSC_BUILDERS.Export(Game.GetCurrentGameTurn())end;',r'CSC_BUILDERS_SNAPSHOT=([^\r\n]+)')]:
   try:
    raw=self.cmd(code,'CSC_AdjacencyGameplay','failure-preserve-'+name,wait=3);match=re.search(pattern,raw)
    if match:self.diagnostics.write(self.root/('failure-preserved-'+name+'.json'),json.loads(match[1]))
   except Exception as error:self.diagnostics.write(self.root/('failure-preserve-'+name+'-warning.json'),{'error':str(error)})
