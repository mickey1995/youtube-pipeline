"""
AUTONOMOUS YOUTUBE PIPELINE
"I Was There" — cinematic first-person history channel

Run this daily via cron:
    0 6 * * * cd /path/to/pipeline && python run_pipeline.py >> logs/pipeline.log 2>&1
"""

import os
import json
import shutil
from datetime import datetime
from pathlib import Path

from script_generator import pick_event, generate_script, generate_image_prompts, generate_title_and_description
from image_generator import generate_images
from voiceover import generate_voiceover
from video_assembler import assemble_video
from youtube_uploader import upload_video

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
WORK_DIR = BASE_DIR / "output" / datetime.now().strftime("%Y-%m-%d")
KEEP_FILES = False  # Set True to keep intermediate files after upload


def run():
    print(f"\n{'='*60}")
    print(f"  PIPELINE START — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    WORK_DIR.mkdir(parents=True, exist_ok=True)

    # ── Step 1: Pick an event and generate the script ──────────────
    print("[1/6] Generating script...")
    event = pick_event()
    print(f"  Event: {event['person']} | {event['event']} | {event['year']}")

    script = generate_script(event)
    (WORK_DIR / "script.txt").write_text(script)
    print(f"  Script: {len(script)} chars\n")

    # ── Step 2: Generate image prompts ─────────────────────────────
    print("[2/6] Generating image prompts...")
    image_prompts = generate_image_prompts(script)
    (WORK_DIR / "image_prompts.json").write_text(json.dumps(image_prompts, indent=2))
    print(f"  {len(image_prompts)} prompts generated\n")

    # ── Step 3: Generate images ────────────────────────────────────
    print("[3/6] Generating images...")
    image_paths = generate_images(image_prompts, WORK_DIR / "images")
    print()

    # ── Step 4: Generate voiceover ────────────────────────────────
    print("[4/6] Generating voiceover...")
    audio_path = generate_voiceover(script, WORK_DIR / "voiceover.mp3")
    print()

    # ── Step 5: Assemble video ────────────────────────────────────
    print("[5/6] Assembling video...")
    video_path = assemble_video(
        image_paths=image_paths,
        audio_path=audio_path,
        output_path=WORK_DIR / "final_video.mp4",
        title=event['event'],
    )
    print()

    # ── Step 6: Generate metadata and upload ─────────────────────
    print("[6/6] Uploading to YouTube...")
    metadata = generate_title_and_description(event, script)
    (WORK_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2))

    video_id = upload_video(
        video_path=video_path,
        title=metadata["title"],
        description=metadata["description"],
        tags=metadata["tags"],
    )

    # ── Done ──────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print(f"  DONE — https://youtube.com/watch?v={video_id}")
    print(f"  Title: {metadata['title']}")
    print(f"{'='*60}\n")

    # Clean up work files to save disk space
    if not KEEP_FILES:
        shutil.rmtree(WORK_DIR)
        print("  Work files cleaned up.")


if __name__ == "__main__":
    run()
