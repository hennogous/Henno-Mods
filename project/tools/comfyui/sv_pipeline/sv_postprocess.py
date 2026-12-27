"""
Post-process pipeline for Civ 6 SV sprites.
Tuned 2026-03-27 by Henno + Bill.

Steps (all toggleable/tweakable):
  0. Remove background (rembg U2-Net) — skipped if input already has alpha
  1. Brighten image
  2. Add charcoal outlines: outer silhouette + inner edge
  3. Add SAM structural outlines inside subject mask
  4. Optionally composite a 256px shadow plate behind the sprite
  5. Resize and composite onto transparent canvas

The historical filename is misleading now: this script intentionally does not
add the old elliptical shadow. Use the base shadow plate (step 4) instead.

An unsuffixed CSC_<QUARTER>_SV_<Building>.png exported from the painted XCF is
treated as an already-composed editing canvas: scale the entire canvas to
256px, then create Visible/Revealed and state variants. Existing
*_Visible_PreShadow.png inputs retain their prior sprite-fitting behavior.
"""
from __future__ import annotations

import argparse
import os
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
from PIL import Image, ImageFilter

OUTPUT_DIR = Path(os.environ.get(
    "CSC_COMFYUI_OUTPUT_DIR",
    r"C:\Users\Shadow\Desktop\Working Files\2D Art\Quarters\ComfyUI output",
))


def env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on", "y"}


def env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    return default if value is None or value == "" else int(value)


def env_optional_int(name: str, default: Optional[int]) -> Optional[int]:
    value = os.getenv(name)
    return default if value is None or value == "" else int(value)


def env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    return default if value is None or value == "" else float(value)


def parse_color(value: str) -> Tuple[int, int, int]:
    value = value.strip()
    if value.startswith("#"):
        value = value[1:]
    if len(value) != 6:
        raise ValueError(f"Expected RGB hex color like #3A3A3A, got: {value!r}")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


# -----------------------------------------------------------------------------
# Post-processing effect toggles
# -----------------------------------------------------------------------------
# These are the master switches. Edit here for normal use, override with CLI
# flags for one-off tests, or set env vars for repeatable batch runs.
ENABLE_BACKGROUND_REMOVAL = env_bool("CSC_SV_ENABLE_BACKGROUND_REMOVAL", True)
ENABLE_PADDING_BEFORE_REMBG = env_bool("CSC_SV_ENABLE_PADDING_BEFORE_REMBG", True)
ENABLE_BRIGHTNESS = env_bool("CSC_SV_ENABLE_BRIGHTNESS", False)
ENABLE_OUTLINES = env_bool("CSC_SV_ENABLE_OUTLINES", True)
ENABLE_RESIZE_CANVAS = env_bool("CSC_SV_ENABLE_RESIZE_CANVAS", True)
ENABLE_SAM_OUTLINES = env_bool("CSC_SV_ENABLE_SAM_OUTLINES", True)
# Higher = adds SAM structural outlines inside the subject mask.
# Optional — requires sv_sam_outline.py + segment_anything + torch. Default: on
# (but graceful fallback if module/model is absent).

ENABLE_BASE_SHADOW = env_bool("CSC_SV_ENABLE_BASE_SHADOW", True)
# Master switch for compositing a shadow plate behind the generated sprite.
# Default on; use --no-base-shadow / CSC_SV_ENABLE_BASE_SHADOW=0 for pre-shadow intermediates.

# -----------------------------------------------------------------------------
# Effect settings
# -----------------------------------------------------------------------------
REMBG_PAD = env_int("CSC_SV_REMBG_PAD", 50)
# Higher = more border/context before rembg; lower = tighter/faster but edge cuts are more likely. (0-300 px; 40-80 useful, low/medium sensitivity for SV)

REMBG_MASK_ALPHA = env_int("CSC_SV_REMBG_MASK_ALPHA", 8)
# Alpha threshold used when checking whether the input already has transparency. (0-255; 4-16 useful, low sensitivity)

BRIGHTNESS_FACTOR = env_float("CSC_SV_BRIGHTNESS_FACTOR", 1.35)
# Higher = brighter/washed-out SV look; lower = preserves raw generation contrast. (0.5-2.0; 1.15-1.45 useful, medium sensitivity)

MASK_ALPHA_THRESHOLD = env_int("CSC_SV_MASK_ALPHA_THRESHOLD", 10)
# Higher = outlines only solid pixels; lower = includes soft alpha fringes. (0-255; 8-32 useful, sensitive)

OUTER_OUTLINE_PX = env_int("CSC_SV_OUTER_OUTLINE_PX", 6)
# Higher = thicker charcoal silhouette; lower = subtler outline. 0 disables outer outline. (0-20 px; 6-12 useful, very sensitive)

INNER_EDGE_PX = env_int("CSC_SV_INNER_EDGE_PX", 4)
# Higher = thicker inner edge/detail band; lower = finer detail. 0 disables inner edge. (0-10 px; 2-5 useful, very sensitive)

MIN_COMPONENT_PX = env_int("CSC_SV_MIN_COMPONENT_PX", 9)
# Drop connected components smaller than this (pixel count) from the building mask
# before drawing any outlines. Filters out noise specks from the alpha threshold.
# (4-20 useful; 9 = 3x3 pixel minimum. Set 0 to disable filtering.)

OUTLINE_COLOR = parse_color(os.getenv("CSC_SV_OUTLINE_COLOR", "#3A3A3A"))
# RGB hex charcoal colour for both outline passes. Default #3A3A3A matches tuned SV style.

OUTER_OUTLINE_ALPHA = env_int("CSC_SV_OUTER_OUTLINE_ALPHA", 255)
# Higher = more opaque outer silhouette; lower = softer/lighter edge. (0-255; 200-255 useful)

INNER_EDGE_ALPHA = env_int("CSC_SV_INNER_EDGE_ALPHA", 200)
# Higher = darker interior edge band; lower = softer details. (0-255; 120-220 useful)

CANVAS_SIZE = env_int("CSC_SV_CANVAS_SIZE", 256)
# Final square PNG canvas size. 256 is the Civ VI SV target size.

QUARTER_MODE = env_bool("CSC_SV_QUARTER", False)
# Quarter SV sprites are district-style 128px outputs. Shadow plates and state
# overlays keep their native 256px scale and are center-cropped into the output.

# Quarter-only manual layer adjustments. Scale is applied before the native
# 256px plate is center-cropped into the 128px Quarter output; offsets are in
# final output pixels, with positive X/Y moving the layer right/down.

QUARTER_VISIBLE_SHADOW_SCALE = env_float("CSC_SV_QUARTER_VISIBLE_SHADOW_SCALE", 0.7)
QUARTER_VISIBLE_SHADOW_OFFSET_X = env_int("CSC_SV_QUARTER_VISIBLE_SHADOW_OFFSET_X", 0)
QUARTER_VISIBLE_SHADOW_OFFSET_Y = env_int("CSC_SV_QUARTER_VISIBLE_SHADOW_OFFSET_Y", 8)
QUARTER_REVEALED_SHADOW_SCALE = env_float("CSC_SV_QUARTER_REVEALED_SHADOW_SCALE", 0.7)
QUARTER_REVEALED_SHADOW_OFFSET_X = env_int("CSC_SV_QUARTER_REVEALED_SHADOW_OFFSET_X", 0)
QUARTER_REVEALED_SHADOW_OFFSET_Y = env_int("CSC_SV_QUARTER_REVEALED_SHADOW_OFFSET_Y", 8)

QUARTER_VISIBLE_CONSTRUCTION_SCALE = env_float("CSC_SV_QUARTER_VISIBLE_CONSTRUCTION_SCALE", 0.73)
QUARTER_VISIBLE_CONSTRUCTION_OFFSET_X = env_int("CSC_SV_QUARTER_VISIBLE_CONSTRUCTION_OFFSET_X", 3)
QUARTER_VISIBLE_CONSTRUCTION_OFFSET_Y = env_int("CSC_SV_QUARTER_VISIBLE_CONSTRUCTION_OFFSET_Y", 6)
QUARTER_REVEALED_CONSTRUCTION_SCALE = env_float("CSC_SV_QUARTER_REVEALED_CONSTRUCTION_SCALE", 0.73)
QUARTER_REVEALED_CONSTRUCTION_OFFSET_X = env_int("CSC_SV_QUARTER_REVEALED_CONSTRUCTION_OFFSET_X", 8)
QUARTER_REVEALED_CONSTRUCTION_OFFSET_Y = env_int("CSC_SV_QUARTER_REVEALED_CONSTRUCTION_OFFSET_Y", 0)

QUARTER_VISIBLE_PILLAGED_SCALE = env_float("CSC_SV_QUARTER_VISIBLE_PILLAGED_SCALE", 1.0)
QUARTER_VISIBLE_PILLAGED_OFFSET_X = env_int("CSC_SV_QUARTER_VISIBLE_PILLAGED_OFFSET_X", 0)
QUARTER_VISIBLE_PILLAGED_OFFSET_Y = env_int("CSC_SV_QUARTER_VISIBLE_PILLAGED_OFFSET_Y", 8)
QUARTER_REVEALED_PILLAGED_SCALE = env_float("CSC_SV_QUARTER_REVEALED_PILLAGED_SCALE", 1.0)
QUARTER_REVEALED_PILLAGED_OFFSET_X = env_int("CSC_SV_QUARTER_REVEALED_PILLAGED_OFFSET_X", 0)
QUARTER_REVEALED_PILLAGED_OFFSET_Y = env_int("CSC_SV_QUARTER_REVEALED_PILLAGED_OFFSET_Y", 3)

