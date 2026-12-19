"""One disposable Civ VI art probe, using only game-native commands and generated files.

Run with --output pointing at a fresh study directory. Does not install a mod,
attach to an existing session, or capture any desktop pixels. On Shadow, use
the host Python environment with Pillow and the installed Steam game.
By default the probe uses CSC and official content. --enhanced-camera also
selects the installed Workshop subscription for this run. Preserve the output
directory until session-closed.json and autosave-check.json verify cleanup.
"""
import argparse
import hashlib
import re
import shutil
import sys
import time
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'project/tools/ai_baseline'))
from full_game_controller import environment as env
from full_game_controller.discovery import discover_contexts
from full_game_controller.probe import make_probe_controller, write_json
from full_game_controller.session import NativeSession
from full_game_controller.windows_process import HeldProcess, native_inventory

GAME = "Sid Meier's Civilization VI"
BINARY = Path('C:/Program Files (x86)/Steam/steamapps/common') / GAME / 'Base/Binaries/Win64Steam/CivilizationVI_DX12.exe'
USER = Path.home() / 'Documents/My Games' / GAME
SHOTS = USER / 'Screenshots'
PANEL = 'TunerAssetPreviewPanel'
CAMERA_ID = '577c5284-9691-458c-a861-db802265a325'
CAMERA_SUB = '2484412297'
MAX_ZOOM = Path(__file__).with_name('max_zoom.lua').read_text(encoding='utf-8')
HOST = """
GameConfiguration.SetToDefaults()
GameConfiguration.SetRuleSet('RULESET_EXPANSION_2')
BuildHeadlessGameSetup()
RebuildPlayerParameters(true)
GameSetup_RefreshParameters()
MapConfiguration.SetScript('Continents.lua')
MapConfiguration.SetMapSize('MAPSIZE_TINY')
GameConfiguration.SetParticipatingPlayerCount(4)
GameConfiguration.SetValue('CITY_STATE_COUNT', 3)
GameConfiguration.SetValue('GAME_SYNC_RANDOM_SEED', 18122601)
MapConfiguration.SetValue('RANDOM_SEED', 18122602)
ReleasePlayerParameters()
HideGameSetup()
Automation.SetAutoStartEnabled(true)
Network.HostGame(ServerType.SERVER_TYPE_NONE)
"""
# Revealing the map can start wonder cinematics that take over the camera.
# Stay inside initial line of sight. Prefer a bare flat site away from units.
PLOTS = """
local pid=Game.GetLocalPlayer()
assert(pid>=0)
local vis=PlayersVisibility[pid]
local units={}
for _,u in Players[pid]:GetUnits():Members() do
 units[Map.GetPlot(u:GetX(),u:GetY()):GetIndex()]=true
end
local site=nil
for which=2,1,-1 do
 local best,chosen=1e9,nil
 for i=0,Map.GetPlotCount()-1 do
  local p=Map.GetPlotByIndex(i)
  if vis:IsVisible(i) and not units[i] and not p:IsWater() and not p:IsImpassable() and p:GetOwner()<0 and (not site or site:GetIndex()~=i) then
    local score=(p:IsHills() and 4 or 0)+(p:GetFeatureType()>=0 and 16 or 0)+(p:GetResourceType()>=0 and 8 or 0)
    if site then score=-math.abs(p:GetX()-site:GetX())-math.abs(p:GetY()-site:GetY()) end
    if score<best then best=score; chosen=p end
  end
 end
 assert(chosen)
 site=chosen
 print('ART_PLOT',which,site:GetX(),site:GetY(),site:GetFeatureType(),site:GetResourceType())
end
print('ART_TURN',Game.GetCurrentGameTurn(),pid)
"""
# FireTuner Debug/LandmarkVisualizer.ltp places renderer-only landmarks.
# This never grants a city a real district and cannot test Service gating.
LANDMARK = """
local x,y=%d,%d
local a=AssetPreview
local index=nil
for i=0,a.GetDistrictCount()-1 do
 if a.GetDistrictName(i)=='DISTRICT_CSC_BAKERS_QUARTER' then index=i end
end
print('ART_DISTRICT',a.GetDistrictCount(),index)
assert(index,'Bakers Quarter missing')
local civ=GameInfo.Civilizations['CIVILIZATION_ROME'].Hash
local era=GameInfo.Eras['ERA_%s'].Index
print('ART_ERA',era)
a.CreateDistrictAt(x,y,civ,era,0,6,'Worked',index)
"""
BUILDINGS = """
local x,y=%d,%d
for _,key in ipairs({%s}) do
 local b=assert(GameInfo.Buildings['BUILDING_CSC_BAKERS_'..key])
 AssetPreview.CreateBuildingAt(x,y,'Worked',b.Index)
 print('ART_BUILDING',key,b.Index)
end
"""

