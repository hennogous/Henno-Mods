"""Reproduce the private district score with the subscribed RHAI5 tooltip."""
import argparse
import json
from pathlib import Path
import sqlite3
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
MOD = ROOT / 'Civ Supply Chains'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rhai', type=Path, required=True, help='Subscribed RHAI5 directory')
    parser.add_argument('--lua-dependencies', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.lua_dependencies))
    from lupa import LuaRuntime

    # The view must apply with either planner, even when the Lite marker is absent.
    blocks = json.loads((ROOT / 'project/modbuddy/CivSupplyChains.actions.json').read_text(
        encoding='utf-8-sig'))['blocks']
    actions = blocks['inGameActions']
    action, = [a for a in actions if a['id'] == 'CSC_RHAI5_HidePlanningYields']
    gate, = [g for g in blocks['actionCriteria'] if g['attributes']['id'] in action['criteria']]
    rh_id = ET.parse(args.rhai / 'RHAI_V5_Beta.modinfo').getroot().get('id')
    assert action['criteria'] == [gate['attributes']['id']]
    assert gate['children'] == [{'tag': 'ModInUse', 'text': rh_id}]
    assert int(action['properties']['LoadOrder']) > max(
        int(a['properties']['LoadOrder']) for a in actions
        if a['id'] == 'CSC_AI_Connectors' or 'Data/CSC_Q_ALL_AI_Lite.sql' in a.get('files', []))
    sql = (MOD / action['files'][0]).read_text(encoding='utf-8-sig')
    ui = args.rhai / 'core/UI'
    db = sqlite3.connect(':memory:')
    db.executescript((ui / 'lua_reference_tables.sql').read_text(encoding='utf-8-sig'))
    db.executescript("""
        CREATE TABLE Yields (YieldType TEXT PRIMARY KEY, Name TEXT);
        INSERT INTO Yields VALUES
            ('YIELD_GOLD','LOC_GOLD'), ('YIELD_OTHER','LOC_OTHER'),
            ('YIELD_CSC_AI_PLACEMENT','LOC_CSC_AI_PLACEMENT_NAME'),
            ('YIELD_CSC_AI_CUSTOMER_SITE','LOC_CSC_AI_PLACEMENT_NAME'),
            ('YIELD_CSC_AI_FUTURE','LOC_OTHER_PRIVATE'),
            ('YIELD_RH_AI','LOC_YIELD_RH_AI');
    """)
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
        include=function() end
        GameCapabilities={HasCapability=function() return true end}
        plot={IsNationalPark=function() return false end, GetIndex=function() return 1 end,
              GetOwner=function() return 0 end, GetWorkerCount=function() return 2 end,
              GetYield=function() return 5 end}
        Players={[0]={GetDistricts=function() return {FindID=function() return plot end} end}}
        GameInfo={Yields=function()
            local i=0
            return function() i=i+1; return rows[i] end
        end}
        function snapshot(id)
            local data={DistrictID=id,Yields={},DistrictYields={}}
            FetchAdditionalData(plot,data)
            return data.Yields,data.DistrictYields
        end
    """)
    lua.execute((ui / 'ToolTip_Adjust.lua').read_text(encoding='utf-8-sig'))

    def refresh():
        lua.globals().rows = lua.table_from([
            lua.table_from(dict(Index=i, YieldType=key, Name=name))
            for i, (key, name) in enumerate(db.execute('SELECT YieldType, Name FROM Yields'))])
        lua.globals().GameInfo.RHAITags = lua.table_from(
            {name: True for name, in db.execute('SELECT YieldName FROM RHAITags')})

    refresh()
    assert lua.globals().snapshot(1)[1]['YIELD_CSC_AI_PLACEMENT'] == 5
    db.executescript(sql)
    db.executescript(sql)
    refresh()
    plot, district = lua.globals().snapshot(1)
    assert dict(district) == {'YIELD_GOLD': 5, 'YIELD_OTHER': 5}
    assert dict(plot) == {'YIELD_GOLD': 10, 'YIELD_OTHER': 10}
    assert dict(lua.globals().snapshot(-1)[0]) == dict(district)
    assert len(lua.globals().rows) == 6
    print('PASS: RHAI5 tile, specialist and district scores hidden, public yields intact')


if __name__ == '__main__':
    main()
