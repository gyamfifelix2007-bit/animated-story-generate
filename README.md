# Animated Story Generator (Free / GitHub Actions)

Enter a title in GitHub Actions. The workflow writes a long-form story locally,
creates offline narration, draws original illustrated scenes, adds slow camera
movement, captions and a locally synthesised ambient soundtrack, then exports MP4.

## What it does

- No paid API keys or subscriptions.
- Story text is created by an offline template-based narrative engine.
- Narration uses `espeak-ng` (offline; synthetic voice).
- Scene art is generated locally with Pillow (not AI-generated images).
- FFmpeg renders animated camera movement and combines audio/video.
- Captions, full story text and video metadata are included in the artifact.

## Run it

1. Create a new GitHub repository and upload all files from this project.
2. Open the repository's **Actions** tab.
3. Select **Generate animated story video**.
4. Click **Run workflow**.
5. Enter a story title, choose 10–20 minutes, and choose a voice.
6. Wait for the workflow to finish.
7. Open the completed run and download the artifact named `animated-story-N`.

The downloaded ZIP contains `animated_story.mp4`, `captions.srt`, `story.txt`
and `video_info.txt`.

## Important limitations

This version is fully automatic and does not require paid services, but it is
not a generative-AI film studio. The story is assembled and expanded using
offline narrative templates; the visuals are original procedural illustrations,
not AI-created character animation. The voice is synthetic and may sound
robotic. It needs no API key and works without sending your title to an external
AI service.

The selected duration is a target. Actual duration depends on narration speed
and text-to-speech output. GitHub-hosted runner minutes, artifact storage and
retention are subject to GitHub's current plan limits. Large 20-minute renders
may take a while.

## Run locally (Ubuntu)

Install system dependencies:

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg espeak-ng
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
STORY_TITLE="The Last 10 Minutes Before Humanity Disappears" TARGET_MINUTES=10 python src/generate.py
```

Output files are written to `output/`.

## Repository structure

```text
animated-story-generator/
├── .github/
│   └── workflows/
│       └── generate-video.yml
├── src/
│   └── generate.py
├── requirements.txt
└── README.md
```

## Rights and publishing

The generated illustrations and ambient audio are created by the code. Check
the licence and terms of any voice or other assets you add later. Review the
story and output before publishing.
