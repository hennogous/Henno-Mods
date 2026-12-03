"""Supervise one Large benchmark every 15 minutes, through its verified comparison."""
import argparse
import json
import re
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

from driver import ROOT, load, native_inventory, read, require, sha, write_json
from mature_guidance_replay import replace


def recover(root, arm, pins, qualification):
    """Archive only this launch's autosave and logs before the game rotates either."""
    protocol = load(arm/'protocol.json')
    observer_lost = (arm/'observer-eliminated.json').is_file()
    user = Path(pins['userdata'])
    launch = load(arm/'launch-bootstrap.json')['time']
    logfile = user/'Logs/Lua.log'
    require(logfile.stat().st_mtime >= launch, 'No log for the interrupted launch')
    log = read(arm/'previous-Lua.log') if (arm/'previous-Lua.log').is_file() else ''
    log += read(logfile)
    clocks = set(map(int, re.findall(r'CSC_GUIDANCE_CLOCK (\d+) ',log)))
    samples = set(map(int, re.findall(r'CSC_MILESTONE_SERVICE_END\s+(\d+)\s+',log)))
    prior = load(arm/'resumed.json')['turn'] if (arm/'resumed.json').is_file() else 0
    saves = {}
    for save in (Path(pins['saves'])/'auto').glob('AutoSave_*.Civ6Save'):
        m = re.fullmatch(r'AutoSave_(\d+)',save.stem)
        if not m or save.stat().st_mtime < launch:
            continue
        t = int(m[1])
        if prior < t < protocol['turn'] and t%5 == 0 and t in clocks and t in samples:
            saves[t] = save
    require(saves, 'No newer five-turn save with both clock and Service records')
    turn = max(saves)
    data = saves[turn].read_bytes()
    require(data.startswith(b'CIV6'), 'Invalid autosave header')
    archive = arm.with_name(arm.name+'-interrupted-'+str(turn))
    require(not archive.exists(), 'Recovery evidence already exists')
    package = Path(pins['packages']['csc']['path'])
    repairs = []
    # An abrupt shutdown can strand the two staged Lite files. Restore only
    # bytes attributable to this treatment, using the original pinned input.
    for name, key in [('Lua_UI/AI/CSC_AI_BakersGameplay.lua','gameplay_sha256'),
                      ('Data/CSC_Q_ALL_AI_Connectors.sql','active_sha256')]:
        target = package/name
        if sha(target) == qualification[name]:
            continue
        source = ROOT/'Civ Supply Chains'/name
        require(sha(target) == protocol[key] and sha(source) == qualification[name],
                'Unexpected package contents for '+name)
        repairs.append((target,source))
    if protocol['mode'] == 'stock':
        manifest = package / protocol['active_file']
        baseline = root / 'candidate.modinfo'
        if sha(manifest) != sha(baseline):
            require(sha(manifest) == protocol['active_sha256'] and
                    sha(baseline) == qualification[manifest.name], 'Unexpected stock manifest')
            repairs.append((manifest,baseline))
    dest = 'interrupted-T'+str(turn)+'.Civ6Save'
    (arm/dest).write_bytes(data)
    (arm/'interrupted-Lua.log').write_text(log,encoding='utf-8')
    require((arm/'original-preferences.json').is_file(), 'Missing original preferences')
    arm.rename(archive)
    for target,source in repairs:
        replace(target,source.read_bytes())
    write_json(root/(arm.name+'-recovery.json'),dict(save=str(archive/dest),
               preferences=str(archive/'original-preferences.json'),
               surviving_observer=observer_lost))
    return turn


def watch(root, reference, task):
    study = load(root/'study.json')
    seed, = study['seeds']
    qualification = load(reference/'qualification-package.json')
    planned = root/'planned-inputs.json'
    predecessor = load(planned).get('predecessor') if planned.exists() else None
    while True:
        row = dict(time=datetime.now().astimezone().isoformat(),free_gib=round(shutil.disk_usage(root).free/2**30,1))
        try:
            if (root/'comparison.json').is_file():
                row['status'] = 'complete'
                return
            names = [f'{mode}-t{study["endpoint"]}' for mode in ('stock','lite','full')]
            arm = next((root/str(seed)/name for name in names
                        if not (root/str(seed)/name/'measured.json').is_file()),None)
            if arm:
                row['arm'] = arm.name
                if (arm/'live-status.json').exists():
                    row['turn'] = load(arm/'live-status.json')['turn']
            # A live task owns all control, including popup handling. Only an
            # exited task and an idle native inventory permit automatic reload.
            query = subprocess.check_output(['schtasks','/Query','/TN',task,'/FO','LIST'],
                                             text=True,errors='replace')
            if predecessor and not (Path(predecessor)/'comparison.json').is_file():
                row['status'] = 'waiting for preceding comparison'
            elif re.search(r'^Status:\s+Running\s*$',query,re.M|re.I):
                row['status'] = 'controller running'
            elif native_inventory():
                row['status'] = 'waiting for an idle game'
            elif arm and (arm/'protocol.json').is_file():
                row['resume_turn'] = recover(root,arm,study['pins'],qualification)
                subprocess.run(['schtasks','/Run','/TN',task],check=True)
                row['status'] = 'restarted from autosave'
            else:
                # After the host restarts there may be no running worker and
                # no interrupted arm yet. Let the usual worker apply its pins
                # and skip completed games, including a pending comparison.
                attempts = root/'pending-worker-restart.json'
                stage = arm.name if arm else 'comparison'
                previous = load(attempts) if attempts.is_file() else {}
                if previous.get('stage') == stage and time.time()-previous['time'] < 3600:
                    row['status'] = 'inspect queue log after unsuccessful worker restart'
                else:
                    subprocess.run(['schtasks','/Run','/TN',task],check=True)
                    write_json(attempts,dict(stage=stage,time=time.time()))
                    row['status'] = 'started pending worker'
        except Exception as exc:
            row['error'] = str(exc)
        finally:
            with (root/'quarter-hour-checks.ndjson').open('a',encoding='utf-8') as history:
                history.write(json.dumps(row)+'\n')
        time.sleep(15*60)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('reference',type=Path)
    parser.add_argument('task')
    watch(**vars(parser.parse_args()))
