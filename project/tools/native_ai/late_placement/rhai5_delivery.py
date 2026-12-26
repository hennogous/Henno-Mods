"""Stage both native Lite profiles on the same pinned CSC gameplay package.

Historical adapter for pre-Lite installs with a Full publisher. Their
original CE selectors stay frozen here. Current ModBuddy builds always
load Lite and only gate the Workshop marker on RHAI5.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET

from driver import HERE, ROOT, load, read, require
import lightweight_guidance as lite
from rhai5_saved_building_replay import opening_policy, paired_start_policy


RHAI5 = '7c2356d0-dec0-476d-9e7b-02d697dde6b2'
DEV_CE = '2f6d8f0e-5b9a-4a3e-8c55-7d2b6e1c9a40'
TEST_CE = 'a6ce92d2-7814-473e-b05f-153c1d9c62e6'
CSC = 'c5e66bd1-d804-443b-ac3d-1917a20dba3c'
MARKER = 'ModSupport/ModSupport_RHAI5_Lite.sql'
SQL = 'Data/CSC_Q_ALL_AI_Lite.sql'
LUA = 'Lua_UI/AI/CSC_AI_Lite.lua'
FILES = (MARKER, SQL, LUA)
MANIFEST = 'Civ Supply Chains.modinfo'
ENTRY = 'Lua_UI/AI/CSC_AI_BakersGameplay.lua'
CONNECTOR = 'Data/CSC_Q_ALL_AI_Connectors.sql'


def profile():
    """Build just the native additions measured in the three seller48 games.

    The selector helpers generate unrestricted gameplay code when no fixture
    is provided. Their source order matters because the Lua functions share
    file-local tables. The proof below compares the entire result with the
    measured treatment, including the city review schedule and query timing.
    """
    pieces = [
        'local reliefWeight=6', lite.city_sites_source(False),
        lite.paired_layout_source(False), read(HERE/'layout_floor.lua'),
        'pairPolicy.guardFrontier=true', 'pairPolicy.releaseAmbiguousFloor=true',
        lite.vocabulary_source(cue_cache=True),
        lite.service_investments_source(record_customer_hint=True),
        read(HERE/'ai_lite_customer_strength.lua'), read(HERE/'ai_lite_chain_opportunities.lua'),
        read(HERE/'ai_lite_operating_customer.lua'), lite.supply_guard_source(customer_guard_threshold=True),
        read(HERE/'ai_lite_producer_value.lua'), read(HERE/'ai_lite_city_building_value.lua'),
        lite.service_customer_source(None,250,neighboring_quarters=True,weighted_sites=True,clue_limit=3),
        'servicePolicy.deferFirstReview=true', read(HERE/'local_material_guidance.lua'),
        lite.responsive_reviews_source(coalesce_growth_reviews=False),
    ]
    script = ('do\n'+'\n'.join(pieces)+'\nend\n').encode()
    sql = b'\n'+(HERE/'no_base_city_rules.sql').read_bytes()+lite.relief_sql(6)
    for name in ('city_vocabulary_rules','supplier_job_candidate','service_investment_rules',
                 'ai_lite_investment_types','ai_lite_supply_guard','ai_lite_producer_value',
                 'ai_lite_customer_strength','ai_lite_customer_guard_threshold'):
        if name=='ai_lite_producer_value':
            # The common generator can bind to a plot or to a city. Only
            # the latter survives capture and cross-city buyer changes here.
            sql += (b'\nCREATE TEMP TABLE CSC_AI_LiteCityBuildingTrial(Enabled INTEGER PRIMARY KEY); '
                    b'INSERT INTO CSC_AI_LiteCityBuildingTrial VALUES(1);\n')
        sql += b'\n'+(HERE/(name+'.sql')).read_bytes()
    sql += lite.ready_buyer_sql(12)+lite.service_customer_sql(weighted_sites=True)+lite.ready_producer_sql(48)
    return opening_policy(script,sql,'followthrough')


def verify_reference(folder):
    """Reproduce the archived policy that created a midgame checkpoint.

    The live selector is consolidated. Its decisions are compared against
    these same modules in test_rhai5_delivery, independently of save identity.
    """
    lua, sql = profile()
    if (folder/'protocol.json').is_file():
        version=load(folder/'protocol.json').get('workshop_trial')
        require(version in ('seller48','prepareBoth','closeTrade'),'Unknown Workshop reference')
        if version=='prepareBoth':
            lua=paired_start_policy(lua,early=True)
            sql+=lite.ready_buyer_sql(48)
        elif version=='closeTrade':
            # The Nuri checkpoint was written by the graded last-building
            # treatment. Reconstruct both of its files before reusing the save.
            lua,sql=opening_policy(lua,sql,'closeTrade')
    base = ROOT/'Civ Supply Chains'
    expected = {'local-gameplay.lua':lua+read(base/ENTRY).encode(),
                'vocabulary-connectors.sql':(base/CONNECTOR).read_bytes()+sql}
    for name, data in expected.items():
        require(data.replace(b'\r\n',b'\n')==(folder/name).read_bytes().replace(b'\r\n',b'\n'),
                'Workshop delivery differs from the measured policy in '+name)


def criteria():
    """Select a single Lite runtime, with an earlier Workshop marker if needed.

    Both known CE releases prefer Full unless the player opts out. When
    both CE IDs are present, the public ID wins so neither action repeats.
    """
    result=[]
    for suffix, enabled, absent in (
            ('Native',None,(DEV_CE,TEST_CE)),
            ('DevOff',DEV_CE,()),
            ('LocalOff',TEST_CE,(DEV_CE,))):
        for workshop in (False,True):
            prefix = 'CSC_Lite_RHAI5_' if workshop else 'CSC_Lite_'
            gate=ET.Element('Criteria',id=prefix+suffix)
            if workshop:
                ET.SubElement(gate,'ModInUse').text=RHAI5
            for mod in absent:
                ET.SubElement(gate,'ModInUse',inverse='1').text=mod
            if enabled:
                ET.SubElement(gate,'ModInUse').text=enabled
                setting=ET.SubElement(gate,'ConfigurationValueMatches')
                ET.SubElement(setting,'ConfigurationId').text='CSC_ADVANCED_AI_PLANNING'
                ET.SubElement(setting,'Group').text='Game'
                ET.SubElement(setting,'Value').text='0'
            result.append(gate)
    return result


def actions(gates):
    # Files in one UpdateDatabase action can be sorted by filename. A
    # distinct order guarantees the Workshop marker precedes its consumer.
    for kind, order, path in [('UpdateDatabase',800012,MARKER),
                              ('UpdateDatabase',800013,SQL),
                              ('AddGameplayScripts',999990,LUA)]:
        for gate in gates:
            key=gate.get('id')
            if key.startswith('CSC_Lite_RHAI5_') != (path==MARKER):
                continue
            action=ET.Element(kind,id=key+'_'+kind)
            ET.SubElement(ET.SubElement(action,'Properties'),'LoadOrder').text=str(order)
            ET.SubElement(action,'Criteria').text=key
            ET.SubElement(action,'File').text=path
            yield action


def package(manifest, *, trace=False):
    """Return the staged files and manifest. The caller owns installation and restoration."""
    tree=ET.fromstring(manifest)
    require(tree.get('id')==CSC,'Expected the main CSC manifest')
    filters,game,files=(tree.find(k) for k in ('ActionCriteria','InGameActions','Files'))
    require(all(x is not None for x in (filters,game,files)), 'Incomplete ModBuddy output')
    require(all(any(a.findtext('File')==name for a in game) for name in (ENTRY,CONNECTOR)),
            'The main connector or gameplay action is missing')
    gates=criteria()
    require(not {g.get('id') for g in gates}.intersection(g.get('id') for g in filters)
            and not set(FILES).intersection(f.text for f in files), 'Lite profile already present')
    filters.extend(gates)
    for action in actions(gates):
        # Insert without changing the relative order of existing actions.
        def key(row):
            return int(row.findtext('Properties/LoadOrder','0')),row.tag,row.get('id','')
        index=next((i for i,row in enumerate(game) if key(row)>key(action)),len(game))
        game.insert(index,action)
    for name in FILES:
        ET.SubElement(files,'File').text=name
    ET.indent(tree,space='  ')
    base=ROOT/'Civ Supply Chains'
    script=(base/LUA).read_bytes()
    if trace:
        # A short controller replay needs a city-level receipt. Keep the
        # production version quiet and leave all gameplay decisions intact.
        switch=b'local traceLite = false'
        require(script.count(switch)==1,'Unexpected Lite logging switch')
        script=script.replace(switch,b'local traceLite = true',1)
    # Install the manifest last. A failure during staging cannot leave
    # active actions pointing at a half-written source file.
    return {MARKER:(base/MARKER).read_bytes(),SQL:(base/SQL).read_bytes(),LUA:script,
            MANIFEST:ET.tostring(tree,encoding='utf-8',xml_declaration=True)}


def recorded_profile(reference, expected):
    """Verify the actual four files of a ModInUse game before reusing its save."""
    names=(*FILES,MANIFEST)
    require(set(expected)==set(names),'Incomplete Lite opening package')
    payload={name:(reference/'lite-release'/name).read_bytes() for name in names}
    require(all(sha256(data).hexdigest()==expected[name] for name,data in payload.items()),
            'Archived Lite opening package changed')
    return payload


def staged_profile(install, reference, pin=None):
    """Refuse to replace any existing user Lite files."""
    protocol=load(reference/'protocol.json') if (reference/'protocol.json').is_file() else {}
    if protocol.get('lite_release'):
        require(pin is not None,'Use a named pin on a packaged opening')
        recorded_profile(reference,protocol['lite_release'])
    else:
        verify_reference(reference)
    original=(install/MANIFEST).read_bytes()
    if pin is None:
        payload=package(original,trace=True)
    else:
        from lite_release import frozen_payload
        require((pin/'identity.json').is_file(), 'Use a previously pinned release')
        payload=frozen_payload(pin,original)
    require(all(not (install/name).exists() for name in FILES),
            'The installed CSC already has Lite profile files')
    return {install/name:data for name,data in payload.items()}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--verify-reference',type=Path)
    args=parser.parse_args()
    if args.verify_reference:
        verify_reference(args.verify_reference)
    overlay=package(args.manifest.read_bytes())
    args.output.mkdir(parents=True,exist_ok=False)
    for name,data in overlay.items():
        path=args.output/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
        print(name,sha256(data).hexdigest())
