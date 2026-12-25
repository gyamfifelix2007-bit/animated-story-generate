from __future__ import annotations

import math
import os
import random
import shutil
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
OUT = ROOT / "output"

# Render a lightweight 2D animation at a low internal resolution, then upscale.
WIDTH, HEIGHT, FPS = 640, 360, 8
FINAL_WIDTH, FINAL_HEIGHT = 1280, 720

TITLE = os.environ.get("STORY_TITLE", "The Last Light").strip() or "The Last Light"
TARGET_MINUTES = max(5, min(20, int(os.environ.get("TARGET_MINUTES", "10"))))
SEED = sum(ord(c) for c in TITLE)
random.seed(SEED)

WORK.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

CHAPTERS = [
    ("The ordinary morning",
     "The city woke beneath a pale morning sky. Buses rolled through familiar streets, shopkeepers lifted their shutters, and families made plans for the evening. Alex was halfway to work when every screen in the city flickered at once. For one strange second, every clock showed the same impossible message: ten minutes remain. People laughed, thinking it was a prank. Then the power went out, and the laughter stopped."),
    ("The warning",
     "Phones began ringing across the city. A calm emergency broadcast repeated the same warning, but no one could explain what was coming. Alex called home. The connection broke before the call could finish. Around the streets, strangers stared at the sky as a dark line spread across the clouds. The countdown continued. Alex decided to reach home, even as the roads filled with frightened people."),
    ("A city in panic",
     "Traffic locked every major road. Some people ran toward the hills, while others searched for loved ones. Alex helped an elderly neighbour across a fallen sign and guided a lost child toward a community shelter. The warning had given everyone a deadline, but it had not told them what to do. In the middle of the confusion, helping one person became the only thing that made sense."),
    ("The impossible signal",
     "A public screen suddenly came back to life. It showed a map covered in bright points, each one representing a place where people were still connected to the emergency network. A message followed: the signal was not a countdown to an explosion. It was a countdown to a global shutdown. No one knew whether the message was genuine, but Alex noticed one location pulsing more brightly than the others."),
    ("The journey",
     "Alex and the child followed the signal through quiet side streets. Above them, the clouds twisted into a vast spiral. Windows reflected a strange silver light. At every corner they met people making difficult choices: some searched for family, some offered shelter, and some simply stood still. The city felt unfamiliar, but small acts of courage kept appearing in the darkness."),
    ("The people underground",
     "The signal led them to an old underground station. Inside, volunteers had gathered people around a battery-powered radio. An engineer explained that the network had detected an unknown event affecting every communication system on Earth. The shutdown might last seconds or it might never end. The only useful information was coming from a remote relay station beyond the city."),
    ("The final message",
     "The engineer played a recording from the relay station. A scientist said the event could be stopped, but only if someone restored a manual connection before the countdown reached zero. The route was dangerous, and the station was already losing power. Alex looked at the people gathered underground. No one could promise success. Still, the group decided that doing nothing was not an option."),
    ("Across the dark",
     "Alex, the engineer and two volunteers crossed the city carrying a portable power unit. Streetlights faded one by one. The sky grew brighter, not darker, as if dawn were rising in the wrong direction. They helped one another over broken walls and through flooded tunnels. Every obstacle cost time. Every time someone stumbled, another person reached back to help."),
    ("The relay station",
     "At last they reached the relay station on a hill above the city. Its doors were locked, and the control room was almost dark. The engineer opened the emergency panel while Alex connected the power unit. A warning appeared on the screen: the manual connection would work only once. The group had seconds to decide whether to trust the message and complete the circuit."),
    ("The choice",
     "Alex remembered the people in the station below, the child waiting for family, and the strangers who had chosen to help. The engineer gave the signal. Alex pulled the lever. For a moment, the entire world seemed to hold its breath. Then the relay lights came alive, one after another, sending a pulse across the map."),
    ("After the silence",
     "The countdown reached zero. Nothing exploded. The strange light slowly faded from the clouds, and distant power grids began to return. Phones rang, radios crackled and people heard familiar voices again. The world had not disappeared. It had come frighteningly close to losing the systems people depended on, and it had been saved by cooperation rather than one perfect hero."),
    ("What remains",
     "Years later, people still told stories about those ten minutes. Some remembered the fear; others remembered the strangers who became friends. Alex remembered the simple lesson at the centre of it all: when the future becomes uncertain, the choices people make for one another still matter. The countdown had ended, but the story of what humanity could do together was only beginning.")
]


