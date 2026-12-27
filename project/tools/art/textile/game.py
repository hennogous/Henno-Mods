"""Disposable, renderer-only Workshop comparison. Never edit the project ArtDefs."""
from pathlib import Path
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"firetuner"))
import native_art_feedback as n


def comparison(raw):
    # The visualizer has no city property. Add a Tailor-only preview set that
    # calls the Service asset with exactly the Workshop-only base and camera.
    def duplicate(data, anchor, replace):
        assert data.count(anchor)==1
        i=data.rindex(b'<Element>',0,data.index(anchor))
        j=data.index(b'</Element>',data.index(anchor))+10
        piece=data[i:j]
        for key,val in replace:
            assert piece.count(key)==1
            piece=piece.replace(key,val)
        return data[:j]+b'\n'+piece+data[j:]
    raw=duplicate(raw,b'<m_Name text="TEXTILE WORKSHOP"/>',[
        (b'BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP',b'BUILDING_CSC_TAILORS_TAILOR'),
        (b'TEXTILE WORKSHOP',b'WORKSHOP PREVIEW')])
    raw=duplicate(raw,b'<m_Name text="03 Classical: Textile Workshop"/>',[
        (b'TEXTILE WORKSHOP',b'WORKSHOP PREVIEW'),
        (b'03 Classical: Textile Workshop',b'Workshop Preview')])
    key=b'<m_EntryName text="CSC_TAILORS_Tailor"/>'
    assert raw.count(key)==1
    raw=raw.replace(key,b'<m_EntryName text="CSC_TAILORS_Textile_Workshop_2"/>')
    ET.fromstring(raw)
    return raw


def preview(r,out,panel,enhanced=False):
    _,site=n.read_targets(r.cmd(n.PLOTS,'GameCore_Tuner','plots'))
    x,y=site
    r.cmd('UI.DeselectAllUnits()', 'PlotInfo', 'deselect')
    frames=[]
    for name,key in [('standard','TEXTILE_WORKSHOP'),('service','TAILOR')]:
        for state in ['Worked','Construction','Pillaged']:
            label=name+'-'+state
            if frames:
                r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'clear-'+label)
                time.sleep(.5)
            r.cmd(n.LANDMARK.replace('BAKERS','TAILORS').replace('Bakers','Tailors')%
                  (x,y,'MEDIEVAL'),panel,'district-'+label)
            r.cmd(n.BUILDINGS.replace('BAKERS','TAILORS').replace("'Worked'",repr(state))%
                  (x,y,repr(key)),panel,'build-'+label)
            for hour in ([13,0] if state=='Worked' else [13]):
                shot=label+('-night' if hour==0 else '')
                print(r.cmd(f'UI.SetAmbientTimeOfDayAnimating(false);UI.SetAmbientTimeOfDay({hour});'
                            'print("HOUR",UI.GetAmbientTimeOfDay())','PlotInfo','time-'+shot),flush=True)
                if not frames:
                    frames.append(n.frame(r,out,panel,shot,site,0,uhd=True))
                else:
                    time.sleep(3)
                    frames.append(n.capture(r,out,shot,panel,(3840,2160),frames[0]["camera"]))
                if hour==0 and name=="standard":
                    # The game's WorldInput.lua passes normalized displacement.
                    # Check the less visible window side at several bearings.
                    for spin in (1,2):
                        tag=f"loft-{spin}"
                        r.cmd(f"UI.SpinMap({spin},0)", "PlotInfo","turn-"+tag)
                        time.sleep(1.25)
                        frames.append(n.capture(r,out,tag,panel,(3840,2160),dict(spin=spin)))
                    r.cmd("UI.SpinMap(0,0)", "PlotInfo","restore-view")
        # Re-apply Worked after pillage at the same plot for a visual check.
        # This is a visualizer reset, not a city completing a repair project.
        r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'reset-'+name)
        r.cmd(n.LANDMARK.replace('BAKERS','TAILORS')%(x,y,'MEDIEVAL'),panel,'return-'+name)
        r.cmd(n.BUILDINGS.replace('BAKERS','TAILORS')%(x,y,repr(key)),panel,'restored-'+name)
        time.sleep(3)
        frames.append(n.capture(r,out,name+'-restored',panel,(3840,2160),frames[0]["camera"]))
    # A Workshop by itself uses base 02, with no animated traffic. Add the
    # Fashion House to exercise the real base 04 path and native crane.
    r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'clear-yard')
    r.cmd(n.LANDMARK.replace('BAKERS','TAILORS')%(x,y,'MEDIEVAL'),panel,'delivery-site')
    r.cmd(n.BUILDINGS.replace('BAKERS','TAILORS')%(x,y,"'TEXTILE_WORKSHOP','FASHION_HOUSE'"),
          panel,'delivery-build')
    for i in range(3):
        time.sleep(2)
        frames.append(n.capture(r,out,'delivery-'+str(i),panel,(3840,2160),frames[0]["camera"]))
    r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'remove-district')
    n.write_json(out/'results.json',dict(site=site,frames=frames,service='forced visualizer'))


