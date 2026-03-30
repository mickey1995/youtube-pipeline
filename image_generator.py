import os
import time
import requests
from pathlib import Path
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


def generate_images(prompts: list[str], output_dir: Path) -> list[Path]:
    """
    Generate one image per prompt using DALL-E 3.
    Saves images to output_dir and returns list of file paths.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    image_paths = []

    for i, prompt in enumerate(prompts):
        print(f"  Generating image {i+1}/{len(prompts)}...")

        try:
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1792x1024",   # 16:9 widescreen — perfect for YouTube
                quality="standard", # use "hd" for better quality at higher cost
                n=1,
            )

            image_url = response.data[0].url

            # Download and save the image
            img_data = requests.get(image_url).content
            img_path = output_dir / f"scene_{i+1:02d}.png"
            img_path.write_bytes(img_data)
            image_paths.append(img_path)

            # Respect rate limits
            time.sleep(1)

        except Exception as e:
            print(f"  ⚠ Image {i+1} failed: {e}. Using placeholder.")
            # If one fails, continue with the rest
            image_paths.append(None)

    successful = [p for p in image_paths if p is not None]
    print(f"  ✓ {len(successful)}/{len(prompts)} images generated.")
    return image_paths
