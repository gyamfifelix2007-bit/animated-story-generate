from __future__ import annotations

"""
Reusable 2D stickman animation helpers.

This module is designed to be imported by generate.py.
It supports:
- loading AI-generated background images,
- smooth camera zoom and pan,
- drawing a consistent white stickman with expressive poses,
- compositing characters over detailed backgrounds.

It does not generate AI images by itself. Create/download backgrounds separately
and place them in the project's assets/backgrounds folder.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
BACKGROUND_DIR = ROOT / "assets" / "backgrounds"

WIDTH = 1280
HEIGHT = 720

# Keep these values consistent across scenes so the character has one identity.
CHARACTER = {
    "outline": (20, 24, 32, 255),
    "body": (245, 247, 250, 255),
    "clothing": (35, 42, 55, 255),
    "eye": (15, 18, 24, 255),
}


def load_background(path: str | Path, size: tuple[int, int] = (WIDTH, HEIGHT)) -> Image.Image:
    """Load an image and cover the complete video frame without stretching."""
    image_path = Path(path)
    if not image_path.is_absolute():
        image_path = ROOT / image_path

    if not image_path.exists():
        raise FileNotFoundError(f"Background image not found: {image_path}")

    image = Image.open(image_path).convert("RGB")
    target_w, target_h = size
    scale = max(target_w / image.width, target_h / image.height)
    resized = image.resize(
        (round(image.width * scale), round(image.height * scale)),
        Image.Resampling.LANCZOS,
    )
    left = (resized.width - target_w) // 2
    top = (resized.height - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h)).convert("RGBA")


def camera_move(
    image: Image.Image,
    progress: float,
    start_zoom: float = 1.0,
    end_zoom: float = 1.08,
    pan_x: float = 0.0,
    pan_y: float = 0.0,
) -> Image.Image:
    """
    Apply a smooth camera zoom/pan.
    progress is between 0.0 and 1.0.
    pan_x and pan_y are normalized offsets, usually between -1 and 1.
    """
    p = max(0.0, min(1.0, progress))
    # Smoothstep prevents abrupt starts and stops.
    p = p * p * (3.0 - 2.0 * p)
    zoom = start_zoom + (end_zoom - start_zoom) * p

    w, h = image.size
    crop_w = max(1, int(w / zoom))
    crop_h = max(1, int(h / zoom))
    max_left = w - crop_w
    max_top = h - crop_h

    left = int(max_left * (0.5 + 0.5 * max(-1.0, min(1.0, pan_x))))
    top = int(max_top * (0.5 + 0.5 * max(-1.0, min(1.0, pan_y))))

    cropped = image.crop((left, top, left + crop_w, top + crop_h))
    return cropped.resize((w, h), Image.Resampling.LANCZOS)


def _line(draw: ImageDraw.ImageDraw, points, fill, width: int):
    draw.line(points, fill=fill, width=width, joint="curve")


def draw_stickman(
    image: Image.Image,
    x: int,
    ground_y: int,
    scale: float = 1.0,
    time_seconds: float = 0.0,
    pose: str = "idle",
    facing: int = 1,
    outfit: str = "hoodie",
    expression: str = "neutral",
) -> Image.Image:
    """
    Draw the channel's white stickman character onto a transparent layer,
    then composite it over image.

    Poses: idle, walk, run, point, wave, scared, help, celebrate.
    Expressions: neutral, happy, worried, shocked, angry.
    """
    base = image.convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    s = max(0.35, scale)
    x = int(x)
    ground_y = int(ground_y)
    facing = 1 if facing >= 0 else -1

    # Proportions are fixed so the character remains recognizable.
    head_r = int(34 * s)
    head_cx = x
    bob = math.sin(time_seconds * 7.0) * 4.0 * s if pose in ("walk", "run") else 0
    head_cy = int(ground_y - 190 * s + bob)
    shoulder_y = int(head_cy + head_r + 5 * s)
    hip_y = int(ground_y - 75 * s + bob)
    shoulder = (x, shoulder_y)
    hip = (x, hip_y)

    outline = CHARACTER["outline"]
    white = CHARACTER["body"]
    clothing = CHARACTER["clothing"]
    eye = CHARACTER["eye"]
    line_w = max(4, int(9 * s))

    # Soft contact shadow.
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(
        (x - 48 * s, ground_y - 8 * s, x + 48 * s, ground_y + 9 * s),
        fill=(0, 0, 0, 90),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(2, int(5 * s))))
    base.alpha_composite(shadow)

    # Legs: animated gait for walking/running.
    swing = math.sin(time_seconds * (9.0 if pose == "run" else 5.0))
    stride = 42 * s if pose == "run" else 25 * s
    if pose in ("walk", "run"):
        left_foot = (x - 18 * s + swing * stride, ground_y - max(0, swing) * 24 * s)
        right_foot = (x + 18 * s - swing * stride, ground_y - max(0, -swing) * 24 * s)
    else:
        left_foot = (x - 25 * s, ground_y)
        right_foot = (x + 25 * s, ground_y)

    # Hoodie/body silhouette with dark outline and white interior.
    torso_box = (x - 31 * s, shoulder_y - 2 * s, x + 31 * s, hip_y + 8 * s)
    d.rounded_rectangle(torso_box, radius=int(18 * s), fill=clothing, outline=outline, width=max(2, int(3*s)))
    d.ellipse(
        (head_cx-head_r, head_cy-head_r, head_cx+head_r, head_cy+head_r),
        fill=white, outline=outline, width=max(3, int(5*s))
    )

    # Face: brows and eyes make expressions readable at normal video size.
    eye_y = head_cy - 2 * s
    eye_dx = 12 * s
    brow_y = eye_y - 13 * s
    if expression in ("worried", "shocked"):
        brow_slant = 7 * s
    elif expression == "angry":
        brow_slant = -7 * s
    else:
        brow_slant = 0

    for side in (-1, 1):
        ex = head_cx + side * eye_dx
        d.ellipse((ex-4*s, eye_y-5*s, ex+4*s, eye_y+5*s), fill=eye)
        _line(d, [(ex-8*s, brow_y), (ex+5*s, brow_y+brow_slant)], outline, max(2, int(3*s)))

    if expression == "shocked":
        d.ellipse((x-7*s, head_cy+13*s, x+7*s, head_cy+31*s), outline=outline, width=max(2, int(3*s)))
    elif expression == "happy":
        d.arc((x-14*s, head_cy+5*s, x+14*s, head_cy+27*s), 10, 170, fill=outline, width=max(2, int(3*s)))
    elif expression in ("worried", "angry"):
        d.arc((x-12*s, head_cy+15*s, x+12*s, head_cy+31*s), 190, 350, fill=outline, width=max(2, int(3*s)))
    else:
        _line(d, [(x-8*s, head_cy+20*s), (x+8*s, head_cy+20*s)], outline, max(2, int(3*s)))

    # Arms and hands.
    arm_len = 57 * s
    if pose == "point":
        arms = [
            (x - 38*s, shoulder_y + 42*s),
            (x + facing * 95*s, shoulder_y - 28*s),
        ]
    elif pose == "wave":
        arms = [
            (x - 42*s, shoulder_y + 35*s),
            (x + facing * 45*s, shoulder_y - 78*s),
        ]
    elif pose == "scared":
        arms = [
            (x - 43*s, shoulder_y - 5*s),
            (x + 43*s, shoulder_y - 5*s),
        ]
    elif pose == "celebrate":
        arms = [
            (x - 50*s, shoulder_y - 65*s),
            (x + 50*s, shoulder_y - 65*s),
        ]
    elif pose == "help":
        arms = [
            (x - 42*s, shoulder_y + 22*s),
            (x + 58*s, shoulder_y + 20*s),
        ]
    elif pose in ("walk", "run"):
        arm_swing = math.sin(time_seconds * (9.0 if pose == "run" else 5.0) + math.pi) * arm_len * 0.55
        arms = [
            (x - 40*s, shoulder_y + arm_swing),
            (x + 40*s, shoulder_y - arm_swing),
        ]
    else:
        arms = [
            (x - 42*s, shoulder_y + 43*s),
            (x + 42*s, shoulder_y + 43*s),
        ]

    # Draw legs behind torso for clean layering.
    for foot in (left_foot, right_foot):
        _line(d, [hip, foot, (foot[0] + 13*s, foot[1])], outline, line_w + 3)
        _line(d, [hip, foot, (foot[0] + 13*s, foot[1])], white, line_w)

    for hand in arms:
        _line(d, [shoulder, hand], outline, line_w + 3)
        _line(d, [shoulder, hand], white, line_w)
        d.ellipse(
            (hand[0]-8*s, hand[1]-8*s, hand[0]+8*s, hand[1]+8*s),
            fill=white, outline=outline, width=max(2, int(3*s))
        )

    # Small outfit detail.
    if outfit == "hoodie":
        d.arc((x-23*s, shoulder_y+3*s, x+23*s, shoulder_y+40*s), 10, 170, fill=(150, 160, 175, 255), width=max(2, int(2*s)))
    elif outfit == "jacket":
        _line(d, [(x, shoulder_y+8*s), (x, hip_y)], (170, 180, 195, 255), max(2, int(2*s)))

    base.alpha_composite(layer)
    return base


def render_frame(
    background: Image.Image,
    progress: float,
    time_seconds: float,
    character_x: int,
    ground_y: int,
    pose: str = "idle",
    expression: str = "neutral",
    start_zoom: float = 1.0,
    end_zoom: float = 1.08,
    pan_x: float = 0.0,
    pan_y: float = 0.0,
) -> Image.Image:
    """Convenience function for one complete background + camera + character frame."""
    frame = camera_move(background, progress, start_zoom, end_zoom, pan_x, pan_y)
    return draw_stickman(
        frame,
        character_x,
        ground_y,
        time_seconds=time_seconds,
        pose=pose,
        expression=expression,
    )
