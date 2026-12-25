from __future__ import annotations

import math
import os
import random
import re
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
OUT = ROOT / "output"
WIDTH, HEIGHT, FPS = 1280, 720, 24

TITLE = os.environ.get("STORY_TITLE", "The Last Light")
TARGET_MINUTES = max(10, min(20, int(os.environ.get("TARGET_MINUTES", "10"))))
VOICE = os.environ.get("STORY_VOICE", "en-us")
SEED = sum(ord(c) for c in TITLE)
random.seed(SEED)

WORK.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)


def run(command):
    print("+", " ".join(map(str, command)), flush=True)
    subprocess.run(command, check=True)


def clean_title(value):
    return re.sub(r"\s+", " ", value).strip()[:140]


def make_story(title, target_minutes):
    """Offline narrative builder: no external API or model required."""
    title = clean_title(title)
    lead = [
        f"No one understood what the title '{title}' would come to mean.",
        "At first, the world carried on as if nothing had changed.",
        "But beneath the familiar noise of everyday life, something extraordinary was beginning.",
    ]
    chapters = [
        ("The ordinary morning", "The day began with small, ordinary details: distant traffic, warm windows, hurried footsteps and people thinking about tomorrow. In a quiet corner of the city, one person noticed a detail that everyone else had overlooked. It was not dramatic. It was simply out of place, and that made it impossible to forget."),
        ("A signal in the distance", "By midday, the strange detail had become a pattern. Messages arrived from different places, each describing the same unexplained event in a different way. Experts searched for a simple explanation. Neighbours shared rumours. The person who had noticed it first began collecting every clue, convinced that the answers belonged together."),
        ("The first decision", "There were two choices: ignore the evidence and protect a comfortable routine, or step into uncertainty and find out what was happening. The decision seemed small, but it changed everything that followed. A trusted friend offered help, and together they began a journey through places that suddenly felt unfamiliar."),
        ("Beyond the familiar", "Outside the familiar streets, the scale of the mystery became clear. Empty stations, silent screens and strange lights made the world feel larger and more fragile. Every discovery answered one question and opened another. The travellers learned that courage was not the absence of fear; it was the decision to keep moving while fear was present."),
        ("The hidden explanation", "An old record revealed that the event had a history. It had been misunderstood, hidden in plain sight and passed from one generation to the next as a warning. The record did not provide an easy solution. It offered a responsibility: understand the truth, share it carefully and decide what should happen next."),
        ("A difficult alliance", "People who had disagreed for years were suddenly forced to listen to one another. Their skills were different, their motives were not always pure, and trust did not arrive quickly. Yet each person held a piece of the answer. When they combined what they knew, the mystery began to take a shape that no one could have discovered alone."),
        ("The cost of knowing", "The closer the group came to the truth, the more they had to leave behind. Old plans no longer made sense. Some relationships grew stronger; others broke under the pressure. The central character began to understand that knowledge was not valuable merely because it was powerful. It mattered because of what people chose to do with it."),
        ("The turning point", "Then came the moment when waiting was no longer possible. A final clue connected the beginning to the end, revealing that the outcome depended on a choice made by ordinary people. There was no perfect option and no guarantee of success. The group had one chance to act together, honestly and without certainty."),
        ("The final journey", "They moved toward the place where the story had quietly been leading them. The landscape seemed to hold its breath. Every sound felt important: a door closing, a distant voice, the rhythm of footsteps. The character remembered the people who had helped along the way and understood that none of them had reached this point alone."),
        ("The choice", "At the centre of the mystery, the truth was simpler and more difficult than anyone expected. The answer could not erase every loss or restore every old certainty. It could only create a possibility. The character looked at the others, considered what they had learned, and made the choice that reflected not fear, but responsibility."),
        ("After the silence", "For a while, nothing happened. Then one small sign suggested that the decision had mattered. People began to speak again. Lights appeared in distant windows. The world did not become perfect, and the past did not disappear, but a future that had seemed impossible was now within reach."),
        ("What remains", "Years later, people would tell different versions of the story. Some would remember the mystery; others would remember the journey or the difficult choice. The central lesson remained: the future is rarely shaped by one spectacular moment alone. It is built from attention, cooperation, sacrifice and the courage to act when the ending is unknown."),
    ]

    # Approximate 10–20 minute narration using offline text. Expand each chapter
    # with title-specific refrains so duration is predictable without an API.
    target_words = int(target_minutes * 145)
    base = " ".join(lead)
    chosen = []
    for name, paragraph in chapters:
        chosen.append((name, paragraph))
    current_words = len((base + " " + " ".join(p for _, p in chosen)).split())
    expansion = [
        f"The meaning of {title} became clearer with every conversation. People remembered details they had once dismissed, and small acts of kindness began to matter more than grand promises.",
        "The group paused often to compare what they knew. They wrote down facts, questioned assumptions and made room for the possibility that their first interpretation was wrong.",
        "Outside, the light changed slowly. The world continued to move, but the people in this story had begun to see it differently. They understood that a meaningful answer required patience.",
        "No one could promise that the next step would be easy. Still, they chose to move forward together, carrying both the lessons of the past and the responsibility of the present.",
    ]
    while current_words < target_words:
        for i, (name, paragraph) in enumerate(chosen):
            extra = expansion[i % len(expansion)]
            chosen[i] = (name, paragraph + " " + extra)
            current_words += len(extra.split())
            if current_words >= target_words:
                break

    result = []
    result.append(("Opening", f"{title}. " + " ".join(lead)))
    result.extend(chosen)
    result.append(("Closing", f"And that is the story of {title}. The ending is not simply a final page. It is an invitation to think about the choices that shape every beginning."))
    return result


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap_text(draw, text, fnt, max_width):
    words = text.split()
    lines, line = [], ""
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