def stage_two(r,out,panel,enhanced=False):
    """Same inland tile, era, light, vanilla zoom and only one Stage 2 building."""
    _,site=n.read_targets(r.cmd(n.PLOTS,'GameCore_Tuner','plots'))
    x,y=site
    r.cmd('UI.DeselectAllUnits();UI.SetAmbientTimeOfDayAnimating(false);UI.SetAmbientTimeOfDay(13)',
          'PlotInfo','stage-two-daylight')
    frames=[]
    for quarter,key in [('BAKERS','WIND_MILL'),('APOTHECARIES','HERBALIST'),('TAILORS','TEXTILE_WORKSHOP')]:
        label=quarter.lower()
        if frames:
            r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'clear-'+label)
            time.sleep(.65)
        r.cmd(n.LANDMARK.replace('BAKERS',quarter).replace('Bakers',quarter.title())%
              (x,y,'MEDIEVAL'),panel,'district-'+label)
        print(r.cmd(n.BUILDINGS.replace('BAKERS',quarter)%(x,y,repr(key)),panel,'build-'+label),flush=True)
        time.sleep(2)
        frames.append(n.frame(r,out,panel,label,site,0,uhd=True))
    for label in ('tailors-smoke','tailors-late'):
        time.sleep(2)
        frames.append(n.capture(r,out,label,panel,(3840,2160),frames[0]['camera']))
    r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})',panel,'remove-district')
    n.write_json(out/'results.json',dict(site=site,frames=frames,service='standard only'))


def run(blp,folder,stage2=False):
    if n.native_inventory():
        raise RuntimeError('Existing Civ or FireTuner owner, left untouched')
    installed=n.USER/'Mods/Civ Supply Chains'
    library=installed/'Platforms/Windows/BLPs/Landmarks/CSC_Tilebases.blp'
    art=installed/'ArtDefs/CSC_Landmarks.artdef'
    payload={library:blp.read_bytes()}
    if not stage2:
        payload[art]=comparison(art.read_bytes())
    # Civ streams the cooked surfaces separately, including the two normal
    # channels. Swapping the BLP alone leaves the renderer with missing data.
    textures=(blp.parent.parent if blp.parent.name=="Landmarks" else blp.parent)/"SHARED_DATA"
    assert (textures/"TEXTURE_CSC_Atlas_N_TAILORS0").is_file()
    for cooked in textures.glob("TEXTURE_*"):
        dest=library.parent.parent/"SHARED_DATA"/cooked.name
        if not dest.exists() or n.env.sha(cooked)!=n.env.sha(dest):
            payload[dest]=cooked.read_bytes()
    folder.mkdir(parents=True,exist_ok=False)
    original={}
    for p in payload:
        if p.exists():
            (folder/p.name).write_bytes(p.read_bytes())
            original[p.name]=n.env.sha(p)
            assert n.env.sha(folder/p.name)==original[p.name]
    n.write_json(folder/'original.json',original)
    try:
        for p,data in payload.items():
            p.write_bytes(data)
            assert p.read_bytes()==data
        n.write_json(folder/'loaded.json',{p.name:n.env.sha(p) for p in payload})
        n.preview=stage_two if stage2 else preview
        n.main(folder/'frames')
    finally:
        conflicts=[]
        for p,data in payload.items():
            if p.is_file() and p.read_bytes()==data:
                if p.name in original:
                    p.write_bytes((folder/p.name).read_bytes())
                else:
                    p.unlink()  # Newly staged exact bytes only.
            if (n.env.sha(p) if p.is_file() else None)!=original.get(p.name):
                conflicts.append(str(p))
        assert not conflicts,conflicts
        print('Restored library, streamed textures and landmark definitions',flush=True)


if __name__=='__main__':
    # FireTuner replies can contain replacement characters. Redirected
    # Windows consoles otherwise abort a capture while writing the log.
    sys.stdout.reconfigure(encoding="utf-8",errors="replace")
    run(*map(Path,sys.argv[1:3]),stage2="--stage2" in sys.argv[3:])