SPRITE_SIZE = env_int("CSC_SV_SPRITE_SIZE", 160)
# Building sprite size pasted onto the canvas. Higher = larger building; lower = more transparent margin. (90-140 useful, very visible)

SHADOW_PATH = os.environ.get(
    "CSC_SV_SHADOW_PATH",
    r"images\sv_visible_shadow.png",
)
# Path to a 256×256 RGBA shadow plate to composite behind the generated sprite.
# Leave unset or set to empty to disable. The image is expected to be the same
# size as CANVAS_SIZE; it is pasted first and the sprite is composited on top.

REVEALED_SHADOW_PATH = os.environ.get(
    "CSC_SV_REVEALED_SHADOW_PATH",
    r"images\sv_revealed_shadow.png",
)

REVEALED_NOISE_STRENGTH  = env_float("CSC_SV_REVEALED_NOISE_STRENGTH", 10)
# Optional pre-shadow grain. Default 0 because the reference XCF uses only
# Desaturate → Brightness/Contrast → Colorize adjustment filters.

# Reference: C:\Users\Shadow\Desktop\Working Files\2D Art\Quarters\CSC_BAKERS_SV_Revealed.xcf
# The XCF stores three non-destructive GIMP filters on the exported _Visible
# sprite. The brightness/contrast filter is present in the XCF metadata, but
# applying that GEGL value literally makes the sprite far darker than GIMP's
# visible result / the revealed hammer overlay. Defaults below are tuned against
# the hammer tone in images/sv_revealed_construction.png.
#
#   1. gimp:desaturate       mode=3
#   2. gimp:brightness-contrast brightness=-0.78740157480314965 contrast=-0.023622047244094488
#   3. gimp:colorize         hue=0.09950249642133713 saturation=0.6836735010147095 lightness=-0.23137253522872925
# They are applied to the sprite BEFORE the revealed shadow plate and state overlays.
REVEALED_DESATURATE_MODE   = env_int("CSC_SV_REVEALED_DESATURATE_MODE", 3)
REVEALED_DESATURATE_AMOUNT = env_float("CSC_SV_REVEALED_DESATURATE_AMOUNT", 1.0)
# GIMP's desaturate filter is a full greyscale conversion with no amount slider;
# this extra pipeline knob blends original→desaturated for tuning convenience.
REVEALED_BRIGHTNESS        = env_float("CSC_SV_REVEALED_BRIGHTNESS", -0.05)
REVEALED_CONTRAST       = env_float("CSC_SV_REVEALED_CONTRAST", -0.2)
REVEALED_COLORIZE_HUE   = env_float("CSC_SV_REVEALED_COLORIZE_HUE", 0.11)
REVEALED_COLORIZE_SAT   = env_float("CSC_SV_REVEALED_COLORIZE_SATURATION", 0.425)
REVEALED_COLORIZE_LIGHT = env_float("CSC_SV_REVEALED_COLORIZE_LIGHTNESS", -0.25)

REVEALED_DARK_LIGHTEN_THRESHOLD = env_float("CSC_SV_REVEALED_DARK_LIGHTEN_THRESHOLD", 0.5)
# Luminance threshold for optional dark-tone lift in the Revealed series (0..1).
# Pixels darker than this, but at/above the minimum threshold, are lightened;
# pixels at/above it are untouched.
REVEALED_DARK_LIGHTEN_MIN_THRESHOLD = env_float("CSC_SV_REVEALED_DARK_LIGHTEN_MIN_THRESHOLD", 0.35)
# Lower luminance threshold for dark-tone lift (0..1). Pixels darker than this
# are left untouched so true blacks / deepest shadows can remain anchored.
REVEALED_DARK_LIGHTEN_AMOUNT = env_float("CSC_SV_REVEALED_DARK_LIGHTEN_AMOUNT", 0)
# Strength of proportional dark-tone lift. 0 disables; 0.4 makes affected
# pixels 40% brighter, preserving local contrast better than threshold blending.

REVEALED_SHARPEN_AMOUNT = env_float("CSC_SV_REVEALED_SHARPEN_AMOUNT", 0.5)
# Revealed-only unsharp mask strength. 0 disables; 1 is a useful mild sharpen.
REVEALED_SHARPEN_RADIUS = env_float("CSC_SV_REVEALED_SHARPEN_RADIUS", 1.0)
# Radius in pixels for the Revealed unsharp mask.
REVEALED_SHARPEN_THRESHOLD = env_int("CSC_SV_REVEALED_SHARPEN_THRESHOLD", 0)
# Minimum tonal difference for sharpening; higher avoids amplifying flat noise.

OFFSET_X = env_optional_int("CSC_SV_OFFSET_X", None)
OFFSET_Y = env_optional_int("CSC_SV_OFFSET_Y", None)
# Paste offset. Leave unset to center; set both for deliberate sprite positioning.


@dataclass
class PostProcessConfig:

    enable_brightness: bool = ENABLE_BRIGHTNESS
    brightness_factor: float = BRIGHTNESS_FACTOR

    enable_outlines: bool = ENABLE_OUTLINES
    mask_alpha_threshold: int = MASK_ALPHA_THRESHOLD
    outer_outline_px: int = OUTER_OUTLINE_PX
    inner_edge_px: int = INNER_EDGE_PX
    min_component_px: int = MIN_COMPONENT_PX
    outline_color: Tuple[int, int, int] = OUTLINE_COLOR
    outer_outline_alpha: int = OUTER_OUTLINE_ALPHA
    inner_edge_alpha: int = INNER_EDGE_ALPHA

    enable_sam_outlines: bool = ENABLE_SAM_OUTLINES

    enable_background_removal: bool = ENABLE_BACKGROUND_REMOVAL
    enable_padding_before_rembg: bool = ENABLE_PADDING_BEFORE_REMBG
    rembg_pad: int = REMBG_PAD
    rembg_mask_alpha: int = REMBG_MASK_ALPHA

    enable_resize_canvas: bool = ENABLE_RESIZE_CANVAS
    canvas_size: int = CANVAS_SIZE
    sprite_size: int = SPRITE_SIZE
    quarter_mode: bool = QUARTER_MODE
    quarter_visible_shadow_scale: float = QUARTER_VISIBLE_SHADOW_SCALE
    quarter_visible_shadow_offset_x: int = QUARTER_VISIBLE_SHADOW_OFFSET_X
    quarter_visible_shadow_offset_y: int = QUARTER_VISIBLE_SHADOW_OFFSET_Y
    quarter_revealed_shadow_scale: float = QUARTER_REVEALED_SHADOW_SCALE
    quarter_revealed_shadow_offset_x: int = QUARTER_REVEALED_SHADOW_OFFSET_X
    quarter_revealed_shadow_offset_y: int = QUARTER_REVEALED_SHADOW_OFFSET_Y
    quarter_visible_construction_scale: float = QUARTER_VISIBLE_CONSTRUCTION_SCALE
    quarter_visible_construction_offset_x: int = QUARTER_VISIBLE_CONSTRUCTION_OFFSET_X
    quarter_visible_construction_offset_y: int = QUARTER_VISIBLE_CONSTRUCTION_OFFSET_Y
    quarter_revealed_construction_scale: float = QUARTER_REVEALED_CONSTRUCTION_SCALE
    quarter_revealed_construction_offset_x: int = QUARTER_REVEALED_CONSTRUCTION_OFFSET_X
    quarter_revealed_construction_offset_y: int = QUARTER_REVEALED_CONSTRUCTION_OFFSET_Y
    quarter_visible_pillaged_scale: float = QUARTER_VISIBLE_PILLAGED_SCALE
    quarter_visible_pillaged_offset_x: int = QUARTER_VISIBLE_PILLAGED_OFFSET_X
    quarter_visible_pillaged_offset_y: int = QUARTER_VISIBLE_PILLAGED_OFFSET_Y
    quarter_revealed_pillaged_scale: float = QUARTER_REVEALED_PILLAGED_SCALE
    quarter_revealed_pillaged_offset_x: int = QUARTER_REVEALED_PILLAGED_OFFSET_X
    quarter_revealed_pillaged_offset_y: int = QUARTER_REVEALED_PILLAGED_OFFSET_Y
    shadow_path: str | None = SHADOW_PATH
    enable_base_shadow: bool = ENABLE_BASE_SHADOW
    offset_x: Optional[int] = OFFSET_X
    offset_y: Optional[int] = OFFSET_Y
    # Optional ground visible behind foreground props, in final canvas pixels.
    shadow_window: tuple[int, int, int, int] | None = None
    # First foreground row beyond the cast shadow, in final canvas pixels.
    shadow_stop_y: int | None = None

    @classmethod
    def from_env(cls) -> "PostProcessConfig":
        return cls(
            enable_brightness=ENABLE_BRIGHTNESS,
            brightness_factor=BRIGHTNESS_FACTOR,
            enable_outlines=ENABLE_OUTLINES,
            mask_alpha_threshold=MASK_ALPHA_THRESHOLD,
            outer_outline_px=OUTER_OUTLINE_PX,
            inner_edge_px=INNER_EDGE_PX,
            min_component_px=MIN_COMPONENT_PX,
            outline_color=OUTLINE_COLOR,
            outer_outline_alpha=OUTER_OUTLINE_ALPHA,
            inner_edge_alpha=INNER_EDGE_ALPHA,
            enable_sam_outlines=ENABLE_SAM_OUTLINES,
            enable_background_removal=ENABLE_BACKGROUND_REMOVAL,
            enable_padding_before_rembg=ENABLE_PADDING_BEFORE_REMBG,
            rembg_pad=REMBG_PAD,
            rembg_mask_alpha=REMBG_MASK_ALPHA,
            enable_resize_canvas=ENABLE_RESIZE_CANVAS,
            canvas_size=128 if QUARTER_MODE else CANVAS_SIZE,
            sprite_size=(
                int(round(SPRITE_SIZE * (128 / CANVAS_SIZE)))
                if QUARTER_MODE and os.getenv("CSC_SV_SPRITE_SIZE") is None
                else SPRITE_SIZE
            ),
            quarter_mode=QUARTER_MODE,
            quarter_visible_shadow_scale=QUARTER_VISIBLE_SHADOW_SCALE,
            quarter_visible_shadow_offset_x=QUARTER_VISIBLE_SHADOW_OFFSET_X,
            quarter_visible_shadow_offset_y=QUARTER_VISIBLE_SHADOW_OFFSET_Y,
            quarter_revealed_shadow_scale=QUARTER_REVEALED_SHADOW_SCALE,
            quarter_revealed_shadow_offset_x=QUARTER_REVEALED_SHADOW_OFFSET_X,
            quarter_revealed_shadow_offset_y=QUARTER_REVEALED_SHADOW_OFFSET_Y,
            quarter_visible_construction_scale=QUARTER_VISIBLE_CONSTRUCTION_SCALE,
            quarter_visible_construction_offset_x=QUARTER_VISIBLE_CONSTRUCTION_OFFSET_X,
            quarter_visible_construction_offset_y=QUARTER_VISIBLE_CONSTRUCTION_OFFSET_Y,
            quarter_revealed_construction_scale=QUARTER_REVEALED_CONSTRUCTION_SCALE,
            quarter_revealed_construction_offset_x=QUARTER_REVEALED_CONSTRUCTION_OFFSET_X,
            quarter_revealed_construction_offset_y=QUARTER_REVEALED_CONSTRUCTION_OFFSET_Y,
            quarter_visible_pillaged_scale=QUARTER_VISIBLE_PILLAGED_SCALE,
            quarter_visible_pillaged_offset_x=QUARTER_VISIBLE_PILLAGED_OFFSET_X,
            quarter_visible_pillaged_offset_y=QUARTER_VISIBLE_PILLAGED_OFFSET_Y,
            quarter_revealed_pillaged_scale=QUARTER_REVEALED_PILLAGED_SCALE,
            quarter_revealed_pillaged_offset_x=QUARTER_REVEALED_PILLAGED_OFFSET_X,
            quarter_revealed_pillaged_offset_y=QUARTER_REVEALED_PILLAGED_OFFSET_Y,
            shadow_path=SHADOW_PATH,
            enable_base_shadow=ENABLE_BASE_SHADOW,
            offset_x=OFFSET_X,
            offset_y=OFFSET_Y,
        )

    def resolved_offset(self) -> Tuple[int, int]:
        default_offset = (self.canvas_size - self.sprite_size) // 2
        return (
            default_offset if self.offset_x is None else self.offset_x,
            default_offset if self.offset_y is None else self.offset_y,
        )