def run(command, **kwargs):
    print("+", " ".join(map(str, command)), flush=True)
    subprocess.run(command, check=True, **kwargs)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def build_story():
    # Aim for a useful narration length. Expand with varied, story-relevant beats.
    target_words = TARGET_MINUTES * 145
    scenes = [(name, text) for name, text in CHAPTERS]
    additions = [
        "Around them, the city changed by the minute. Familiar places became strange, and every new sound made people look toward the horizon. Alex kept moving, because stopping meant giving fear too much room.",
        "The people they met did not agree about what was happening. Some were certain they understood it; others admitted they were afraid. The group learned to separate what they knew from what they only hoped was true.",
        "A small decision made a larger difference than anyone expected. Someone shared a bottle of water, someone else carried a bag, and another person stayed behind to guide families toward safety. These ordinary choices became the strength of the journey.",
        "Alex thought about how quickly an ordinary day could become unforgettable. The people in the streets had different lives and different worries, but the same uncertain future now connected them.",
    ]
    count = sum(len(p.split()) for _, p in scenes)
    i = 0
    while count < target_words:
        name, paragraph = scenes[i % len(scenes)]
        extra = additions[i % len(additions)]
        scenes[i % len(scenes)] = (name, paragraph + " " + extra)
        count += len(extra.split())
        i += 1
    return scenes


def draw_background(draw, scene_index, t):
    palettes = [
        ((15, 25, 48), (79, 92, 126)),
        ((32, 22, 46), (126, 67, 77)),
        ((8, 38, 54), (49, 102, 111)),
        ((37, 28, 29), (132, 82, 58)),
    ]
    top, bottom = palettes[scene_index % len(palettes)]
    for y in range(HEIGHT):
        f = y / HEIGHT
        c = tuple(int(top[k] * (1-f) + bottom[k] * f) for k in range(3))
        draw.line((0, y, WIDTH, y), fill=c)

    # Distant moon / glow and layered skyline
    glow_x = int(480 + 18 * math.sin(t * 0.35 + scene_index))
    draw.ellipse((glow_x-52, 35, glow_x+52, 139), fill=(255, 204, 145))
    draw.ellipse((glow_x-68, 19, glow_x+68, 155), outline=(255, 220, 180), width=2)
    horizon = 245
    x = 0
    rng = random.Random(SEED + scene_index * 31)
    while x < WIDTH:
        w = rng.randint(25, 64)
        h = rng.randint(45, 145)
        draw.rectangle((x, horizon-h, x+w, horizon), fill=(13, 19, 34))
        for wx in range(x+5, x+w-3, 10):
            for wy in range(horizon-h+10, horizon-7, 15):
                if rng.random() > 0.48:
                    draw.rectangle((wx, wy, wx+3, wy+5), fill=(255, 202, 125))
        x += w + 4
    draw.rectangle((0, horizon, WIDTH, HEIGHT), fill=(12, 17, 28))
    # Ground perspective lines
    for j in range(7):
        y = horizon + 15 + j*j*2
        draw.line((0, y, WIDTH, y), fill=(37, 46, 61), width=1)


