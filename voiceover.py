import os
from pathlib import Path
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Available voices: alloy, echo, fable, onyx, nova, shimmer
# Best for cinematic drama: onyx (deep, serious) or fable (storytelling warmth)
VOICE = "onyx"


def generate_voiceover(script: str, output_path: Path) -> Path:
    """
    Convert script to speech using OpenAI TTS.
    Returns path to the generated audio file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"  Generating voiceover ({len(script)} chars)...")

    # OpenAI TTS has a 4096 token limit per request
    # For longer scripts, we chunk and concatenate
    chunks = chunk_text(script, max_chars=4000)

    if len(chunks) == 1:
        audio_data = _tts_request(chunks[0])
        output_path.write_bytes(audio_data)
    else:
        # Generate chunks and concatenate raw audio bytes
        all_audio = b""
        for i, chunk in enumerate(chunks):
            print(f"  TTS chunk {i+1}/{len(chunks)}...")
            all_audio += _tts_request(chunk)
        output_path.write_bytes(all_audio)

    print(f"  ✓ Voiceover saved: {output_path}")
    return output_path


def _tts_request(text: str) -> bytes:
    """Make a single TTS API request and return raw audio bytes."""
    response = client.audio.speech.create(
        model="tts-1",          # tts-1-hd for higher quality
        voice=VOICE,
        input=text,
        response_format="mp3",
        speed=0.95,             # Slightly slower = more dramatic
    )
    return response.content


def chunk_text(text: str, max_chars: int = 4000) -> list[str]:
    """Split text into chunks at sentence boundaries."""
    if len(text) <= max_chars:
        return [text]

    chunks = []
    current = ""
    for sentence in text.replace(".", ".|").replace("!", "!|").replace("?", "?|").split("|"):
        if len(current) + len(sentence) > max_chars:
            if current:
                chunks.append(current.strip())
            current = sentence
        else:
            current += sentence

    if current.strip():
        chunks.append(current.strip())

    return chunks
