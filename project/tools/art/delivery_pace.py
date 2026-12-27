"""Distance-based timing for the two custom approaches on the shared 68 s clip."""
import numpy as np


def harness(path):
    # The donor origin is off the sled centreline. Ignore the scale used to
    # hide the animal when measuring travel, including at the loop boundary.
    right = path[:, :2, 1]
    return path[:, :2, 3] - 5.2 * right / np.linalg.norm(right, axis=1)[:, None]


def schedule(path, first, last, leaving):
    """Spend time on distance and tight turns. Join the stock lane at its speed."""
    section = path[first:last+1]
    xy = harness(section)
    yaw = np.unwrap(np.arctan2(section[:, 1, 0], section[:, 0, 0]))
    # A short turn almost in place still moves the animal's head and the
    # runners. Budget 10 model units per radian to avoid whipping them around.
    travel = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    work = np.hypot(travel, 10 * np.diff(yaw))
    distance = np.r_[0., work.cumsum()]
    frames = np.arange(first, last+1)
    elapsed = np.arange(len(work)) + .5
    if not leaving:
        elapsed = len(work) - elapsed
    # Ramp over the first/last half second inside the building. Blend to
    # the donor's lane pace over the four seconds nearest the fixed end.
    ramp = np.minimum(elapsed / 15, 1.)
    blend = np.clip(1 - (len(work)-elapsed)/120, 0, 1)
    blend = blend**2 * (3 - 2*blend)
    stock = np.median(work[-30:] if leaving else work[:30])
    cruise = (distance[-1] - stock*blend.sum()) / (ramp - blend).sum()
    goal = np.r_[0., (cruise*(ramp - blend) + stock*blend).cumsum()]
    source = np.interp(goal, distance, frames)
    source[0], source[-1] = first, last
    return source


def pace_approaches(tracks):
    """Re-time loaded travel and empty return without touching pickup or reset."""
    path = tracks["DonkeyPath"]
    assert len(path) == 2041
    for first, last, leaving in ((60, 540, True), (1170, 1725, False)):
        source = schedule(path, first, last, leaving)
        lower = np.floor(source).astype(int)
        weight = (source-lower)[:, None, None]
        # Cargo has its own crane animation from pickup onwards. On return
        # the hidden load must never be dragged back through the district.
        names = ("DonkeyPath", "Cargo", "Cargo_TipUpright") if leaving else ("DonkeyPath",)
        for key in names:
            track = tracks[key]
            pose = track[lower]*(1-weight) + track[lower+1]*weight
            # Interpolation between unit rotations introduces slight shear.
            # Project back to rigid transforms before exporting via FBX.
            u, _, vt = np.linalg.svd(pose[:, :3, :3])
            pose[:, :3, :3] = u @ vt
            track[first+1:last] = pose[1:-1]


def check_pace(path):
    """Audit the exported 30 Hz path. A turn in place must still show motion."""
    if path.shape != (2041, 4, 4) or not np.isfinite(path).all():
        raise ValueError("Expected 2041 finite matrices")
    xy = harness(path)
    speed = np.linalg.norm(np.diff(xy, axis=0), axis=1)*30
    heading = np.unwrap(np.arctan2(path[:, 1, 0], path[:, 0, 0]))
    motion = np.hypot(speed, 300*np.diff(heading))
    failures = []
    # Compare half-second windows with the pace of their own leg. Exclude
    # start/stop easing, the crane wait, and the concealed end-of-loop reset.
    for label, start, end in (("loaded", 75, 705), ("empty", 1005, 1710)):
        def average(values):
            return np.convolve(values[start:end], np.ones(15)/15, "valid")
        ground = average(speed)
        moving = average(motion)
        typical = np.median(ground)
        print(f"{label} ground speed {ground.min():.2f}-{ground.max():.2f} units/s")
        # A normal tight turn can halve translation. Catch actual pauses
        # and compensating bursts even on the shorter Herbalist route.
        for values, low, high in ((ground, .35, 1.4), (moving, .70, 1.8)):
            bad = np.flatnonzero((values < typical*low) | (values > typical*high))
            if len(bad) or typical < 1:
                frame = start + (int(bad[0]) if len(bad) else 0)
                failures.append(f"{label} pace at {frame/30:.2f} s")
    if failures:
        raise ValueError(", ".join(dict.fromkeys(failures)))


if __name__ == "__main__":
    import sys
    from pathlib import Path

    for file in sys.argv[1:]:
        print(file)
        rows = Path(file).read_text().splitlines()
        if "FrameCount: 2041" not in rows or "FPS: 30" not in rows:
            raise ValueError("Expected one 68 s clip at 30 Hz")
        first = rows.index("DonkeyPath") + 1
        check_pace(np.loadtxt(rows[first:first+2041]).reshape(-1, 4, 4).transpose(0, 2, 1))
