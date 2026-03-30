import os
import json
import random
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# ─────────────────────────────────────────────
# HISTORICAL EVENTS POOL
# Add as many as you want — the pipeline picks one per day
# ─────────────────────────────────────────────
EVENTS = [
    {"person": "Spartan soldier", "event": "Battle of Thermopylae", "year": "480 BC", "location": "the Hot Gates, Greece"},
    {"person": "Roman legionary", "event": "Battle of Cannae", "year": "216 BC", "location": "southern Italy"},
    {"person": "English longbowman", "event": "Battle of Agincourt", "year": "1415", "location": "northern France"},
    {"person": "Japanese kamikaze pilot", "event": "Battle of Okinawa", "year": "1945", "location": "Okinawa, Japan"},
    {"person": "British soldier", "event": "first day of the Battle of the Somme", "year": "1916", "location": "northern France"},
    {"person": "Titanic passenger", "event": "sinking of the Titanic", "year": "1912", "location": "the North Atlantic"},
    {"person": "Viking raider", "event": "raid on Lindisfarne", "year": "793 AD", "location": "the coast of Northumbria"},
    {"person": "Aztec warrior", "event": "fall of Tenochtitlan", "year": "1521", "location": "the Aztec capital"},
    {"person": "Confederate soldier", "event": "Pickett's Charge at Gettysburg", "year": "1863", "location": "Pennsylvania"},
    {"person": "Mongol warrior", "event": "siege of Baghdad", "year": "1258", "location": "the Abbasid capital"},
    {"person": "Greek hoplite", "event": "Battle of Marathon", "year": "490 BC", "location": "the plains of Marathon"},
    {"person": "French soldier", "event": "Battle of Waterloo", "year": "1815", "location": "Belgium"},
    {"person": "Pompeii citizen", "event": "eruption of Mount Vesuvius", "year": "79 AD", "location": "Pompeii"},
    {"person": "Samurai", "event": "Battle of Sekigahara", "year": "1600", "location": "Japan"},
    {"person": "Union soldier", "event": "Battle of Antietam", "year": "1862", "location": "Maryland"},
    {"person": "German soldier", "event": "Battle of Stalingrad", "year": "1942", "location": "Stalingrad, USSR"},
    {"person": "Carthaginian sailor", "event": "Battle of Ecnomus", "year": "256 BC", "location": "the Mediterranean Sea"},
    {"person": "Ottoman janissary", "event": "fall of Constantinople", "year": "1453", "location": "Constantinople"},
    {"person": "Persian immortal soldier", "event": "Battle of Thermopylae", "year": "480 BC", "location": "the Hot Gates, Greece"},
    {"person": "Native American warrior", "event": "Battle of Little Bighorn", "year": "1876", "location": "Montana"},
]

# ─────────────────────────────────────────────
# SYSTEM PROMPT — The voice and style of the channel
# ─────────────────────────────────────────────
SYSTEM_PROMPT = """You are a master historical storyteller. Your job is to write immersive,
cinematic first-person narratives from the perspective of someone living through one of the
most intense days in human history.

Rules:
- Always write in FIRST PERSON, present tense. The reader IS this person.
- Open with the senses: what do they smell, hear, feel the moment they wake up.
- Never lecture. Never say "historians believe" or "it is known that."
- Use period-appropriate details — what they eat, how they speak to comrades, what their equipment feels like.
- Build tension slowly. The horror or intensity should creep in, not be announced.
- End on a raw, human note — fear, resolve, acceptance, or silence.
- Length: aim for a tight 900-1100 words. Every sentence earns its place.
- No headers, no sections. Just pure narrative prose."""

# ─────────────────────────────────────────────
# IMAGE PROMPT SYSTEM — Breaks script into visual scenes
# ─────────────────────────────────────────────
IMAGE_SYSTEM_PROMPT = """You are a visual director for a cinematic historical YouTube channel.
Given a narrated script, extract 8-12 key visual moments and write a detailed image generation
prompt for each one.

Each prompt must:
- Be self-contained and richly descriptive (lighting, mood, composition, style)
- Specify: "cinematic still, photorealistic, dramatic lighting, [era]-accurate details"
- Avoid any text or writing in the image
- Focus on one clear visual moment per prompt

Return ONLY a valid JSON array of strings. No explanation. No numbering. Just the array."""


def pick_event() -> dict:
    """Pick a random event from the pool."""
    return random.choice(EVENTS)


def generate_script(event: dict) -> str:
    """Generate a first-person cinematic script for the given event."""
    user_prompt = f"""Write a first-person narrative from the perspective of a {event['person']}
during the {event['event']} in {event['year']}, in {event['location']}.

This is the most intense day of their life. Make us feel it."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.85,
        max_tokens=1500,
    )

    return response.choices[0].message.content


def generate_image_prompts(script: str) -> list[str]:
    """Break the script into a list of image generation prompts."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": IMAGE_SYSTEM_PROMPT},
            {"role": "user", "content": f"Script:\n\n{script}"}
        ],
        temperature=0.7,
        max_tokens=1500,
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw)


def generate_title_and_description(event: dict, script: str) -> dict:
    """Generate a YouTube title, description, and tags."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You write YouTube metadata for a cinematic history channel. Be compelling, not clickbait. Return valid JSON only."
            },
            {
                "role": "user",
                "content": f"""Given this event and script, generate YouTube metadata.

Event: {event['person']} at the {event['event']} ({event['year']})

Script excerpt: {script[:300]}...

Return JSON with keys: "title" (max 70 chars), "description" (150-200 words, engaging, ends with subscribe CTA), "tags" (list of 10-15 strings)"""
            }
        ],
        temperature=0.7,
        max_tokens=600,
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw)


# ─────────────────────────────────────────────
# MAIN — Run standalone to test
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("Picking event...")
    event = pick_event()
    print(f"→ {event['person']} | {event['event']} | {event['year']}\n")

    print("Generating script...")
    script = generate_script(event)
    print("\n--- SCRIPT ---")
    print(script)

    print("\n\nGenerating image prompts...")
    prompts = generate_image_prompts(script)
    print(f"\n--- {len(prompts)} IMAGE PROMPTS ---")
    for i, p in enumerate(prompts, 1):
        print(f"\n[{i}] {p}")

    print("\n\nGenerating YouTube metadata...")
    metadata = generate_title_and_description(event, script)
    print(f"\nTitle: {metadata['title']}")
    print(f"Description: {metadata['description']}")
    print(f"Tags: {', '.join(metadata['tags'])}")