def draw_stickman(draw, x, ground, scale, phase, action, facing=1):
    """Draw one expressive white stickman with animated limbs."""
    head_r = int(13 * scale)
    torso = 43 * scale
    leg = 35 * scale
    arm = 29 * scale
    bob = math.sin(phase * 2) * 2.5 * scale
    head_y = ground - torso - leg - head_r*2 + bob
    cx = x
    white = (247, 249, 255)
    outline = (18, 24, 38)
    width = max(3, int(5 * scale))

    # Head and face
    draw.ellipse((cx-head_r, head_y, cx+head_r, head_y+head_r*2),
                 fill=white, outline=outline, width=max(1, int(2*scale)))
    eye_y = head_y + head_r*0.85
    eye_x = cx + facing * head_r * 0.35
    draw.ellipse((eye_x-2*scale, eye_y-2*scale, eye_x+1*scale, eye_y+1*scale), fill=outline)
    draw.arc((cx-5*scale, head_y+head_r*0.85, cx+6*scale, head_y+head_r*1.55),
             start=15, end=150, fill=outline, width=max(1, int(1.5*scale)))

    shoulder = (cx, head_y + head_r*2 + 2*scale)
    hip = (cx, shoulder[1] + torso)
    draw.line((shoulder, hip), fill=white, width=width)

    swing = math.sin(phase * 2.5)
    if action == "run":
        left_arm = (cx - arm*0.65, shoulder[1] + swing*arm*0.65)
        right_arm = (cx + arm*0.65, shoulder[1] - swing*arm*0.65)
        left_foot = (cx - leg*0.75, ground - max(0, swing)*leg*0.55)
        right_foot = (cx + leg*0.75, ground - max(0, -swing)*leg*0.55)
    elif action == "point":
        left_arm = (cx - arm*0.55, shoulder[1] + arm*0.55)
        right_arm = (cx + arm*1.35, shoulder[1] - arm*0.65)
        left_foot, right_foot = (cx-13*scale, ground), (cx+13*scale, ground)
    elif action == "raise":
        left_arm = (cx - arm*0.9, shoulder[1] - arm*0.95)
        right_arm = (cx + arm*0.9, shoulder[1] - arm*0.95)
        left_foot, right_foot = (cx-13*scale, ground), (cx+13*scale, ground)
    elif action == "walk":
        left_arm = (cx - arm*0.7, shoulder[1] - swing*arm*0.45)
        right_arm = (cx + arm*0.7, shoulder[1] + swing*arm*0.45)
        left_foot = (cx - 12*scale - swing*leg*0.45, ground - max(0, swing)*leg*0.35)
        right_foot = (cx + 12*scale + swing*leg*0.45, ground - max(0, -swing)*leg*0.35)
    else:
        left_arm = (cx - arm*0.65, shoulder[1] + arm*0.75)
        right_arm = (cx + arm*0.65, shoulder[1] + arm*0.75)
        left_foot, right_foot = (cx-13*scale, ground), (cx+13*scale, ground)

    draw.line((shoulder, left_arm), fill=white, width=width)
    draw.line((shoulder, right_arm), fill=white, width=width)
    draw.ellipse((left_arm[0]-3*scale, left_arm[1]-3*scale,
                  left_arm[0]+3*scale, left_arm[1]+3*scale), fill=white)
    draw.ellipse((right_arm[0]-3*scale, right_arm[1]-3*scale,
                  right_arm[0]+3*scale, right_arm[1]+3*scale), fill=white)
    draw.line((hip, left_foot), fill=white, width=width)
    draw.line((hip, right_foot), fill=white, width=width)
    draw.line((left_foot, (left_foot[0]+8*scale, left_foot[1])), fill=white, width=width)
    draw.line((right_foot, (right_foot[0]+8*scale, right_foot[1])), fill=white, width=width)


def scene_action(index):
    actions = ["walk", "point", "run", "raise", "walk", "point",
               "raise", "run", "point", "raise", "walk", "idle"]
    return actions[index % len(actions)]