def draw_scene(index, title, chapter, paragraph):
    rng = random.Random(SEED + index * 97)
    palettes = [
        ((9, 16, 38), (48, 66, 112)),
        ((25, 18, 48), (111, 57, 89)),
        ((8, 43, 58), (42, 105, 113)),
        ((46, 28, 26), (142, 83, 55)),
    ]
    top, bottom = palettes[index % len(palettes)]
    img = Image.new("RGB", (WIDTH, HEIGHT))
    pix = img.load()
    for y in range(HEIGHT):
        t = y / HEIGHT
        c = tuple(int(top[k] * (1-t) + bottom[k] * t) for k in range(3))
        for x in range(WIDTH):
            pix[x, y] = c

    d = ImageDraw.Draw(img, "RGBA")
    # Stars / dust
    for _ in range(150):
        x, y = rng.randrange(WIDTH), rng.randrange(HEIGHT)
        r = rng.choice([1, 1, 2, 3])
        d.ellipse((x-r, y-r, x+r, y+r), fill=(230, 235, 255, rng.randrange(45, 150)))

    # Stylised skyline and glowing horizon
    horizon = 485 + rng.randrange(-25, 26)
    d.ellipse((780, 90, 1120, 430), fill=(255, 194, 130, 28))
    d.rectangle((0, horizon, WIDTH, HEIGHT), fill=(7, 10, 23, 230))
    x = 0
    while x < WIDTH:
        w = rng.randrange(45, 115)
        h = rng.randrange(70, 240)
        d.rectangle((x, horizon-h, x+w, horizon), fill=(10, 15, 31, 245))
        for wx in range(x+9, x+w-5, 17):
            for wy in range(horizon-h+15, horizon-10, 24):
                if rng.random() > .55:
                    d.rectangle((wx, wy, wx+5, wy+8), fill=(255, 207, 130, 145))
        x += w + rng.randrange(3, 12)

    # Foreground silhouette
    cx = 640 + rng.randrange(-80, 81)
    d.ellipse((cx-35, horizon-118, cx+35, horizon-48), fill=(3, 5, 15, 255))
    d.polygon([(cx-25, horizon-55), (cx+25, horizon-55),
               (cx+65, HEIGHT), (cx-65, HEIGHT)], fill=(3, 5, 15, 255))

    # Cinematic title panel
    d.rounded_rectangle((64, 48, 1216, 245), radius=26, fill=(2, 6, 18, 155),
                        outline=(255, 255, 255, 45), width=2)
    title_font = font(42, True)
    chapter_font = font(27, True)
    body_font = font(22)
    d.text((100, 78), title[:68], font=title_font, fill=(255, 255, 255, 255))
    d.text((100, 145), chapter.upper(), font=chapter_font, fill=(255, 205, 139, 255))
    lines = wrap_text(d, paragraph, body_font, 1050)
    preview = " ".join(lines[:2])
    d.text((100, 195), preview[:125], font=body_font, fill=(224, 231, 245, 245))
    return img


def srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def make_ambient(path, duration):
    # Quiet original ambient bed synthesized locally; no third-party recording.
    rate = 22050
    frames = int(rate * duration)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        chunk = 8192
        for start in range(0, frames, chunk):
            data = bytearray()
            for n in range(start, min(start + chunk, frames)):
                t = n / rate
                fade = min(1.0, t / 4, max(0.0, (duration - t) / 5))
                sample = (math.sin(2*math.pi*110*t) * 0.012 +
                          math.sin(2*math.pi*164.8*t) * 0.008 +
                          math.sin(2*math.pi*220*t) * 0.004) * fade
                value = int(max(-1, min(1, sample)) * 32767)
                data.extend(value.to_bytes(2, "little", signed=True))
            wav.writeframes(data)


def main():
    title = clean_title(TITLE)
    if not title:
        raise SystemExit("A story title is required.")

    if not shutil_which("ffmpeg") or not shutil_which("espeak-ng"):
        raise SystemExit("ffmpeg and espeak-ng must be installed.")

    chapters = make_story(title, TARGET_MINUTES)
    clips = []
    subtitles = []
    elapsed = 0.0

    for idx, (chapter, paragraph) in enumerate(chapters, start=1):
        print(f"Creating scene {idx}/{len(chapters)}: {chapter}", flush=True)
        text_path = WORK / f"scene_{idx:02}.txt"
        audio_path = WORK / f"scene_{idx:02}.wav"
        image_path = WORK / f"scene_{idx:02}.png"
        clip_path = WORK / f"scene_{idx:02}.mp4"

        text_path.write_text(paragraph, encoding="utf-8")
        run(["espeak-ng", "-v", VOICE, "-s", "145", "-p", "42",
             "-a", "165", "-f", str(text_path), "-w", str(audio_path)])

        with wave.open(str(audio_path), "rb") as w:
            duration = w.getnframes() / float(w.getframerate())

        draw_scene(idx, title, chapter, paragraph).save(image_path)
        frames = max(1, math.ceil(duration * FPS))
        run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-framerate", str(FPS), "-i", str(image_path),
            "-i", str(audio_path),
            "-vf", f"scale={WIDTH}:{HEIGHT},zoompan=z='min(zoom+0.00035,1.08)':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p",
            "-t", f"{duration:.3f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
            "-c:a", "aac", "-b:a", "128k", "-shortest", str(clip_path)
        ])
        clips.append(clip_path)
        subtitles.append((elapsed, elapsed + duration, chapter, paragraph))
        elapsed += duration

    concat_file = WORK / "concat.txt"
    concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    silent_video = WORK / "video.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat_file), "-c", "copy", str(silent_video)])

    srt = OUT / "captions.srt"
    with srt.open("w", encoding="utf-8") as f:
        for number, (start, end, chapter, paragraph) in enumerate(subtitles, start=1):
            # One readable caption block per chapter, timed to the scene.
            f.write(f"{number}\n{srt_time(start)} --> {srt_time(end)}\n")
            f.write(chapter.upper() + "\n")
            f.write(paragraph + "\n\n")

    ambient = WORK / "ambient.wav"
    make_ambient(ambient, elapsed + 2)
    final_video = OUT / "animated_story.mp4"
    run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(silent_video), "-i", str(ambient),
        "-vf", f"subtitles={srt.as_posix()}:force_style='FontName=DejaVu Sans,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=38'",
        "-filter_complex", "[0:a]volume=1.0[narr];[1:a]volume=0.28[bed];[narr][bed]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "0:v", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        "-shortest", str(final_video)
    ])

    (OUT / "story.txt").write_text(
        title + "\n\n" + "\n\n".join(f"{h}\n{p}" for h, p in chapters),
        encoding="utf-8"
    )
    (OUT / "video_info.txt").write_text(
        f"Title: {title}\nDuration: {elapsed/60:.1f} minutes\n"
        f"Resolution: {WIDTH}x{HEIGHT}\nFPS: {FPS}\n"
        "Narration: espeak-ng offline voice\n"
        "Visuals: original procedural illustrations with slow camera movement\n",
        encoding="utf-8"
    )
    print(f"SUCCESS: {final_video} ({elapsed/60:.1f} minutes)", flush=True)


def shutil_which(name):
    import shutil
    return shutil.which(name)


if __name__ == "__main__":
    main()