@dataclass
class RevealedPostProcessConfig:
    """Settings specific to the Revealed pipeline variant."""

    noise_strength: float  = REVEALED_NOISE_STRENGTH
    desaturate_mode: int = REVEALED_DESATURATE_MODE
    desaturate_amount: float = REVEALED_DESATURATE_AMOUNT
    brightness: float = REVEALED_BRIGHTNESS
    contrast: float = REVEALED_CONTRAST
    colorize_hue: float = REVEALED_COLORIZE_HUE
    colorize_saturation: float = REVEALED_COLORIZE_SAT
    colorize_lightness: float = REVEALED_COLORIZE_LIGHT
    dark_lighten_threshold: float = REVEALED_DARK_LIGHTEN_THRESHOLD
    dark_lighten_min_threshold: float = REVEALED_DARK_LIGHTEN_MIN_THRESHOLD
    dark_lighten_amount: float = REVEALED_DARK_LIGHTEN_AMOUNT
    sharpen_amount: float = REVEALED_SHARPEN_AMOUNT
    sharpen_radius: float = REVEALED_SHARPEN_RADIUS
    sharpen_threshold: int = REVEALED_SHARPEN_THRESHOLD
    shadow_path: str | None = REVEALED_SHADOW_PATH
    canvas_size: int = CANVAS_SIZE
    sprite_size: int = SPRITE_SIZE
    quarter_mode: bool = QUARTER_MODE
    offset_x: Optional[int] = OFFSET_X
    offset_y: Optional[int] = OFFSET_Y

    @classmethod
    def from_env(cls) -> "RevealedPostProcessConfig":
        return cls(
            noise_strength=REVEALED_NOISE_STRENGTH,
            desaturate_mode=REVEALED_DESATURATE_MODE,
            desaturate_amount=REVEALED_DESATURATE_AMOUNT,
            brightness=REVEALED_BRIGHTNESS,
            contrast=REVEALED_CONTRAST,
            colorize_hue=REVEALED_COLORIZE_HUE,
            colorize_saturation=REVEALED_COLORIZE_SAT,
            colorize_lightness=REVEALED_COLORIZE_LIGHT,
            dark_lighten_threshold=REVEALED_DARK_LIGHTEN_THRESHOLD,
            dark_lighten_min_threshold=REVEALED_DARK_LIGHTEN_MIN_THRESHOLD,
            dark_lighten_amount=REVEALED_DARK_LIGHTEN_AMOUNT,
            sharpen_amount=REVEALED_SHARPEN_AMOUNT,
            sharpen_radius=REVEALED_SHARPEN_RADIUS,
            sharpen_threshold=REVEALED_SHARPEN_THRESHOLD,
            shadow_path=REVEALED_SHADOW_PATH,
            canvas_size=128 if QUARTER_MODE else CANVAS_SIZE,
            sprite_size=(
                int(round(SPRITE_SIZE * (128 / CANVAS_SIZE)))
                if QUARTER_MODE and os.getenv("CSC_SV_SPRITE_SIZE") is None
                else SPRITE_SIZE
            ),
            quarter_mode=QUARTER_MODE,
            offset_x=OFFSET_X,
            offset_y=OFFSET_Y,
        )

    def resolved_offset(self) -> Tuple[int, int]:
        default_offset = (self.canvas_size - self.sprite_size) // 2
        return (
            default_offset if self.offset_x is None else self.offset_x,
            default_offset if self.offset_y is None else self.offset_y,
        )

# -----------------------------------------------------------------------------
# Background removal (rembg U2-Net)
# -----------------------------------------------------------------------------
_REMBG_SESSION = None


def resolve_pipeline_asset(path: str | Path | None) -> Path | None:
    """Resolve a pipeline asset path relative to this script when needed."""
    if not path:
        return None
    resolved = Path(path)
    if not resolved.is_absolute():
        resolved = Path(__file__).resolve().parent / resolved
    return resolved


def get_rembg_session():
    """Create one CPU-only rembg session and reuse it for the process."""
    from rembg import new_session

    global _REMBG_SESSION
    if _REMBG_SESSION is None:
        _REMBG_SESSION = new_session("u2net", providers=["CPUExecutionProvider"])
    return _REMBG_SESSION


def remove_background(img):
    """Remove background using rembg (U2-Net)."""
    from rembg import remove

    return remove(img, session=get_rembg_session())


def input_has_alpha(img: Image.Image, threshold: int = 8) -> bool:
    """Return True if the image already carries meaningful transparency."""
    alpha = img.getchannel("A")
    return alpha.getextrema()[0] <= threshold


def pad_image(img, pad=REMBG_PAD):
    """Add a neutral gray border before rembg so edges aren't mistaken for subject."""
    w, h = img.size
    padded = Image.new("RGBA", (w + pad * 2, h + pad * 2), (100, 100, 100, 255))
    rgb = img.convert("RGB")
    padded.paste(rgb, (pad, pad))
    return padded.convert("RGBA"), pad


def add_outlines(
    img: Image.Image,
    *,
    mask_alpha_threshold: int = 10,
    outer_px: int = 10,
    inner_px: int = 4,
    min_component_px: int = 9,
    color: Tuple[int, int, int] = (58, 58, 58),
    outer_alpha: int = 255,
    inner_alpha: int = 200,
) -> Image.Image:
    """Add outer silhouette and inner edge outlines using the alpha mask."""
    from scipy.ndimage import binary_dilation, binary_erosion

    rgba = np.array(img.convert("RGBA"))
    alpha = rgba[:, :, 3]
    building = alpha > mask_alpha_threshold

    # Drop tiny connected components (noise specks) before any dilation/erosion.
    if min_component_px > 0:
        from scipy.ndimage import label
        labeled, num_features = label(building)
        if num_features > 0:
            counts = np.bincount(labeled.ravel())
            big_groups = counts > min_component_px
            keep = big_groups[labeled]
            building = building & keep.reshape(building.shape)

    result = rgba.copy()

    if outer_px > 0:
        dilated_outer = binary_dilation(building, iterations=outer_px)
        outline_outer = dilated_outer & ~building
        result[outline_outer] = [*color, outer_alpha]

    if inner_px > 0:
        eroded = binary_erosion(building, iterations=inner_px)
        inner_edge = building & ~eroded
        result[inner_edge] = [*color, inner_alpha]

    return Image.fromarray(result, "RGBA")