def files():
    return {p.name: (p.stat().st_size, p.stat().st_mtime_ns)
            for p in SHOTS.glob('Civ6Screen*.tga')}


def capture(r, out, label, panel, size=(1920, 1080), camera=None):
    """Require one new decodable TGA. Animation makes hash changes inconclusive."""
    before = files()
    width, height = size
    r.cmd(f'AutoProfiler.RunCommand("ss settings {width} {height} 0 0"); '
          'AutoProfiler.RunCommand("screenshot noui");', panel, label)
    deadline = time.monotonic() + 22
    while time.monotonic() < deadline:
        time.sleep(.5)
        fresh = files().keys() - before.keys()
        if len(fresh) > 1:
            raise RuntimeError('Ambiguous native captures')
        if not fresh:
            continue
        path = SHOTS / next(iter(fresh))
        try:
            with Image.open(path) as im:
                im.load()
                rgb = im.convert('RGB')
        except OSError:
            # Civ may still have the file open for writing.
            continue
        record = dict(label=label, camera=camera, path=str(path), sha256=env.sha(path),
                      size=rgb.size, pixels=hashlib.sha256(rgb.tobytes()).hexdigest(),
                      contrast=ImageStat.Stat(rgb.convert('L')).stddev[0])
        rgb.save(out / (label + '.png'))
        write_json(out / (label + '.json'), record)
        print(label, path.name, rgb.size, camera, flush=True)
        if rgb.size != size or record['contrast'] < 1:
            raise RuntimeError('Unexpected dimensions or blank screenshot')
        return record
    raise TimeoutError('No new native TGA for ' + label)


def restore_autosaves(auto, out, *, start_turn=1):
    """After verified shutdown, retain the test saves and restore the old set."""
    backup = out / 'auto-before'
    probe = out / 'auto-probe'
    previous = env.manifest(backup)
    current = env.manifest(auto)
    changed = [name for name in current if current[name] != previous.get(name)]
    # Civ also rotates the active saves into auto/prev. Only accept those
    # files when each is a byte-for-byte match for a pre-launch active save.
    # A late-era start uses the game turn number, e.g. Medieval at 0136.
    unexpected = set(changed) - {'AutoConfigGame_01.Civ6Cfg', f'AutoSave_{start_turn:04d}.Civ6Save'}
    for name in changed:
        path = Path(name)
        if path.parent == Path('prev') and current[name] == previous.get(path.name):
            unexpected.discard(name)
    if unexpected:
        raise RuntimeError(f'Unexpected changes {unexpected}. Original autosaves in {backup}')
    probe.mkdir()
    for name in changed:
        (probe / name).parent.mkdir(exist_ok=True)
        shutil.move(str(auto / name), probe / name)
    shutil.copytree(backup, auto, dirs_exist_ok=True)
    if previous != env.manifest(auto):
        raise RuntimeError('Autosave restoration mismatch')
    write_json(out / 'autosave-check.json', dict(restored=True, files=len(previous)))


def read_targets(raw):
    rows = sorted(re.findall(r'ART_PLOT\s+(\d+)\s+(\d+)\s+(\d+)', raw))
    targets = [(int(x), int(y)) for _, x, y in rows]
    if [row[0] for row in rows] != ['1', '2'] or len(set(targets)) != 2:
        raise RuntimeError('No pair of visible sites')
    return targets


def frame(r, out, panel, label, xy, zoom, *, uhd=False):
    # Firaxis Debug/Demo.ltp uses 0 for close and 1 for wide. Set the
    # distance after panning. A zero third argument to LookAtPlot alone
    # left the map at its prior distance in the first camera test.
    x, y = xy
    r.cmd(f'UI.LookAtPlot({x},{y});', 'PlotInfo', label + '-camera')
    time.sleep(1)
    r.cmd(MAX_ZOOM if zoom == 0 else f'UI.SetMapZoom({zoom})', 'PlotInfo', label + '-zoom')
    time.sleep(3)
    result = r.cmd("print('ART_ZOOM',UI.GetMapZoom())", 'PlotInfo', label + '-read')
    actual = float(re.search(r'ART_ZOOM\s+([-+.0-9eE]+)', result)[1])
    camera = dict(plot=xy, requested=zoom, actual=actual)
    size = (3840, 2160) if uhd else (1920, 1080)
    return capture(r, out, label, panel, size, camera)


def enable_camera(r, out):
    """Opt into just this subscription after saving and verifying the clean profile."""
    code = f"""
local camera=nil
for _,m in ipairs(Modding.GetInstalledMods()) do
 if m.Id=='{CAMERA_ID}' then
  assert(not camera and tostring(m.SubscriptionId)=='{CAMERA_SUB}', 'Unexpected camera mod')
  camera=m
 end
end
assert(camera, 'Enhanced Camera subscription missing')
Modding.EnableMod(camera.Handle,true)
"""
    r.cmd(code, 'MainMenu', 'enable-enhanced-camera')
    r.wait('MainMenu', 90)
    selected = env.flags(r, 'verify-camera-profile')
    enabled = {k for k, v in selected['mods'].items() if v}
    if enabled != {env.CSC, CAMERA_ID}:
        raise RuntimeError('Unexpected camera profile')
    write_json(out / 'camera-profile.json', dict(enabled=sorted(enabled), workshop=CAMERA_SUB))


