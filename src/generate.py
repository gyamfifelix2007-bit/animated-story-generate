from __future__ import annotations

import math
import os
import random
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
OUT = ROOT / "output"

# Lightweight frame-by-frame 2D animation. The final video is 720p.
WIDTH, HEIGHT, FPS = 640, 360, 8
FINAL_WIDTH, FINAL_HEIGHT = 1280, 720

TITLE = os.environ.get(
    "STORY_TITLE",
    "The Last 10 Minutes Before Humanity Disappears"
).strip() or "The Last 10 Minutes Before Humanity Disappears"
TARGET_MINUTES = max(5, min(20, int(os.environ.get("TARGET_MINUTES", "10"))))
SEED = sum(ord(c) for c in TITLE)
random.seed(SEED)

WORK.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

# A complete story written for this title. Each chapter becomes its own
# animation clip and its own Clipchamp narration section.
CHAPTERS = [
    ("00: The ordinary day",
     "At 8:17 in the morning, the world was doing what it always did. Trains crossed crowded cities. Children hurried into classrooms. Shopkeepers lifted metal shutters, and millions of people checked their phones before breakfast. In a small apartment above a busy street, a young man named Alex was looking for his keys. His sister Maya was already waiting outside. Then every phone in the building vibrated at exactly the same moment. Every television switched to a black screen. A white number appeared, followed by a sentence that made no sense: TEN MINUTES UNTIL HUMANITY DISAPPEARS. People stared. Some laughed. A few began recording. Then the same message appeared on billboards, airport screens, traffic lights, and computers across the planet. It was not a local warning. It was everywhere."),
    ("01: The first minute",
     "At first, people searched for an explanation. Governments called it a cyberattack. News presenters asked viewers to remain calm. Scientists checked their instruments and found no earthquake, no asteroid, and no warning from space. Alex tried to call Maya, who was only a few streets away, but the call would not connect. The countdown continued on every screen. Nine minutes. In the street, drivers abandoned their cars and ran toward open spaces. A woman pulled her child away from a crossing. A bus stopped in the middle of an intersection. The city had not been attacked, but the fear was real. For the first time, millions of people were looking at the same clock and wondering whether they would see the next minute."),
    ("02: The world looks up",
     "The sky began to change. Thin silver lines appeared above the clouds, stretching from one horizon to the other. They did not move like aircraft trails. They formed a pattern, as if an invisible hand were drawing a net around the Earth. Observatories on different continents reported the same strange signal. The lines were not objects in the atmosphere. They were appearing in the images captured by cameras and telescopes. Alex reached the main road and saw people pointing upward. Some prayed. Some shouted at the sky. Others stood completely still. Then a deep vibration passed through the buildings. Windows rattled, streetlights blinked, and the countdown dropped below eight minutes."),
    ("03: A message from everywhere",
     "A voice interrupted every radio station. It spoke in dozens of languages, but the message was the same. It said that a phenomenon called the Quiet had reached the planet. It was not a weapon and it was not alive. It was a wave moving through space, switching off the signals that allowed matter, energy, and information to remain connected. The voice warned that when the wave completed its passage, the physical world would lose its structure. The broadcast ended before anyone could ask a question. Scientists argued that the explanation was impossible. But the silver lines were spreading, and the ground beneath the city had begun to tremble. Alex finally received one short message from Maya: I am at the old station. Find me."),
    ("04: The streets fill",
     "Alex ran toward the station. Around him, the city was coming apart in small, frightening ways. Traffic lights showed every colour at once. Digital signs displayed the same countdown. Elevators stopped between floors, and people helped one another climb the stairs. A delivery rider dropped his bicycle and carried an injured stranger toward a doorway. A shopkeeper opened his doors and let frightened families shelter inside. There was no single direction in which to run. Every road was crowded, and every person had someone they wanted to find. Alex pushed through the crowd, calling Maya's name. With six minutes remaining, the lights above the city began to go out one district at a time."),
    ("05: The last connection",
     "At the old station, Alex found Maya beside a group of strangers gathered around a battery-powered radio. An engineer named Nia had been listening to emergency frequencies. She had discovered something unexpected: the Quiet was moving in pulses, and a weak signal was coming from a research facility outside the city. The signal repeated a short sequence every few seconds. Nia believed it was a message from a team that had found a way to interrupt the wave. The facility was too far to reach on foot before the countdown ended. But the old station still had an emergency transmitter. If they could send the signal back through the network, perhaps other stations could repeat it. It was a desperate idea, but it was the only idea they had."),
    ("06: The choice",
     "Nia explained the risk. The transmitter needed more power than the station could provide. A portable power unit was stored in a maintenance building across the flooded lower road. Someone would have to retrieve it, carry it back, and connect it by hand. The route was dangerous, and the countdown showed four minutes. Alex looked at Maya. She was frightened, but she did not ask him to stay. Around them, people began to volunteer. A mechanic offered a trolley. A nurse gathered supplies. Two teenagers held emergency lights while an older man marked the safest route on a paper map. No one knew whether the plan would work. They only knew that waiting for the end would not save anyone."),
    ("07: Through the dark",
     "Alex, Nia, and the mechanic crossed the lower road as water rose around their shoes. The silver pattern overhead pulsed brighter. For a moment, every sound disappeared. Then the city returned in a rush: alarms, footsteps, distant voices, and the crackle of failing speakers. They reached the maintenance building and found the power unit behind a jammed security door. The mechanic forced it open while Alex pulled the heavy unit onto the trolley. A section of ceiling collapsed behind them. They escaped into the street just as another wave of darkness passed through the buildings. Three minutes remained. Back at the station, Maya kept the transmitter ready and repeated the signal so the others would know they were coming."),
    ("08: The signal",
     "The group reached the station and connected the power unit. Nia entered the repeating sequence into the transmitter. At first, nothing happened. Then a tiny green light appeared. One signal became two. Two became dozens as other emergency stations across the city received the pattern and repeated it. On the radio, voices from distant countries began reporting the same response. The signal was spreading farther than anyone expected. But the Quiet was still approaching. The silver lines had joined into a glowing circle above the horizon. The transmitter began to overheat. Nia warned that they could send the sequence only once more before the equipment failed. Alex watched the countdown. Less than two minutes remained."),
    ("09: The final minute",
     "The radio filled with voices. A station in another country had received the signal. Then another. Then a research team confirmed that the repeating sequence was disturbing the Quiet's pattern. It was not stopping the wave, but it was breaking its perfect rhythm. Nia adjusted the transmitter while Alex held the power cable in place. Maya stood beside them, counting each second aloud. The lights went out. The station fell into darkness, except for the small green signal on the control panel. For several long moments, nobody moved. Then the radio crackled with one clear sentence: THE PATTERN IS BREAKING. The countdown reached thirty seconds. Above the city, the silver circle began to fracture into separate points of light."),
    ("10: Zero",
     "Ten seconds. Nine. Eight. The entire world seemed to become silent. Alex held the cable. Nia watched the signal. Maya closed her eyes. Three. Two. One. Zero. The screen went black. For a moment, there was nothing: no alarms, no radio, no distant traffic. Then a single light flickered above the station. Another appeared across the road. The radio clicked, and a voice whispered that the wave had passed. The silver lines dissolved from the sky. The buildings remained. The streets remained. People were still there. Humanity had not disappeared. The countdown had not been a prediction of an unavoidable ending. It had been the final warning that gave people a chance to act together."),
    ("11: The morning after",
     "When daylight returned, the world was damaged but alive. Communication networks slowly came back online. Families found one another in shelters and stations. Emergency crews moved through the streets, helping those who had been injured. Scientists later said the signal had disrupted the Quiet long enough for it to pass without completing its destructive pattern. No one could prove why the sequence worked, or whether it would work again. Alex and Maya walked home as the first sunlight reached the rooftops. They passed the same shopkeepers, drivers, and strangers they had seen during the countdown. Nobody looked quite the same. The world had spent ten minutes believing it was about to end. And in those ten minutes, people had discovered what mattered most."),
    ("12: What the countdown left behind",
     "Years later, the story was still told. Some remembered the impossible message on their screens. Others remembered the silver sky, the darkness, and the moment the radio came back to life. Alex remembered the people who had helped without asking who deserved to be saved. The event changed how the world prepared for disasters. Cities built stronger emergency networks, and communities learned to work together before a crisis arrived. But the lesson was not really about technology. It was about the choices made when time was running out. The world had nearly lost everything. It survived because ordinary people shared what they had, trusted one another, and acted while there was still time. The countdown reached zero. Humanity did not.")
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


def srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def draw_gradient(draw, scene_index):
    palettes = [
        ((8, 15, 34), (51, 73, 111)),
        ((24, 12, 30), (117, 53, 65)),
        ((5, 28, 43), (37, 92, 110)),
        ((30, 20, 18), (119, 78, 51)),
        ((7, 17, 32), (70, 81, 112)),
    ]
    top, bottom = palettes[scene_index % len(palettes)]
    for y in range(HEIGHT):
        f = y / HEIGHT
        color = tuple(int(top[k] * (1 - f) + bottom[k] * f) for k in range(3))
        draw.line((0, y, WIDTH, y), fill=color)


def draw_city(draw, scene_index, t):
    horizon = 250
    rng = random.Random(SEED + scene_index * 47)
    x = -5
    while x < WIDTH:
        w = rng.randint(25, 58)
        h = rng.randint(55, 150)
        shade = rng.randint(10, 25)
        draw.rectangle((x, horizon - h, x + w, horizon), fill=(shade, shade + 5, shade + 15))
        for wx in range(x + 5, x + w - 3, 10):
            for wy in range(horizon - h + 12, horizon - 8, 16):
                if rng.random() > 0.45:
                    draw.rectangle((wx, wy, wx + 3, wy + 5), fill=(255, 190, 112))
        x += w + 4
    draw.rectangle((0, horizon, WIDTH, HEIGHT), fill=(10, 14, 25))
    for j in range(6):
        y = horizon + 16 + j * j * 3
        draw.line((0, y, WIDTH, y), fill=(36, 47, 65), width=1)

    # The strange silver pattern changes as the countdown advances.
    if scene_index >= 2:
        for k in range(5):
            xx = int((k * 155 + 35 + math.sin(t * 0.5 + k) * 12) % WIDTH)
            draw.line((xx, 0, xx + 70, 150), fill=(160, 202, 232), width=2)
        glow = 20 + int(12 * (1 + math.sin(t * 2)))
        draw.ellipse((470 - glow, 45 - glow, 470 + glow, 45 + glow),
                     outline=(190, 220, 255), width=2)


def draw_stickman(draw, x, ground, scale, phase, action, facing=1, accent=(255, 255, 255)):
    """Expressive white stick figure with visibly changing body poses."""
    r = max(6, int(12 * scale))
    torso = 35 * scale
    limb = 27 * scale
    bob = math.sin(phase * 2.2) * 2.5 * scale
    head_y = ground - torso - 30 * scale - 2 * r + bob
    cx = int(x)
    white = accent
    dark = (13, 19, 32)
    lw = max(2, int(4 * scale))

    # Head, eyes and mouth
    draw.ellipse((cx-r, head_y, cx+r, head_y+2*r), fill=white, outline=dark, width=2)
    eye_y = head_y + r * 0.82
    eye_x = cx + facing * r * 0.34
    draw.ellipse((eye_x-1.8*scale, eye_y-1.8*scale, eye_x+1.8*scale, eye_y+1.8*scale), fill=dark)
    if action in ("scared", "shock"):
        draw.ellipse((cx-3*scale, head_y+1.12*r, cx+3*scale, head_y+1.55*r), outline=dark, width=2)
    else:
        draw.arc((cx-5*scale, head_y+r, cx+5*scale, head_y+1.55*r),
                 start=15, end=155, fill=dark, width=2)

    shoulder = (cx, head_y + 2*r)
    hip = (cx, shoulder[1] + torso)
    draw.line((shoulder, hip), fill=white, width=lw)
    swing = math.sin(phase * 3.0)

    if action == "run":
        arms = ((cx-limb, shoulder[1]-swing*limb*.55),
                (cx+limb, shoulder[1]+swing*limb*.55))
        feet = ((cx-18*scale-swing*limb*.65, ground-max(0, swing)*15*scale),
                (cx+18*scale+swing*limb*.65, ground-max(0, -swing)*15*scale))
    elif action == "point":
        arms = ((cx-limb*.7, shoulder[1]+limb*.65),
                (cx+limb*1.45, shoulder[1]-limb*.55))
        feet = ((cx-12*scale, ground), (cx+12*scale, ground))
    elif action == "raise":
        arms = ((cx-limb*.8, shoulder[1]-limb),
                (cx+limb*.8, shoulder[1]-limb))
        feet = ((cx-12*scale, ground), (cx+12*scale, ground))
    elif action == "scared":
        arms = ((cx-limb*.8, shoulder[1]-limb*.25),
                (cx+limb*.8, shoulder[1]-limb*.25))
        feet = ((cx-12*scale, ground), (cx+12*scale, ground))
    elif action == "help":
        arms = ((cx-limb*.8, shoulder[1]+limb*.1),
                (cx+limb*1.15, shoulder[1]+limb*.1))
        feet = ((cx-12*scale, ground), (cx+12*scale, ground))
    else:
        arms = ((cx-limb*.7, shoulder[1]+limb*.7),
                (cx+limb*.7, shoulder[1]+limb*.7))
        feet = ((cx-12*scale, ground), (cx+12*scale, ground))

    for hand in arms:
        draw.line((shoulder, hand), fill=white, width=lw)
        draw.ellipse((hand[0]-3*scale, hand[1]-3*scale,
                      hand[0]+3*scale, hand[1]+3*scale), fill=white)
    for foot in feet:
        draw.line((hip, foot), fill=white, width=lw)
        draw.line((foot, (foot[0]+8*scale, foot[1])), fill=white, width=lw)


def draw_scene_details(draw, index, t):
    # Visual symbols change by chapter to avoid one repeated empty skyline.
    if index in (0, 1):
        # Phone / public countdown screen
        draw.rounded_rectangle((35, 92, 170, 170), radius=8, fill=(5, 8, 16), outline=(180, 200, 220), width=2)
        draw.text((54, 105), "10:00" if index == 0 else "09:00", font=font(25, True), fill=(255, 90, 90))
        draw.text((52, 142), "REMAIN", font=font(12, True), fill=(235, 240, 250))
    elif index in (2, 3, 8, 9):
        # Large glowing sky pattern / signal waves
        for radius in (28, 48, 68):
            offset = int(5 * math.sin(t * 2 + radius))
            draw.ellipse((430-radius-offset, 115-radius-offset,
                          430+radius+offset, 115+radius+offset),
                         outline=(170, 215, 250), width=2)
    elif index in (4, 6, 7):
        # Road barriers and emergency lights
        draw.rectangle((35, 240, 160, 252), fill=(180, 55, 48))
        for xx in range(42, 160, 24):
            draw.line((xx, 240, xx+12, 252), fill=(245, 220, 180), width=4)
        draw.ellipse((530, 185, 550, 205), fill=(255, 70, 70))
    elif index in (5,):
        # Radio and transmitter
        draw.rounded_rectangle((430, 145, 570, 225), radius=8, fill=(18, 27, 39), outline=(160, 180, 200), width=2)
        for yy in range(160, 205, 12):
            draw.line((450, yy, 520, yy), fill=(90, 180, 170), width=2)
        draw.ellipse((535, 165, 553, 183), outline=(100, 230, 150), width=3)
    elif index in (10, 11, 12):
        # Dawn glow
        draw.ellipse((435, 75, 520, 160), fill=(255, 205, 130))
        draw.ellipse((415, 55, 540, 180), outline=(255, 220, 170), width=2)


def action_for(index):
    actions = ["walk", "scared", "point", "raise", "run", "help",
               "point", "run", "raise", "scared", "raise", "walk", "idle"]
    return actions[index % len(actions)]


def render_scene(scene_index, chapter, duration, output_path):
    frames = max(1, int(math.ceil(duration * FPS)))
    action = action_for(scene_index)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS), "-i", "-", "-an",
        "-vf", f"scale={FINAL_WIDTH}:{FINAL_HEIGHT}:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
        "-movflags", "+faststart", str(output_path)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for frame in range(frames):
            t = frame / FPS
            img = Image.new("RGB", (WIDTH, HEIGHT))
            d = ImageDraw.Draw(img)
            draw_gradient(d, scene_index)
            draw_city(d, scene_index, t)
            draw_scene_details(d, scene_index, t)

            # Character position and pose change throughout the chapter.
            travel = math.sin(t * 0.75 + scene_index) * 38
            x = int(WIDTH * 0.48 + travel)
            ground = 326 + int(3 * math.sin(t * 2.1))
            draw_stickman(d, x, ground, 1.05, t, action)

            # Add a companion in selected scenes to show interaction.
            if scene_index in (4, 5, 6, 7, 8, 9, 10):
                companion_action = "help" if scene_index in (5, 6, 7) else "raise"
                draw_stickman(d, x + 82, ground + 1, 0.72, t + 1.4,
                              companion_action, -1, (220, 235, 255))

            # Chapter label
            d.rounded_rectangle((18, 16, 622, 58), radius=8, fill=(4, 8, 18))
            d.text((32, 28), chapter.upper()[:62], font=font(15, True), fill=(255, 215, 160))

            # Small moving particles add depth during the sky event.
            for p in range(12):
                px = int((p * 57 + frame * (1 + p % 3)) % WIDTH)
                py = int(90 + (p * 31) % 145)
                d.ellipse((px, py, px+2, py+2), fill=(185, 215, 245))
            proc.stdin.write(img.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
    code = proc.wait()
    if code:
        raise subprocess.CalledProcessError(code, cmd)


def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg must be installed on the GitHub runner.")

    narration_parts = []
    subtitles = []
    elapsed = 0.0
    clips = []

    # Keep the full story intact. The requested target is a minimum pacing goal;
    # no repeated filler paragraphs are added to inflate the script.
    for idx, (chapter, paragraph) in enumerate(CHAPTERS):
        narration_parts.append(f"{chapter}\n{paragraph}")
        words = len(paragraph.split())
        duration = max(24.0, words / 145 * 60)
        clip = WORK / f"scene_{idx+1:02}.mp4"
        print(
            f"Rendering scene {idx+1}/{len(CHAPTERS)}: {chapter} "
            f"({duration:.1f}s)",
            flush=True
        )
        render_scene(idx, chapter, duration, clip)
        clips.append(clip)
        subtitles.append((elapsed, elapsed + duration, chapter, paragraph))
        elapsed += duration

    concat = WORK / "concat.txt"
    concat.write_text(
        "".join(f"file '{p.as_posix()}'\n" for p in clips),
        encoding="utf-8"
    )
    silent_video = OUT / "animated_story_silent.mp4"
    run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat), "-c", "copy", "-movflags", "+faststart",
        str(silent_video)
    ])

    # Each chapter is clearly separated for easier Clipchamp text-to-speech.
    narration = OUT / "narration_for_clipchamp.txt"
    narration.write_text(
        TITLE + "\n\n" + "\n\n".join(narration_parts),
        encoding="utf-8"
    )

    srt = OUT / "captions.srt"
    with srt.open("w", encoding="utf-8") as f:
        for n, (start, end, chapter, paragraph) in enumerate(subtitles, 1):
            f.write(
                f"{n}\n{srt_time(start)} --> {srt_time(end)}\n"
                f"{chapter.upper()}\n{paragraph}\n\n"
            )

    info = (
        f"Title: {TITLE}\n"
        f"Duration: {elapsed/60:.1f} minutes at 145 words per minute\n"
        f"Resolution: {FINAL_WIDTH}x{FINAL_HEIGHT}\n"
        f"Animation: procedural 2D stickman animation at {FPS} fps, upscaled\n"
        "Narration: generate chapter by chapter using Clipchamp Text to speech\n"
        "Audio: add narration and music in Clipchamp before final export\n"
    )
    (OUT / "video_info.txt").write_text(info, encoding="utf-8")

    print(f"SUCCESS: {silent_video} ({elapsed/60:.1f} minutes)", flush=True)
    print(f"NARRATION: {narration}", flush=True)
    print(f"CAPTIONS: {srt}", flush=True)


if __name__ == "__main__":
    main()