def brighten(img: Image.Image, factor: float = 1.35) -> Image.Image:
    """Boost brightness of non-transparent pixels."""
    from PIL import ImageEnhance

    rgb = img.convert("RGB")
    rgb = ImageEnhance.Brightness(rgb).enhance(factor)
    rgba = img.convert("RGBA")
    r, g, b = rgb.split()
    rgba.paste(Image.merge("RGB", (r, g, b)), mask=None)
    rgba.putalpha(img.split()[3])
    return rgba


def revealed_desaturate_xcf(img: Image.Image, mode: int = 3, amount: float = 1.0) -> Image.Image:
    """Approximate GIMP's ``gimp:desaturate`` filter as stored in the reference XCF.

    The XCF records ``mode=3``. In current GIMP builds this is the Value-style
    desaturation, i.e. the greyscale value is the maximum RGB channel. Other
    modes are included as fallbacks for quick tuning via env vars.

    GIMP's desaturate operation itself has no amount slider; ``amount`` is a
    deliberate CSC tuning addition that blends original→desaturated. ``1.0`` is
    faithful to the XCF filter, ``0.0`` disables this stage.
    """
    amount = float(np.clip(amount, 0.0, 1.0))
    if amount <= 0.0:
        return img.convert("RGBA")

    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    original_rgb = arr[:, :, :3].copy()
    rgb = arr[:, :, :3]

    if mode == 0:      # Lightness: (max + min) / 2
        grey = (rgb.max(axis=2) + rgb.min(axis=2)) * 0.5
    elif mode == 1:    # Luma / Rec. 601
        grey = rgb[:, :, 0] * 0.299 + rgb[:, :, 1] * 0.587 + rgb[:, :, 2] * 0.114
    elif mode == 2:    # Average
        grey = rgb.mean(axis=2)
    else:              # Value (XCF default: mode=3)
        grey = rgb.max(axis=2)

    grey_rgb = grey[:, :, None]
    arr[:, :, :3] = original_rgb * (1.0 - amount) + grey_rgb * amount
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def gimp_brightness_contrast(
    img: Image.Image,
    brightness: float = REVEALED_BRIGHTNESS,
    contrast: float = REVEALED_CONTRAST,
) -> Image.Image:
    """Apply GIMP/GEGL-like brightness-contrast values from the Revealed XCF."""
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    rgb = arr[:, :, :3] / 255.0

    if brightness < 0:
        rgb *= (1.0 + brightness)
    elif brightness > 0:
        rgb += (1.0 - rgb) * brightness

    if contrast != 0:
        factor = np.tan((contrast + 1.0) * np.pi / 4.0)
        rgb = (rgb - 0.5) * factor + 0.5

    arr[:, :, :3] = np.clip(rgb * 255.0, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def gimp_colorize_xcf(
    img: Image.Image,
    hue: float = REVEALED_COLORIZE_HUE,
    saturation: float = REVEALED_COLORIZE_SAT,
    lightness: float = REVEALED_COLORIZE_LIGHT,
) -> Image.Image:
    """Approximate GIMP's ``gimp:colorize`` filter from the reference XCF.

    GIMP stores hue/saturation in 0..1 and lightness in -1..1. The filter keeps
    the source luminance shape, applies the target hue/saturation, then shifts
    lightness with the same darken/lighten slider semantics as the UI.
    """
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    rgb = arr[:, :, :3] / 255.0
    max_c = rgb.max(axis=2)
    min_c = rgb.min(axis=2)
    lum = (max_c + min_c) * 0.5

    if lightness < 0:
        lum *= (1.0 + lightness)
    elif lightness > 0:
        lum += (1.0 - lum) * lightness
    lum = np.clip(lum, 0.0, 1.0)

    # Vectorised HLS→RGB for constant H/S and per-pixel L.
    h = hue % 1.0
    s = np.clip(saturation, 0.0, 1.0)
    q = np.where(lum < 0.5, lum * (1.0 + s), lum + s - lum * s)
    p = 2.0 * lum - q

    def hue_to_rgb(t):
        t = (t % 1.0)
        return np.where(
            t < 1.0 / 6.0,
            p + (q - p) * 6.0 * t,
            np.where(
                t < 0.5,
                q,
                np.where(t < 2.0 / 3.0, p + (q - p) * (2.0 / 3.0 - t) * 6.0, p),
            ),
        )

    arr[:, :, 0] = hue_to_rgb(h + 1.0 / 3.0) * 255.0
    arr[:, :, 1] = hue_to_rgb(h) * 255.0
    arr[:, :, 2] = hue_to_rgb(h - 1.0 / 3.0) * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def lighten_revealed_dark_tones(
    img: Image.Image,
    threshold: float = REVEALED_DARK_LIGHTEN_THRESHOLD,
    min_threshold: float = REVEALED_DARK_LIGHTEN_MIN_THRESHOLD,
    amount: float = REVEALED_DARK_LIGHTEN_AMOUNT,
) -> Image.Image:
    """Lift only a dark Revealed luminance band.

    ``min_threshold`` and ``threshold`` are normalized luminance values (0..1).
    Pixels below the minimum stay untouched so true black / deep shadows remain
    anchored. Pixels at or above the upper threshold are also untouched. Pixels
    inside the band receive a proportional lift: ``amount`` is the fraction of
    each pixel's current RGB value added back on top. For example, ``0.4`` makes
    affected pixels 40% brighter. Alpha is preserved.
    """
    threshold = float(np.clip(threshold, 0.0, 1.0))
    min_threshold = float(np.clip(min_threshold, 0.0, 1.0))
    amount = float(max(0.0, amount))
    if threshold <= 0.0 or amount <= 0.0 or min_threshold >= threshold:
        return img.convert("RGBA")

    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3]
    lum = (rgb[:, :, 0] * 0.2126 + rgb[:, :, 1] * 0.7152 + rgb[:, :, 2] * 0.0722) / 255.0
    mask = (alpha > 0) & (lum >= min_threshold) & (lum < threshold)
    if not mask.any():
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    lift = rgb * amount
    arr[:, :, :3] = np.where(mask[:, :, None], rgb + lift, rgb)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def sharpen_revealed(
    img: Image.Image,
    amount: float = REVEALED_SHARPEN_AMOUNT,
    radius: float = REVEALED_SHARPEN_RADIUS,
    threshold: int = REVEALED_SHARPEN_THRESHOLD,
) -> Image.Image:
    """Apply a Revealed-only unsharp mask while preserving alpha."""
    amount = float(max(0.0, amount))
    radius = float(max(0.0, radius))
    threshold = int(max(0, threshold))
    if amount <= 0.0 or radius <= 0.0:
        return img.convert("RGBA")

    rgba = img.convert("RGBA")
    alpha = rgba.getchannel("A")
    # Pillow's UnsharpMask percent is relative; 100 is a normal pass. Keep the
    # knob as a small art-friendly scalar instead of exposing 0..500 directly.
    sharpened = rgba.filter(ImageFilter.UnsharpMask(
        radius=radius,
        percent=int(round(amount * 100)),
        threshold=threshold,
    ))
    sharpened.putalpha(alpha)
    return sharpened


def apply_revealed_xcf_effects(img: Image.Image, config: RevealedPostProcessConfig) -> Image.Image:
    """Apply the Revealed effect stack copied from ``CSC_BAKERS_SV_Revealed.xcf``."""
    img = revealed_desaturate_xcf(img, config.desaturate_mode, config.desaturate_amount)
    img = gimp_brightness_contrast(img, config.brightness, config.contrast)
    if config.noise_strength > 0:
        img = add_revealed_noise(img, config.noise_strength)
    img = gimp_colorize_xcf(img, config.colorize_hue, config.colorize_saturation, config.colorize_lightness)
    img = lighten_revealed_dark_tones(
        img,
        config.dark_lighten_threshold,
        config.dark_lighten_min_threshold,
        config.dark_lighten_amount,
    )
    img = sharpen_revealed(img, config.sharpen_amount, config.sharpen_radius, config.sharpen_threshold)
    return img


