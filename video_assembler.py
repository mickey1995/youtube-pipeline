import os
import subprocess
from pathlib import Path


def assemble_video(
    image_paths: list[Path],
    audio_path: Path,
    output_path: Path,
    title: str = "",
) -> Path:
    """
    Assemble images + audio into a video using FFmpeg.
    - Ken Burns (slow zoom/pan) effect on each image
    - Images are evenly distributed across the audio duration
    - Crossfade transitions between images
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Filter out any failed images
    valid_images = [p for p in image_paths if p and p.exists()]
    if not valid_images:
        raise ValueError("No valid images to assemble.")

    # Get audio duration
    audio_duration = get_audio_duration(audio_path)
    print(f"  Audio duration: {audio_duration:.1f}s")

    seconds_per_image = audio_duration / len(valid_images)
    print(f"  {len(valid_images)} images @ {seconds_per_image:.1f}s each")

    # Build FFmpeg filter graph with Ken Burns effect + crossfades
    filter_parts = []
    input_args = []

    for i, img_path in enumerate(valid_images):
        input_args += ["-loop", "1", "-t", str(seconds_per_image + 1), "-i", str(img_path)]

        # Ken Burns: alternate between zoom-in and slow pan
        zoom_filter = _ken_burns_filter(i, seconds_per_image)
        filter_parts.append(f"[{i}:v]{zoom_filter}[v{i}]")

    # Crossfade transition between clips
    xfade_duration = 0.8
    concat_parts = []

    if len(valid_images) == 1:
        filter_parts.append(f"[v0]copy[vout]")
    else:
        prev = "v0"
        for i in range(1, len(valid_images)):
            offset = (seconds_per_image * i) - xfade_duration
            out = f"vx{i}" if i < len(valid_images) - 1 else "vout"
            filter_parts.append(
                f"[{prev}][v{i}]xfade=transition=fade:duration={xfade_duration}:offset={offset:.2f}[{out}]"
            )
            prev = out

    filter_complex = "; ".join(filter_parts)

    # Add audio input last
    audio_input_index = len(valid_images)

    cmd = (
        ["ffmpeg", "-y"]
        + input_args
        + ["-i", str(audio_path)]
        + [
            "-filter_complex", filter_complex,
            "-map", "[vout]",
            "-map", f"{audio_input_index}:a",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-pix_fmt", "yuv420p",
            "-r", "30",
            str(output_path),
        ]
    )

    print("  Running FFmpeg...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("FFmpeg error:")
        print(result.stderr[-2000:])  # Last 2000 chars of stderr
        raise RuntimeError("FFmpeg failed")

    print(f"  ✓ Video saved: {output_path}")
    return output_path


def _ken_burns_filter(index: int, duration: float) -> str:
    """
    Return a zoompan filter string for a Ken Burns effect.
    Alternates between zoom-in and subtle pan to add variety.
    """
    fps = 30
    frames = int(duration * fps)

    # Alternate between zoom in and pan right
    if index % 2 == 0:
        # Slow zoom in from center
        return (
            f"zoompan=z='min(zoom+0.0008,1.3)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":d={frames}:s=1792x1024:fps={fps},setpts=PTS-STARTPTS,format=yuv420p"
        )
    else:
        # Slow pan left to right
        return (
            f"zoompan=z='1.2':x='iw/2-(iw/zoom/2)+(iw*0.05*on/{frames})':y='ih/2-(ih/zoom/2)'"
            f":d={frames}:s=1792x1024:fps={fps},setpts=PTS-STARTPTS,format=yuv420p"
        )


def get_audio_duration(audio_path: Path) -> float:
    """Get duration of audio file in seconds using FFprobe."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())
