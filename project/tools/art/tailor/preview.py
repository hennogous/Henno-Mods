"""Temporary visualizer comparison at the same plot and camera. No project aliases."""
import sys,time
from pathlib import Path
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'textile'))
import game
from game import n

def comparison(raw):
    # Use the empty Fashion House slot as the second appearance, retaining
    # Workshop + Tailor road, storage and delivery. Restore all installed
    # inputs in game.run even on a failed screenshot or session.
    for source,alias in [('Fashion_House','Tailor_2'),('Classical_Base_04','Classical_Base_03'),
                         ('Classical_Base_04_No_Delivery','Classical_Base_03_No_Delivery')]:
        tag='<m_EntryName text="CSC_TAILORS_{}"/>'
        before=tag.format(source).encode()
        assert raw.count(before)==1,source
        raw=raw.replace(before,tag.format(alias).encode())
    if '--workshop' in sys.argv:
        # Additional forced appearance on the same plot. Retain the normal
        # medieval Workshop in all twelve Tailor-only comparison frames.
        end=raw.index(b'<m_Name text="01 Classical: Textile Workshop 2"/>')
        start=raw.rindex(b'<Element>',0,end)
        row=raw[start:end]
        rule=b'[CITYPROP:CSC_TAILORS_STAGE_2_EFFECT_PRODUCTION_ACTIVE]'
        assert row.count(rule)==1 and b'CSC_TAILORS_Textile_Workshop_2' in row
        row=row.replace(b'm_ElementName text="DEFAULT"',b'm_ElementName text="ARTERA_MODERN"',1)
        raw=raw[:start]+row.replace(rule,b'')+raw[end:]
    ET.fromstring(raw)
    return raw

def preview(r,out,panel,enhanced=False):
    _,site=n.read_targets(r.cmd(n.PLOTS,'GameCore_Tuner','plots'))
    x,y=site
    r.cmd('UI.DeselectAllUnits()', 'PlotInfo', 'deselect')
    frames=[]
    def place(label,key,state,era='MEDIEVAL'):
        if frames:
            r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'clear-'+label)
            time.sleep(.65)
        r.cmd(n.LANDMARK.replace('BAKERS','TAILORS').replace('Bakers','Tailors')%
              (x,y,era),panel,'district-'+label)
        for k,st in [('TEXTILE_WORKSHOP','Worked'),(key,state)]:
            print(r.cmd(n.BUILDINGS.replace('BAKERS','TAILORS').replace("'Worked'",repr(st))%
                  (x,y,repr(k)),panel,'build-'+label+k),flush=True)
    for state in ('Worked','Construction','Pillaged','Unbuilt','restored'):
        for name,key in [('standard','TAILOR'),('sacristan','FASHION_HOUSE')]:
            label=name+'-'+state
            place(label,key,'Worked' if state=='restored' else state)
            for hour in ([13,0] if state=='Worked' else [13]):
                shot=label+('-night' if hour==0 else '')
                print(shot,r.cmd(f'UI.SetAmbientTimeOfDayAnimating(false);UI.SetAmbientTimeOfDay({hour});'
                       'print("HOUR",UI.GetAmbientTimeOfDay())','PlotInfo','time-'+shot),flush=True)
                if not frames:frames.append(n.frame(r,out,panel,shot,site,0,uhd=True))
                else:
                    time.sleep(3)
                    frames.append(n.capture(r,out,shot,panel,(3840,2160),frames[0]['camera']))
                n.write_json(out/'results.json',dict(site=site,frames=frames,service='forced visualizer selection'))
    if '--workshop' in sys.argv:
        place('both-services','FASHION_HOUSE','Worked','MODERN')
        for label,hour in [('both-services',13),('both-services-night',0)]:
            r.cmd(f'UI.SetAmbientTimeOfDay({hour})','PlotInfo','time-'+label)
            time.sleep(4)
            frames.append(n.capture(r,out,label,panel,(3840,2160),frames[0]['camera']))
            n.write_json(out/'results.json',dict(site=site,frames=frames,service='forced visualizer selection'))
    r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'cleanup')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    game.comparison=comparison
    game.preview=preview
    game.run(*map(Path,sys.argv[1:3]))