def preview(r, out, panel, enhanced=False):
    initial = capture(r, out, 'initial', panel)
    targets = read_targets(r.cmd(PLOTS, 'GameCore_Tuner', 'plots'))
    other, site = targets
    x, y = site
    r.cmd('UI.DeselectAllUnits()', 'PlotInfo', 'deselect')
    frames = [initial, frame(r, out, panel, 'terrain-a', other, .5),
              frame(r, out, panel, 'terrain-b', site, .5)]
    # Preview ignores prerequisites. Recreate each era with the full hero set.
    # Medieval and Renaissance both use ARTERA_CLASSICAL in Eras.artdef.
    # CSC_Landmarks has no Bakery-only base. Keep the mill in place.
    def stage(label, era, heroes):
        if label != 'ancient':
            r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})', panel, 'clear-' + label)
        r.cmd(LANDMARK % (x, y, era), panel, 'preview-' + label)
        if heroes:
            keys = ','.join(repr(key) for key in heroes)
            r.cmd(BUILDINGS % (x, y, keys), panel, 'build-' + label)
        state = dict(game_era=era, heroes=heroes)
        return state

    mill = ['WIND_MILL']
    bakery = mill + ['BAKERY']
    full = bakery + ['CAFE']
    for label, era, heroes in [('ancient', 'ANCIENT', []),
                               ('quarter-only', 'MEDIEVAL', []),
                               ('mill', 'MEDIEVAL', mill),
                               ('with-bakery', 'MEDIEVAL', bakery)]:
        state = stage(label, era, heroes)
        frames.append(dict(frame(r, out, panel, label, site, 0), **state))
    state = stage('full', 'RENAISSANCE', full)
    views = [('close', 0), ('medium', .5), ('wide', 1)]
    if enhanced:
        views.extend([('near-15', .15), ('near-08', .08), ('near-03', .03)])
    for label, zoom in views + [('detail', 0)]:
        frames.append(dict(frame(r, out, panel, label, site, zoom, uhd=label == 'detail'), **state))
    state = stage('modern', 'MODERN', full)
    frames.append(dict(frame(r, out, panel, 'modern', site, 0), **state))
    r.cmd(f'AssetPreview.ClearLandmarkAt({x},{y})', panel, 'remove-district')
    frames.append(frame(r, out, panel, 'cleared', site, 0))
    write_json(out / 'results.json', dict(targets=targets, frames=frames,
                                          enhanced_camera=enhanced, panel=panel))


def main(out, enhanced=False):
    if native_inventory():
        raise RuntimeError('Existing Civ or FireTuner owner, left untouched')
    if out.is_relative_to(USER):
        raise ValueError('Keep probe output outside the Civ user directory')
    out.mkdir(parents=True, exist_ok=False)
    auto = USER / 'Saves/Single/auto'
    backup = out / 'auto-before'
    if auto.is_dir():
        shutil.copytree(auto, backup)
        if env.manifest(backup) != env.manifest(auto):
            raise RuntimeError('Autosave backup mismatch')
    else:
        backup.mkdir()
    write_json(out / 'screens-before.json', files())
    r = make_probe_controller(out)
    s = NativeSession(out, r, inventory=native_inventory, hold=HeldProcess, write=write_json)
    try:
        s.start(lambda: env.launch(SimpleNamespace(binary=BINARY), out))
        print('Started', s.owner.identity, flush=True)
        s.wait_context('MainMenu', 180)
        env.configure(r, out)
        if enhanced:
            enable_camera(r, out)
        s.issue_once('host', HOST, 'MainMenu')
        print('Waiting for map', flush=True)
        for ctx in ['GameCore_Tuner', 'PlotInfo']:
            s.wait_context(ctx, 210)
        time.sleep(6)
        port, states = discover_contexts()
        write_json(out / 'contexts.json', states)
        panel = PANEL if PANEL in states else 'PlotInfo'
        print('Map ready', port, panel, flush=True)
        preview(r, out, panel, enhanced)
    finally:
        if s.owner is not None and s.owner.poll() is None:
            def restore():
                if (out / 'original-preferences.json').exists():
                    env.restore_preferences(r, out)
            s.close(restore_preferences=restore)
        if s.closed:
            restore_autosaves(auto, out)
        print('Closed', s.closed, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--enhanced-camera', action='store_true',
                        help='Temporarily enable Workshop 2484412297 and sample near zooms')
    args = parser.parse_args()
    main(args.output.resolve(), args.enhanced_camera)