def render_scene(scene_index, chapter, duration, output_path):
    action = scene_action(scene_index)
    frames = max(1, int(math.ceil(duration * FPS)))
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS), "-i", "-", "-an",
        "-vf", f"scale={FINAL_WIDTH}:{FINAL_HEIGHT}:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "25",
        "-movflags", "+faststart", str(output_path)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for frame in range(frames):
            t = frame / FPS
            img = Image.new("RGB", (WIDTH, HEIGHT))
            d = ImageDraw.Draw(img)
            draw_background(d, scene_index, t)

            # Gentle camera drift and character movement across the scene.
            travel = math.sin(t * 0.42) * 22
            x = int(WIDTH * 0.48 + travel)
            ground = 326 + int(2 * math.sin(t * 2))
            draw_stickman(d, x, ground, 1.05, t, action, 1)

            # A second, smaller character appears in selected scenes for interaction.
            if scene_index in (2, 4, 5, 7, 9):
                draw_stickman(d, x + 88, ground + 2, 0.72, t + 1.3, "idle", -1)

            # Chapter marker (not full narration subtitles).
            panel = (22, 18, 618, 69)
            d.rounded_rectangle(panel, radius=10, fill=(4, 8, 18))
            d.text((38, 32), chapter.upper()[:52], font=font(18, True), fill=(255, 214, 160))
            # Subtle moving light particles
            for p in range(14):
                px = int((p * 53 + frame * (1 + p % 3)) % WIDTH)
                py = int(100 + (p * 29) % 190)
                d.ellipse((px, py, px+2, py+2), fill=(190, 215, 255))
            proc.stdin.write(img.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
    code = proc.wait()
    if code:
        raise subprocess.CalledProcessError(code, cmd)


def srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg must be installed on the GitHub runner.")

    scenes = build_story()
    narration_parts = []
    subtitles = []
    elapsed = 0.0
    clips = []

    # Clipchamp will create the final voiceover from this text file.
    for idx, (chapter, paragraph) in enumerate(scenes):
        narration_parts.append(f"{chapter}\n{paragraph}")
        words = len(paragraph.split())
        duration = max(18.0, words / 145 * 60)
        clip = WORK / f"scene_{idx+1:02}.mp4"
        print(f"Rendering animated scene {idx+1}/{len(scenes)}: {chapter} ({duration:.1f}s)", flush=True)
        render_scene(idx, chapter, duration, clip)
        clips.append(clip)
        subtitles.append((elapsed, elapsed + duration, chapter, paragraph))
        elapsed += duration

    concat = WORK / "concat.txt"
    concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    silent_video = OUT / "animated_story_silent.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat), "-c", "copy", "-movflags", "+faststart", str(silent_video)])

    narration = OUT / "narration_for_clipchamp.txt"
    narration.write_text(TITLE + "\n\n" + "\n\n".join(narration_parts), encoding="utf-8")

    srt = OUT / "captions.srt"
    with srt.open("w", encoding="utf-8") as f:
        for n, (start, end, chapter, paragraph) in enumerate(subtitles, 1):
            f.write(f"{n}\n{srt_time(start)} --> {srt_time(end)}\n")
            f.write(chapter.upper() + "\n" + paragraph + "\n\n")

    (OUT / "video_info.txt").write_text(
        f"Title: {TITLE}\nDuration: {elapsed/60:.1f} minutes\n"
        f"Resolution: {FINAL_WIDTH}x{FINAL_HEIGHT}\n"
        f"Animation: procedural 2D stickman character animation at {FPS} fps, upscaled\n"
        "Narration: generate using Clipchamp Text to speech\n"
        "Audio: add Clipchamp narration and music before final export\n",
        encoding="utf-8"
    )
    print(f"SUCCESS: {silent_video} ({elapsed/60:.1f} minutes)", flush=True)
    print(f"NARRATION: {narration}", flush=True)


if __name__ == "__main__":
    main()
