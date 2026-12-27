"""Compare occupied hero windows with ordinary shop lights in the local SDK."""

import json
from pathlib import Path

import numpy as np
from PIL import Image


# Rectangles are exclusive at right/bottom. Exclude the large ceremonial
# arch, signs and fire. The Bakers controls show the project's earlier look.
SHOP_ROWS = ((168, 12, 324, 74), (194, 106, 354, 139),
             (18, 246, 172, 278), (211, 301, 371, 383))
BAKERS_CONTROL = Path(__file__).with_name("inputs") / "CSC_Atlas_E_BAKERS.dds"
BAKERS_ROWS = ((18, 12, 120, 61), (19, 165, 190, 228))
DEFAULT_PANTRY = Path("C:/Program Files (x86)/Steam/steamapps/common/"
                      "Sid Meier's Civilization VI SDK Assets/Civ6/pantry")


def measure(rgb):
    """Linear relative luminance on amber glass, before and after filtering."""
    red, green, blue = rgb.astype(float).transpose(2, 0, 1)
    amber = (red > 35) & (green > .28 * red) & (blue < .85 * red) & (green < red)
    if not amber.any():
        raise ValueError("no measurable amber window pixels")
    core = amber & (red >= np.percentile(red[amber], 90))
    srgb = rgb.astype(float) / 255
    linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
    y = linear @ [.2126, .7152, .0722]
    # Separable Gaussian, sigma 1.5 texels. Filter the dark bars and wall
    # with the glass. This estimates detail loss, not the game's exposure.
    kernel = np.exp(-.5 * (np.arange(-6, 7) / 1.5) ** 2)
    kernel /= kernel.sum()
    filtered = y
    for axis in (0, 1):
        filtered = np.apply_along_axis(
            lambda v: np.convolve(np.pad(v, 6, mode="symmetric"), kernel, mode="valid"),
            axis, filtered)
    return {"core": float(y[core].mean()), "filtered_p95": float(np.percentile(filtered[amber], 95))}


def reference(path, size, rows):
    with Image.open(path) as image:
        if image.size != size:
            raise ValueError(f"{path.name} expected {size}, got {image.size}. Recheck reference crops")
        return [measure(np.asarray(image.crop(box).convert("RGB"))) for box in rows]


def compare(rgb, spec, shops):
    """Report each cell independently. Remove equipment before any filtering."""
    if rgb.shape != (512, 512, 3):
        raise ValueError("expected a 512-square shared E sheet")

    def rect(key):
        box = spec[key]
        if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
            raise ValueError(f"invalid {key}")
        return tuple(round(v * 512) for v in box)

    x, y, r, b = rect("light_rect")
    windows = rgb.copy()
    if "equipment_light_rect" in spec:
        x0, y0, x1, y1 = rect("equipment_light_rect")
        windows[y0:y1, x0:x1] = 0
    cell = windows[y:b, x:r]
    result = measure(cell)
    issues = []
    # Review bands for ordinary CSC buildings, not engine limits. Allow a
    # narrow pane to lose more energy than a broad loft. The upper bands
    # catch the broad, overly luminous 2026 loft and dispensary regression.
    for metric, low, high in (("core", .60, 1.15), ("filtered_p95", .60, 1.30)):
        target = float(np.median([row[metric] for row in shops]))
        value = result[metric]
        if not low * target <= value <= high * target:
            issues.append(f"{metric} {value:.3f} outside {low*target:.3f} to {high*target:.3f} "
                          f"from DIS_COM_Base_E median {target:.3f}")
    if np.any(cell.max(axis=2) == 255):
        issues.append("clipped window highlights")
    return result, issues


def audit(mod, pantry, hero, spec, out=None):
    """Report missing calibration inputs as findings, never as a pass."""
    textures = mod / "Textures"
    report = {"hero": hero, "light": spec.get("light"), "rect": spec.get("light_rect")}
    try:
        if not pantry:
            pantry = DEFAULT_PANTRY
        shops = reference(pantry / "Textures/DIS_COM_Base_E.dds", (512, 512), SHOP_ROWS)
        report["DIS_COM_Base_E"] = shops
        report["CSC_Atlas_E_BAKERS"] = reference(
            BAKERS_CONTROL, (256, 256), BAKERS_ROWS)
        with Image.open(textures / (spec["light"] + ".dds")) as sheet:
            report["window"], errors = compare(np.asarray(sheet.convert("RGB")), spec, shops)
    except (OSError, KeyError, ValueError, TypeError) as error:
        errors = [str(error)]
    report["findings"] = [f"{hero} E calibration / {msg}" for msg in errors]
    if out:
        out.mkdir(parents=True, exist_ok=True)
        (out / (hero + "-window-calibration.json")).write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report["findings"]