def add_revealed_noise(img: Image.Image, strength: float = 12.0) -> Image.Image:
    """Per-pixel luminance-preserving Gaussian noise (alpha untouched)."""
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    noise = np.random.normal(0, strength, arr[:, :, :3].shape)
    arr[:, :, :3] = np.clip(arr[:, :, :3] + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def fit_layer_to_canvas(
    layer: Image.Image,
    canvas_size: int,
    *,
    preserve_native_scale: bool = False,
    layer_scale: float = 1.0,
    offset_x: int = 0,
    offset_y: int = 0,
) -> Image.Image:
    """Fit an overlay/shadow plate to the target canvas."""
    layer = layer.convert("RGBA")
    target_size = (canvas_size, canvas_size)
    if layer.size == target_size and (
        not preserve_native_scale
        or (layer_scale == 1.0 and offset_x == 0 and offset_y == 0)
    ):
        return layer
    if not preserve_native_scale:
        return layer.resize(target_size, Image.LANCZOS)

    layer_scale = max(0.01, float(layer_scale))
    if layer_scale != 1.0:
        scaled_size = (
            max(1, int(round(layer.size[0] * layer_scale))),
            max(1, int(round(layer.size[1] * layer_scale))),
        )
        layer = layer.resize(scaled_size, Image.LANCZOS)

    target = Image.new("RGBA", target_size, (0, 0, 0, 0))
    src_w, src_h = layer.size
    dest_x = (canvas_size - src_w) // 2 + offset_x
    dest_y = (canvas_size - src_h) // 2 + offset_y
    left = max(0, -dest_x)
    top = max(0, -dest_y)
    right = min(src_w, canvas_size - dest_x)
    bottom = min(src_h, canvas_size - dest_y)
    if right <= left or bottom <= top:
        return target
    cropped = layer.crop((left, top, right, bottom))
    dest = (
        max(0, dest_x),
        max(0, dest_y),
    )
    target.alpha_composite(cropped, dest=dest)
    return target


# Bounds of the top flame on the two bundled 256px plates, including sparks.
# Split before scaling so fractional placement cannot leave a front-facing seam.
_QUARTER_REAR_FLAMES = {
    "sv_visible_pillaged.png": (115, 55, 165, 116),
    "sv_revealed_pillaged.png": (115, 61, 154, 119),
}


def composite_overlay(
    img: Image.Image,
    overlay_path: str | Path,
    *,
    preserve_native_scale: bool = False,
    layer_scale: float = 1.0,
    offset_x: int = 0,
    offset_y: int = 0,
) -> Image.Image:
    """Keep the upper district flame behind the emblem and both side fires in front."""
    overlay = Image.open(overlay_path).convert("RGBA")

    def place(layer: Image.Image) -> Image.Image:
        return fit_layer_to_canvas(
            layer, img.width, preserve_native_scale=preserve_native_scale,
            layer_scale=layer_scale, offset_x=offset_x, offset_y=offset_y,
        )

    # Only Quarter mode keeps plates at native scale. Buildings use all three
    # flames in front. Leave custom plates and construction hammers alone.
    path = Path(overlay_path).resolve()
    rear_box = _QUARTER_REAR_FLAMES.get(path.name)
    if preserve_native_scale and rear_box and path.parent == Path(__file__).resolve().parent / "images":
        rear = Image.new("RGBA", overlay.size)
        rear.paste(overlay.crop(rear_box), rear_box)
        overlay.paste((0, 0, 0, 0), rear_box)
        result = Image.alpha_composite(place(rear), img)
    else:
        result = img.copy()
    result.alpha_composite(place(overlay))
    return result


def quarter_shadow_adjustment(config: PostProcessConfig, state: str) -> tuple[float, int, int]:
    """Return quarter-only layer scale and X/Y offset for a shadow underlay."""
    if not config.quarter_mode:
        return 1.0, 0, 0
    if state == "revealed":
        return (
            config.quarter_revealed_shadow_scale,
            config.quarter_revealed_shadow_offset_x,
            config.quarter_revealed_shadow_offset_y,
        )
    return (
        config.quarter_visible_shadow_scale,
        config.quarter_visible_shadow_offset_x,
        config.quarter_visible_shadow_offset_y,
    )


def quarter_layer_adjustment(config: PostProcessConfig, state: str, tag: str) -> tuple[float, int, int]:
    """Return quarter-only layer scale and X/Y offset for a state overlay."""
    if not config.quarter_mode:
        return 1.0, 0, 0
    if tag == "UnderConstruction":
        if state == "revealed":
            return (
                config.quarter_revealed_construction_scale,
                config.quarter_revealed_construction_offset_x,
                config.quarter_revealed_construction_offset_y,
            )
        return (
            config.quarter_visible_construction_scale,
            config.quarter_visible_construction_offset_x,
            config.quarter_visible_construction_offset_y,
        )
    if tag == "Pillaged":
        if state == "revealed":
            return (
                config.quarter_revealed_pillaged_scale,
                config.quarter_revealed_pillaged_offset_x,
                config.quarter_revealed_pillaged_offset_y,
            )
        return (
            config.quarter_visible_pillaged_scale,
            config.quarter_visible_pillaged_offset_x,
            config.quarter_visible_pillaged_offset_y,
        )
    return 1.0, 0, 0


def composite_ground_shadow(
    plate: Image.Image, sprite: Image.Image, *, quarter: bool, offset: tuple[int, int] = (0, 0),
    shadow_window: tuple[int, int, int, int] | None = None,
    shadow_stop_y: int | None = None,
) -> Image.Image:
    """Keep the building's rightward cast shadow out of open foreground gaps."""
    if not quarter:
        # Inspect the final placement before adding hammers or flames. For each
        # row only allow the plate beyond the last solid painted pixel. This
        # protects gaps between props (e.g. left of the Herbalist table) even
        # when the overall bounding box is wide. Ignore faint resize fringes.
        alpha = Image.new("L", plate.size)
        alpha.paste(sprite.getchannel("A"), offset)
        solid = np.asarray(alpha) >= 128
        occupied = solid.any(axis=1)
        right = plate.width - solid[:, ::-1].argmax(axis=1)
        behind = occupied[:, None] & (np.arange(plate.width) >= right[:, None])
        if shadow_window is not None:
            # Keep the original plate (including its soft edge) through the
            # designated gap. Never extend the shadow to the left of the art.
            x0, y0, x1, y1 = shadow_window
            inside = np.maximum.accumulate(solid, axis=1)
            behind[y0:y1, x0:x1] |= inside[y0:y1, x0:x1]
        if shadow_stop_y is not None:
            behind[shadow_stop_y:] = False
        plate = plate.copy()
        plate.putalpha(Image.fromarray(np.where(behind, np.asarray(plate.getchannel("A")), 0)))
    plate.alpha_composite(sprite, dest=offset)
    return plate


def underlay_shadow_canvas(img: Image.Image, config: PostProcessConfig) -> Image.Image:
    """Composite a full-canvas pre-shadow sprite over the Visible shadow plate."""
    img = img.convert("RGBA")
    if img.size != (config.canvas_size, config.canvas_size):
        raise ValueError(
            f"Expected pre-shadow canvas {config.canvas_size}x{config.canvas_size}, got {img.size}"
        )
    shadow_abs = resolve_pipeline_asset(config.shadow_path)
    if config.enable_base_shadow and shadow_abs and shadow_abs.exists():
        canvas = Image.open(shadow_abs).convert("RGBA")
        layer_scale, offset_x, offset_y = quarter_shadow_adjustment(config, "visible")
        canvas = fit_layer_to_canvas(
            canvas,
            config.canvas_size,
            preserve_native_scale=config.quarter_mode,
            layer_scale=layer_scale,
            offset_x=offset_x,
            offset_y=offset_y,
        )
        return composite_ground_shadow(canvas, img, quarter=config.quarter_mode,
                                       shadow_window=config.shadow_window,
                                       shadow_stop_y=config.shadow_stop_y)
    return img.copy()


def underlay_revealed_shadow_canvas(img: Image.Image, config: PostProcessConfig, revealed_config: RevealedPostProcessConfig) -> Image.Image:
    """Composite a full-canvas Revealed-treated sprite over the Revealed shadow plate."""
    img = img.convert("RGBA")
    if img.size != (config.canvas_size, config.canvas_size):
        raise ValueError(
            f"Expected revealed canvas {config.canvas_size}x{config.canvas_size}, got {img.size}"
        )
    shadow_abs = resolve_pipeline_asset(revealed_config.shadow_path)
    if shadow_abs and shadow_abs.exists():
        canvas = Image.open(shadow_abs).convert("RGBA")
        layer_scale, offset_x, offset_y = quarter_shadow_adjustment(config, "revealed")
        canvas = fit_layer_to_canvas(
            canvas,
            config.canvas_size,
            preserve_native_scale=config.quarter_mode,
            layer_scale=layer_scale,
            offset_x=offset_x,
            offset_y=offset_y,
        )
        return composite_ground_shadow(canvas, img, quarter=config.quarter_mode,
                                       shadow_window=config.shadow_window,
                                       shadow_stop_y=config.shadow_stop_y)
    return img.copy()


def resize_to_canvas(img: Image.Image, config: PostProcessConfig) -> Image.Image:
    """Resize sprite, optionally composite a shadow plate, then paste on canvas."""
    img = img.resize((config.sprite_size, config.sprite_size), Image.LANCZOS)

    shadow_abs = resolve_pipeline_asset(config.shadow_path)
    if config.enable_base_shadow and shadow_abs and shadow_abs.exists():
        canvas = Image.open(shadow_abs).convert("RGBA")
        layer_scale, offset_x, offset_y = quarter_shadow_adjustment(config, "visible")
        canvas = fit_layer_to_canvas(
            canvas,
            config.canvas_size,
            preserve_native_scale=config.quarter_mode,
            layer_scale=layer_scale,
            offset_x=offset_x,
            offset_y=offset_y,
        )
        # Shadow is already the right canvas size. Overlay the sprite centred.
        offset = config.resolved_offset()
        return composite_ground_shadow(canvas, img, quarter=config.quarter_mode, offset=offset)
    else:
        canvas = Image.new("RGBA", (config.canvas_size, config.canvas_size), (0, 0, 0, 0))
        offset = config.resolved_offset()
        canvas.paste(img, offset, img)
        return canvas


def process_revealed(
    input_path: str,
    output_path: str | None = None,
    base_config: PostProcessConfig | None = None,
    revealed_config: RevealedPostProcessConfig | None = None,
    *,
    shadow_path: str | None = None,
    noise_strength: float | None = None,
    state_overlays: list[tuple[str, str]] | None = None,
) -> list[str]:
    """Build a Revealed sprite variant.

    Normal path: ``input_path`` is the pre-shadow 256px ``_Visible`` canvas
    produced by ``process(..., enable_base_shadow=False)``. In that case no
    further Visible-stage processing is applied here; the XCF-derived Revealed
    effect stack runs directly on those pixels, then the lighter Revealed shadow
    is underlaid:

        Desaturate(mode=3) → Brightness/Contrast → optional grain → Colorize
        → Revealed shadow

    Legacy/raw path: if the input is not already a 256px canvas, this function
    first applies the same brightness/outline/resize treatment used by the
    Visible export, then applies the Revealed effect stack and revealed shadow.

    State variants are built last, with the upper Quarter flame behind the emblem.
    Returns the files written:
    ``[<base>, ...<state variants>]``.
    """
    config = base_config or PostProcessConfig.from_env()
    revealed_config = revealed_config or RevealedPostProcessConfig.from_env()
    if noise_strength is not None:
        revealed_config.noise_strength = noise_strength
    if shadow_path is not None:
        revealed_config.shadow_path = shadow_path
    overlays = state_overlays if state_overlays is not None else _REVEALED_STATE_OVERLAYS

    img = Image.open(input_path).convert("RGBA")
    is_visible_canvas = img.size == (config.canvas_size, config.canvas_size)

    if not is_visible_canvas:
        # Legacy/raw input path: build the same cleaned sprite the Visible pipeline
        # would have built before applying the Revealed treatment.
        if config.enable_brightness:
            img = brighten(img, config.brightness_factor)
        if config.enable_outlines:
            img = add_outlines(img, **{
                "mask_alpha_threshold": config.mask_alpha_threshold,
                "outer_px": config.outer_outline_px,
                "inner_px": config.inner_edge_px,
                "min_component_px": config.min_component_px,
                "color": config.outline_color,
                "outer_alpha": config.outer_outline_alpha,
                "inner_alpha": config.inner_edge_alpha,
            })

    # Revealed treatment happens before revealed shadow and state overlays. For
    # normal sv_img2img runs this receives the pre-shadow _Visible canvas.
    img = apply_revealed_xcf_effects(img, revealed_config)

    if is_visible_canvas:
        # Normal path: the input is already a 256px canvas, but should not have
        # the darker Visible shadow baked in. Underlay the lighter Revealed
        # shadow here so Visible and Revealed can use separate shadow plates.
        shadow_abs = resolve_pipeline_asset(revealed_config.shadow_path)
        if shadow_abs and shadow_abs.exists():
            canvas = Image.open(shadow_abs).convert("RGBA")
            layer_scale, offset_x, offset_y = quarter_shadow_adjustment(config, "revealed")
            canvas = fit_layer_to_canvas(
                canvas,
                config.canvas_size,
                preserve_native_scale=config.quarter_mode,
                layer_scale=layer_scale,
                offset_x=offset_x,
                offset_y=offset_y,
            )
            img = composite_ground_shadow(canvas, img, quarter=config.quarter_mode)

    src_dir   = Path(input_path).parent
    base_path = Path(output_path) if output_path else default_revealed_output_path(input_path)
    if not base_path.is_absolute():
        base_path = src_dir / base_path
    base_path.parent.mkdir(parents=True, exist_ok=True)

    if not is_visible_canvas:
        # Legacy/raw input path: resize and add the revealed shadow plate.
        img = img.resize((config.sprite_size, config.sprite_size), Image.LANCZOS)
        shadow_abs = resolve_pipeline_asset(revealed_config.shadow_path)
        if shadow_abs and shadow_abs.exists():
            canvas = Image.open(shadow_abs).convert("RGBA")
            layer_scale, offset_x, offset_y = quarter_shadow_adjustment(config, "revealed")
            canvas = fit_layer_to_canvas(
                canvas,
                config.canvas_size,
                preserve_native_scale=config.quarter_mode,
                layer_scale=layer_scale,
                offset_x=offset_x,
                offset_y=offset_y,
            )
            offset = config.resolved_offset()
            img = composite_ground_shadow(canvas, img, quarter=config.quarter_mode, offset=offset)
        else:
            canvas = Image.new("RGBA", (config.canvas_size, config.canvas_size), (0, 0, 0, 0))
            offset = config.resolved_offset()
            canvas.paste(img, offset, img)
            img = canvas

    img.save(base_path)
    results = [str(base_path)]

    # State overlays
    for tag, rel_path in overlays:
        overlay_abs = Path(__file__).resolve().parent / rel_path
        if not overlay_abs.exists():
            print(f"  Revealed overlay {tag}: not found ({rel_path}); skipping.")
            continue
        state_path = base_path.parent / f"{base_path.stem}_{tag}{base_path.suffix}"
        layer_scale, offset_x, offset_y = quarter_layer_adjustment(config, "revealed", tag)
        composite = composite_overlay(
            img,
            str(overlay_abs),
            preserve_native_scale=config.quarter_mode,
            layer_scale=layer_scale,
            offset_x=offset_x,
            offset_y=offset_y,
        )
        composite.save(state_path)
        results.append(str(state_path))

    return results


_VISIBLE_STATE_OVERLAYS: list[tuple[str, str]] = [
    ("UnderConstruction", "images/sv_visible_construction.png"),
    ("Pillaged",          "images/sv_visible_pillaged.png"),
]


_REVEALED_STATE_OVERLAYS: list[tuple[str, str]] = [
    ("UnderConstruction", "images/sv_revealed_construction.png"),
    ("Pillaged",          "images/sv_revealed_pillaged.png"),
]


def strip_pipeline_suffix(stem: str) -> str:
    """Strip one terminal SV pipeline suffix from a filename stem."""
    for suffix in ("_Visible_PreShadow", "_PreShadow", "_Visible", "_Revealed", "_UnderConstruction", "_Pillaged", "_Raw"):
        if stem.endswith(suffix):
            return stem[: -len(suffix)]
    return stem


def is_canonical_sv_edit_source(stem: str) -> bool:
    """Recognize an exported ``CSC_<QUARTER>_SV_<Building>.png`` XCF canvas.

    Older ``_Visible_PreShadow`` images are unfitted editing sprites; this
    unsuffixed source is already composed on its editing canvas. Explicit
    ``_Input``/``_Raw`` and finished-state names keep their existing routes.
    """
    if not stem.startswith("CSC_") or "_SV_" not in stem:
        return False
    return not stem.endswith((
        "_Input", "_Raw", "_Visible", "_Revealed", "_PreShadow",
        "_Visible_PreShadow", "_UnderConstruction", "_Pillaged",
    ))


def default_output_path(input_path: str) -> Path:
    input_file = Path(input_path)
    stem = strip_pipeline_suffix(input_file.stem)
    return input_file.parent / f"{stem}_Visible.png"


def default_revealed_output_path(input_path: str) -> Path:
    """Default Revealed output path for a Visible sprite input.

    ``Foo_Visible.png`` becomes ``Foo_Revealed.png``. Other inputs get the
    conservative ``<stem>_Revealed.png`` suffix.
    """
    input_file = Path(input_path)
    stem = strip_pipeline_suffix(input_file.stem)
    return input_file.parent / f"{stem}_Revealed.png"


def process_from_preshadow(
    input_path: str,
    output_path: str | Path | None = None,
    base_config: PostProcessConfig | None = None,
    revealed_config: RevealedPostProcessConfig | None = None,
    *,
    state_overlays: list[tuple[str, str]] | None = None,
    preplaced_canvas: bool = False,
) -> list[str]:
    """Build all final SV variants from a hand-edited _Visible_PreShadow image.

    This is the manual-shadow workflow:
      1. sv_img2img.py writes a large *_Visible_PreShadow.png editing image
      2. Henno paints directional/self-shadowing into that larger image
      3. this function first scales/places it onto the final 256px canvas, then
         underlays the Visible shadow plate, adds Visible state overlays, and
         builds Revealed + Revealed state overlays from that same placed canvas.

    Brightness/outlines/SAM are not repeated here; only final placement/scaling,
    shadow plates, color treatment, and state overlays happen in this stage.
    An exported XCF PNG is already laid out on a full editing canvas; pass
    ``preplaced_canvas=True`` to scale that whole canvas to the final size.
    """
    config = base_config or PostProcessConfig.from_env()
    revealed_config = revealed_config or RevealedPostProcessConfig.from_env()
    overlays = state_overlays if state_overlays is not None else _VISIBLE_STATE_OVERLAYS

    edited_pre_shadow = Image.open(input_path).convert("RGBA")
    if edited_pre_shadow.size == (config.canvas_size, config.canvas_size):
        pre_shadow_canvas = edited_pre_shadow
    elif preplaced_canvas or config.quarter_mode:
        # _Visible_PreShadow is already a full pre-shadow canvas, just at the
        # editing/export size. Scale that canvas directly for Quarter sprites.
        pre_shadow_canvas = edited_pre_shadow.resize(
            (config.canvas_size, config.canvas_size),
            Image.LANCZOS,
        )
    else:
        # First finalization step: scale/place the larger edited sprite onto the
        # target transparent canvas, but do not add the Visible shadow yet.
        placement_config = replace(config, enable_base_shadow=False, enable_resize_canvas=True)
        pre_shadow_canvas = resize_to_canvas(edited_pre_shadow, placement_config)

    # Recheck these bounds if the corresponding XCF placement changes.
    if preplaced_canvas and not config.quarter_mode and config.canvas_size == 256:
        stem = Path(input_path).stem
        if stem == "CSC_APOTHECARIES_SV_Herbalist":
            # The right-hand gap behind the table sees shaded ground.
            config = replace(config, shadow_window=(148, 136, 191, 159))
        elif stem == "CSC_APOTHECARIES_SV_Alchemist":
            # The front stair edge turns left at row 164. Following the last
            # solid pixel below it would expose the plate in front of the bellows.
            config = replace(config, shadow_stop_y=164)
    visible = underlay_shadow_canvas(pre_shadow_canvas, config)

    src_dir = Path(input_path).parent
    visible_path = Path(output_path) if output_path else default_output_path(input_path)
    if not visible_path.is_absolute():
        visible_path = src_dir / visible_path
    visible_path.parent.mkdir(parents=True, exist_ok=True)
    visible.save(visible_path)
    results = [str(visible_path)]

    for tag, rel_path in overlays:
        overlay_abs = Path(__file__).resolve().parent / rel_path
        if not overlay_abs.exists():
            print(f"  Visible overlay {tag}: not found ({rel_path}); skipping.")
            continue
        state_path = visible_path.parent / f"{visible_path.stem}_{tag}{visible_path.suffix}"
        layer_scale, offset_x, offset_y = quarter_layer_adjustment(config, "visible", tag)
        composited = composite_overlay(
            visible,
            str(overlay_abs),
            preserve_native_scale=config.quarter_mode,
            layer_scale=layer_scale,
            offset_x=offset_x,
            offset_y=offset_y,
        )
        composited.save(state_path)
        results.append(str(state_path))

    revealed_path = default_revealed_output_path(input_path)
    if output_path is not None:
        # Keep custom output directories coherent: if the Visible output was
        # explicitly directed somewhere, place Revealed siblings beside it.
        revealed_path = visible_path.parent / f"{strip_pipeline_suffix(visible_path.stem)}_Revealed{visible_path.suffix}"
    revealed_path.parent.mkdir(parents=True, exist_ok=True)

    revealed = apply_revealed_xcf_effects(pre_shadow_canvas, revealed_config)
    revealed = underlay_revealed_shadow_canvas(revealed, config, revealed_config)
    revealed.save(revealed_path)
    results.append(str(revealed_path))

    for tag, rel_path in _REVEALED_STATE_OVERLAYS:
        overlay_abs = Path(__file__).resolve().parent / rel_path
        if not overlay_abs.exists():
            print(f"  Revealed overlay {tag}: not found ({rel_path}); skipping.")
            continue
        state_path = revealed_path.parent / f"{revealed_path.stem}_{tag}{revealed_path.suffix}"
        layer_scale, offset_x, offset_y = quarter_layer_adjustment(config, "revealed", tag)
        composited = composite_overlay(
            revealed,
            str(overlay_abs),
            preserve_native_scale=config.quarter_mode,
            layer_scale=layer_scale,
            offset_x=offset_x,
            offset_y=offset_y,
        )
        composited.save(state_path)
        results.append(str(state_path))

    return results


def process(
    input_path: str,
    output_path: str | Path | None = None,
    config: PostProcessConfig | None = None,
):
    config = config or PostProcessConfig.from_env()

    if output_path is None:
        output_path = default_output_path(input_path)
    else:
        output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(input_path).convert("RGBA")

    # Step 0: background removal via rembg — only if input is effectively opaque.
    if config.enable_background_removal and not input_has_alpha(img, config.rembg_mask_alpha):
        if config.enable_padding_before_rembg:
            img, _ = pad_image(img, pad=config.rembg_pad)
        img = remove_background(img)
    elif config.enable_background_removal:
        print("  0. Background removal: input already has alpha; preserving mask...")

    if config.enable_brightness:
        img = brighten(img, config.brightness_factor)

    if config.enable_outlines:
        img = add_outlines(
            img,
            mask_alpha_threshold=config.mask_alpha_threshold,
            outer_px=config.outer_outline_px,
            inner_px=config.inner_edge_px,
            min_component_px=config.min_component_px,
            color=config.outline_color,
            outer_alpha=config.outer_outline_alpha,
            inner_alpha=config.inner_edge_alpha,
        )

    if config.enable_sam_outlines:
        try:
            print("  SAM structural outlines: on")
            import sv_sam_outline
            img = sv_sam_outline.apply_sam_sv_outlines(img)
        except Exception as exc:
            print(f"  SAM outlines: failed ({exc}); continuing without SAM.")

    if config.enable_resize_canvas:
        img = resize_to_canvas(img, config)

    img.save(output_path)
    return str(output_path)


def add_processing_options(parser: argparse.ArgumentParser) -> None:
    """Add post-processing knobs to a CLI parser."""
    parser.add_argument("--revealed-from-visible", action="store_true",
                        help="Treat input as a pre-shadow 256px Visible canvas and rebuild _Revealed + state overlays only (no ComfyUI).")
    parser.add_argument("--from-preshadow", action="store_true",
                        help="Treat input as a hand-edited pre-shadow image and build all six states. Auto-enabled for *_PreShadow.png and unsuffixed CSC_*_SV_*.png inputs.")
    parser.add_argument("--preplaced-canvas", action="store_true",
                        help="With --from-preshadow, scale the whole exported editing canvas to 256px instead of fitting it into the sprite box. Automatic for unsuffixed CSC_*_SV_*.png inputs.")
    parser.add_argument("--raw-input", action="store_true",
                        help="Force the original raw-image processing path even when the name matches an exported CSC SV canvas.")
    parser.add_argument("--background-removal", dest="enable_background_removal", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--padding-before-rembg", dest="enable_padding_before_rembg", action=argparse.BooleanOptionalAction, default=None,
                        help="Add gray padding before rembg for better edge detection. Default/env: on.")
    parser.add_argument("--rembg-pad", type=int, default=None,
                        help="Padding border in px before rembg. Default/env: 50.")
    parser.add_argument("--rembg-mask-alpha", type=int, default=None,
                        help="Alpha threshold to detect transparent input. Default/env: 8.")
    parser.add_argument("--brightness", dest="enable_brightness", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--brightness-factor", type=float, default=None, help="Brightness multiplier. Default/env: 1.35.")

    parser.add_argument("--outlines", dest="enable_outlines", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--mask-alpha-threshold", type=int, default=None, help="Alpha threshold for outline mask. Default/env: 10.")
    parser.add_argument("--outer-outline-px", type=int, default=None, help="Outer silhouette thickness in px. Default/env: 4; 0 disables outer outline.")
    parser.add_argument("--inner-edge-px", type=int, default=None, help="Inner edge thickness in px. Default/env: 4; 0 disables inner edge.")
    parser.add_argument("--outline-color", type=parse_color, default=None, help="RGB hex outline color, e.g. #3A3A3A.")
    parser.add_argument("--outer-outline-alpha", type=int, default=None, help="Outer outline alpha 0-255. Default/env: 255.")
    parser.add_argument("--inner-edge-alpha", type=int, default=None, help="Inner edge alpha 0-255. Default/env: 200.")
    parser.add_argument("--min-component-px", type=int, default=None,
                        help="Drop outline components smaller than this pixel count. 0 disables. Default/env: 9.")

    parser.add_argument("--sam-outlines", dest="enable_sam_outlines",
                        action=argparse.BooleanOptionalAction, default=None,
                        help="Enable SAM structural outlines inside subject. Requires torch+segment_anything. Default/env: on.")

    parser.add_argument("--resize-canvas", dest="enable_resize_canvas", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--canvas-size", type=int, default=None, help="Final square canvas size. Default/env: 256.")
    parser.add_argument("--quarter", dest="quarter_mode", action="store_true",
                        help="Build a 128x128 buildingless Quarter/district SV sprite; 256px shadow and state plates keep native scale.")
    parser.add_argument("--quarter-visible-shadow-scale", type=float, default=None,
                        help="Quarter mode only: scale the Visible shadow plate before center-cropping. Default/env: 1.0.")
    parser.add_argument("--quarter-visible-shadow-offset-x", type=int, default=None,
                        help="Quarter mode only: Visible shadow plate X offset in final pixels. Positive moves right. Default/env: 0.")
    parser.add_argument("--quarter-visible-shadow-offset-y", type=int, default=None,
                        help="Quarter mode only: Visible shadow plate Y offset in final pixels. Positive moves down. Default/env: 0.")
    parser.add_argument("--quarter-revealed-shadow-scale", type=float, default=None,
                        help="Quarter mode only: scale the Revealed shadow plate before center-cropping. Default/env: 1.0.")
    parser.add_argument("--quarter-revealed-shadow-offset-x", type=int, default=None,
                        help="Quarter mode only: Revealed shadow plate X offset in final pixels. Positive moves right. Default/env: 0.")
    parser.add_argument("--quarter-revealed-shadow-offset-y", type=int, default=None,
                        help="Quarter mode only: Revealed shadow plate Y offset in final pixels. Positive moves down. Default/env: 0.")
    parser.add_argument("--quarter-visible-construction-scale", type=float, default=None,
                        help="Quarter mode only: scale the Visible construction overlay before center-cropping. Default/env: 1.0.")
    parser.add_argument("--quarter-visible-construction-offset-x", type=int, default=None,
                        help="Quarter mode only: Visible construction overlay X offset in final pixels. Positive moves right. Default/env: 0.")
    parser.add_argument("--quarter-visible-construction-offset-y", type=int, default=None,
                        help="Quarter mode only: Visible construction overlay Y offset in final pixels. Positive moves down. Default/env: 0.")
    parser.add_argument("--quarter-revealed-construction-scale", type=float, default=None,
                        help="Quarter mode only: scale the Revealed construction overlay before center-cropping. Default/env: 1.0.")
    parser.add_argument("--quarter-revealed-construction-offset-x", type=int, default=None,
                        help="Quarter mode only: Revealed construction overlay X offset in final pixels. Positive moves right. Default/env: 0.")
    parser.add_argument("--quarter-revealed-construction-offset-y", type=int, default=None,
                        help="Quarter mode only: Revealed construction overlay Y offset in final pixels. Positive moves down. Default/env: 0.")
    parser.add_argument("--quarter-visible-pillaged-scale", type=float, default=None,
                        help="Quarter mode only: scale the Visible pillaged overlay before center-cropping. Default/env: 1.0.")
    parser.add_argument("--quarter-visible-pillaged-offset-x", type=int, default=None,
                        help="Quarter mode only: Visible pillaged overlay X offset in final pixels. Positive moves right. Default/env: 0.")
    parser.add_argument("--quarter-visible-pillaged-offset-y", type=int, default=None,
                        help="Quarter mode only: Visible pillaged overlay Y offset in final pixels. Positive moves down. Default/env: 0.")
    parser.add_argument("--quarter-revealed-pillaged-scale", type=float, default=None,
                        help="Quarter mode only: scale the Revealed pillaged overlay before center-cropping. Default/env: 1.0.")
    parser.add_argument("--quarter-revealed-pillaged-offset-x", type=int, default=None,
                        help="Quarter mode only: Revealed pillaged overlay X offset in final pixels. Positive moves right. Default/env: 0.")
    parser.add_argument("--quarter-revealed-pillaged-offset-y", type=int, default=None,
                        help="Quarter mode only: Revealed pillaged overlay Y offset in final pixels. Positive moves down. Default/env: 0.")
    parser.add_argument("--sprite-size", type=int, default=None, help="Sprite size pasted onto canvas. Default/env: 160.")
    parser.add_argument("--base-shadow", dest="enable_base_shadow", action=argparse.BooleanOptionalAction, default=None,
                        help="Composite sv_visible_shadow.png behind sprite. Default/env: on.")
    parser.add_argument("--shadow-path", type=str, default=None,
                        help="Path to shadow plate PNG (expects 256x256 RGBA). Overrides env CSC_SV_SHADOW_PATH.")
    parser.add_argument("--offset-x", type=int, default=None, help="Paste X offset. Default: centered.")
    parser.add_argument("--offset-y", type=int, default=None, help="Paste Y offset. Default: centered.")

    parser.add_argument("--revealed-desaturate-mode", dest="desaturate_mode", type=int, default=None,
                        help="Revealed desaturate mode. Default/env: 3.")
    parser.add_argument("--revealed-desaturate-amount", dest="desaturate_amount", type=float, default=None,
                        help="Blend amount for the desaturate stage, 0..1. Default/env: 1.0; XCF-faithful is 1.0.")
    parser.add_argument("--revealed-brightness", dest="brightness", type=float, default=None,
                        help="Revealed pre-colorize brightness. Default/env: -0.25.")
    parser.add_argument("--revealed-contrast", dest="contrast", type=float, default=None,
                        help="Revealed pre-colorize contrast. Default/env: 0.0.")
    parser.add_argument("--revealed-hue", dest="colorize_hue", type=float, default=None,
                        help="Revealed colorize hue, 0..1. Default/env: 0.11.")
    parser.add_argument("--revealed-saturation", dest="colorize_saturation", type=float, default=None,
                        help="Revealed colorize saturation, 0..1. Default/env: 0.45.")
    parser.add_argument("--revealed-lightness", dest="colorize_lightness", type=float, default=None,
                        help="Revealed colorize lightness, -1..1. Default/env: -0.231.")
    parser.add_argument("--revealed-dark-lighten-threshold", dest="dark_lighten_threshold", type=float, default=None,
                        help="Upper luminance bound for the Revealed dark-tone lift band (0..1). Pixels at/above this are untouched. Default/env: 0.25.")
    parser.add_argument("--revealed-dark-lighten-min-threshold", dest="dark_lighten_min_threshold", type=float, default=None,
                        help="Lower luminance bound for the Revealed dark-tone lift band (0..1). Pixels below this are untouched. Default/env: 0.0.")
    parser.add_argument("--revealed-dark-lighten-amount", dest="dark_lighten_amount", type=float, default=None,
                        help="Strength of the Revealed dark-tone lift. 0 disables; 1 lifts black toward the threshold. Default/env: 0.0.")
    parser.add_argument("--revealed-sharpen-amount", dest="sharpen_amount", type=float, default=None,
                        help="Revealed-only unsharp mask strength. 0 disables; 1 is a mild normal pass. Default/env: 0.0.")
    parser.add_argument("--revealed-sharpen-radius", dest="sharpen_radius", type=float, default=None,
                        help="Radius in pixels for Revealed sharpening. Default/env: 1.0.")
    parser.add_argument("--revealed-sharpen-threshold", dest="sharpen_threshold", type=int, default=None,
                        help="Minimum tonal difference for Revealed sharpening. Higher avoids amplifying flat noise. Default/env: 3.")
    parser.add_argument("--revealed-noise-strength", dest="noise_strength", type=float, default=None,
                        help="Optional Revealed grain/noise strength. Default/env: 0.0.")
    parser.add_argument("--revealed-shadow-path", dest="revealed_shadow_path", type=str, default=None,
                        help="Revealed shadow plate PNG. Used for both pre-shadow Visible inputs and raw-input fallback.")


def add_cli_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("input", help="Input PNG to post-process; an unsuffixed CSC_*_SV_*.png is treated as an exported editing canvas.")
    parser.add_argument("output", nargs="?", help="Output PNG. Defaults to the CSC ComfyUI output folder.")
    add_processing_options(parser)


def config_from_args(args: argparse.Namespace) -> PostProcessConfig:
    config = PostProcessConfig.from_env()
    for field in config.__dataclass_fields__:
        if hasattr(args, field):
            value = getattr(args, field)
            if value is not None:
                setattr(config, field, value)
    if getattr(args, "quarter_mode", False):
        scale = 128 / config.canvas_size
        config.canvas_size = 128
        config.quarter_mode = True
        if getattr(args, "sprite_size", None) is None:
            config.sprite_size = int(round(config.sprite_size * scale))
    return config


def revealed_config_from_args(args: argparse.Namespace) -> RevealedPostProcessConfig:
    config = RevealedPostProcessConfig.from_env()
    for field in config.__dataclass_fields__:
        if hasattr(args, field):
            value = getattr(args, field)
            if value is not None:
                setattr(config, field, value)
    if getattr(args, "quarter_mode", False):
        scale = 128 / config.canvas_size
        config.canvas_size = 128
        config.quarter_mode = True
        if getattr(args, "sprite_size", None) is None:
            config.sprite_size = int(round(config.sprite_size * scale))
    if getattr(args, "revealed_shadow_path", None) is not None:
        config.shadow_path = args.revealed_shadow_path
    return config


def main() -> None:
    parser = argparse.ArgumentParser(description="Post-process a Civ 6 strategic-view sprite.")
    add_cli_options(parser)
    args = parser.parse_args()
    if args.raw_input and (args.from_preshadow or args.preplaced_canvas or args.revealed_from_visible):
        parser.error("--raw-input cannot be combined with pre-shadow or revealed modes")
    if args.revealed_from_visible and (args.from_preshadow or args.preplaced_canvas):
        parser.error("--revealed-from-visible cannot be combined with pre-shadow modes")
    if args.preplaced_canvas and not args.from_preshadow:
        parser.error("--preplaced-canvas requires --from-preshadow")
    base_config = config_from_args(args)
    input_stem = Path(args.input).stem
    canonical_edit_source = is_canonical_sv_edit_source(input_stem) and not args.raw_input
    from_preshadow = (args.from_preshadow or canonical_edit_source or
                      input_stem.endswith("_Visible_PreShadow") or input_stem.endswith("_PreShadow"))
    if from_preshadow:
        if canonical_edit_source:
            print("Exported CSC SV editing canvas: scaling the whole canvas to final size.")
        saved = process_from_preshadow(
            args.input,
            args.output,
            base_config=base_config,
            revealed_config=revealed_config_from_args(args),
            preplaced_canvas=canonical_edit_source or args.preplaced_canvas,
        )
        print("Saved:")
        for path in saved:
            print(f"  {path}")
    elif args.revealed_from_visible:
        saved = process_revealed(
            args.input,
            args.output,
            base_config=base_config,
            revealed_config=revealed_config_from_args(args),
        )
        print("Saved:")
        for path in saved:
            print(f"  {path}")
    else:
        saved = process(args.input, args.output, config=base_config)
        print(f"Saved: {saved}")


if __name__ == "__main__":
    main()
