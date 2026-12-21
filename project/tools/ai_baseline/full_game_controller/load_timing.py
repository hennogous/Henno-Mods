"""Time a single host or load operation, independent of autoplay turn clocks.

The controller confirms three stable human-seat samples before handing the
game to a benchmark. Stop there, before the benchmark's own setup and audits.
Older runs recorded both endpoints as wall times. Keep that provenance visible.
"""
import json
import re
from pathlib import Path
from statistics import median

from .log_capture import capture_log_baseline, read_log_delta


def load_kind(key):
    if key == 'load':
        return 'save'
    if key.startswith('host-'):
        return 'fresh'
    return None


def log_boundaries(controller):
    """Only collect phase markers from this request, never yesterday's load."""
    user = getattr(getattr(controller, 'diagnostics', None), 'USER', None)
    if not isinstance(user, Path):
        return {}
    boundaries = {}
    for name in ('LoadGameViewState.log', 'GameEffects.log', 'Modding.log'):
        try:
            boundaries[name] = capture_log_baseline(user / 'Logs' / name)
        except OSError:
            # Logging is optional. Do not retry an issued game operation.
            continue
    return boundaries


def phase_metrics(boundaries):
    logs = {}
    for name, previous in boundaries.items():
        try:
            _, data = read_log_delta(previous.path, previous)
        except (OSError, ValueError):
            continue
        logs[name] = data
    return parse_phases(logs)


def parse_phases(logs):
    """Extract native phase intervals from one controller request's log bytes."""
    metrics = {}
    for name, data in logs.items():
        text = data.replace(b'\x00', b'').decode('utf-8', errors='replace')
        if name == 'LoadGameViewState.log':
            for label, field in (('CONFIGURE_CONTENT', 'content_seconds'),
                                 ('InitializeNewGame', 'new_game_seconds'),
                                 ('InitializeLoadGame', 'load_game_seconds'),
                                 ('GAMECORE_UNSERIALIZE_GAMESTATE', 'unserialize_seconds'),
                                 ('GAMECORE_INITIALIZATION_DONE', 'initialize_seconds'),
                                 ('GameViewState::StartupGame', 'startup_seconds')):
                matches = re.findall(re.escape(label) + r' took (\d+\.\d+) seconds', text)
                if len(matches) == 1:
                    metrics[field] = float(matches[0])
        elif name == 'Modding.log':
            # Time to the next log entry includes the database action. This
            # interval sits inside content configuration. Never add it again.
            for label, field in (
                (r'UpdateDatabase - Loading Data[/\\]CSC_Q_ALL_AI_Lite\.sql','lite_sql_interval_seconds'),
                (r'Saving a debug version of the gameplay database\.','debug_copy_interval_seconds'),
                (r'Performing post configure processing\.','post_config_interval_seconds'),
            ):
                times = re.findall(r'(?m)^\[(\d+\.\d+)\] '+label+r'\s*\n\[(\d+\.\d+)\]',text)
                if len(times) == 1:
                    start, end = map(float,times[0])
                    if end >= start:
                        metrics[field] = round(end-start,3)
        elif name == 'GameEffects.log':
            # Only difference timestamps on this log's own clock. Each
            # interval includes all work between the two native markers.
            times = {}
            for stamp, count, kind in re.findall(
                    r'\[(\d+\.\d+)\][^\n]*?Loaded (\d+) (modifier|requirement|requirementset) definitions',
                    text, re.I):
                key = kind.lower()
                if key in times:
                    times.clear()
                    break
                times[key] = (float(stamp), int(count))
            for key, (_, count) in times.items():
                metrics[key + '_count'] = count
            for a, b in (('modifier', 'requirement'), ('requirement', 'requirementset')):
                if a in times and b in times and times[b][0] >= times[a][0]:
                    metrics[b + '_seconds'] = round(times[b][0] - times[a][0], 3)
    return metrics


def load_sample(folder):
    """Recover comparable historical times only from verified handoffs."""
    folder = Path(folder)
    def read(path):
        return json.loads((folder / path).read_text(encoding='utf-8-sig'))
    try:
        ready = read('session-source-ready.json')
        if ready.get('verified') is not True:
            return None
        if 'loading' in ready:
            return ready['loading']
        operations = [p for p in (folder / 'session-operations').glob('*.json')
                      if load_kind(p.stem) and not p.stem.endswith('-ack-warning')]
        if len(operations) != 1:
            return None
        op = read(operations[0])
        samples = read('handoff-readbacks/session-source-ready.json')['samples']
        if len(samples) < 3 or any(s['turn'] != ready['turn'] or s['active']
                                   or s['local_player'] != 0 or not s['player0_human']
                                   for s in samples[-3:]):
            return None
        duration = samples[-1]['time'] - op['reserved_unix']
        if duration > 0:
            return dict(kind=load_kind(op['key']), turn=ready['turn'],
                        seconds=round(duration, 3), clock='archived_wall')
    except (OSError, KeyError, ValueError, TypeError):
        return None


def summarize_loads(samples):
    """Each launch gets one vote. Separate recoveries from opening saves."""
    groups = {}
    for row in samples:
        if row:
            key = row['kind'] + '_t' + str(row['turn'])
            groups.setdefault(key, []).append(row['seconds'])
    return {key: dict(samples=len(times), median=median(times), maximum=max(times),
                      seconds=times) for key, times in groups.items()}
