#!/usr/bin/env python3
import sys
import os
import time

sys.path.insert(0, 'app')
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from pathlib import Path
from config import IMAGES_DIR
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')

client = LeonardoClient()

# Test prompts
prompts = {
    "single_design": {
        "name": "Coffee Shop Logo",
        "prompt": "cute coffee shop logo with steaming coffee mug, vintage retro style, warm brown and cream colors, simple and clean design for t-shirt merchandise",
        "folder": "single_design"
    },
    "multi_object": {
        "name": "Kawaii Office Supplies",
        "prompt": "6 cute kawaii office supply characters with happy faces on transparent background: smiling pen, pencil, eraser, scissors, stapler, paper clip. Each character isolated, well-spaced, no overlap",
        "folder": "multi_object"
    }
}

# Models to test
models = [
    {
        "name": "Phoenix",
        "id": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
        "alchemy": True,
        "transparency": False  # Phoenix doesn't support it
    },
    {
        "name": "Kino_XL",
        "id": "aa77f04e-3eec-4034-9c07-d0f619684628",
        "alchemy": True,
        "transparency": True
    },
    {
        "name": "Lightning_XL",
        "id": "b24e16ff-06e3-43eb-8d33-4416c2d75876",
        "alchemy": True,
        "transparency": True
    },
    {
        "name": "Vision_XL",
        "id": "5c232a9e-9061-4777-980a-ddc8e65647c6",
        "alchemy": True,
        "transparency": True
    },
    {
        "name": "Anime_XL",
        "id": "e71a1c2f-4f80-4800-934f-2c68979d8cc8",
        "alchemy": True,
        "transparency": True
    },
    {
        "name": "AlbedoBase_XL",
        "id": "2067ae52-33fd-4a82-bb92-c2c55e7d2786",
        "alchemy": True,
        "transparency": True
    }
]

print("\n" + "="*80)
print("MODEL COMPARISON PALETTE GENERATOR")
print("="*80)
print(f"\nGenerating {len(prompts)} prompts across {len(models)} models")
print(f"Total: {len(prompts) * len(models)} images")
print(f"Estimated cost: ~{len(prompts) * len(models) * 15} credits")
print(f"Estimated time: ~{len(prompts) * len(models) * 1.5} minutes")
print("\nPrompts:")
for key, prompt_info in prompts.items():
    print(f"  - {prompt_info['name']}")
print("\nModels:")
for model in models:
    print(f"  - {model['name']}")
print("\nPress Enter to continue or Ctrl+C to cancel...")

try:
    input()
except KeyboardInterrupt:
    print("\n\nCancelled")
    sys.exit(0)

results = {}

for prompt_key, prompt_info in prompts.items():
    print(f"\n{'='*80}")
    print(f"PROMPT: {prompt_info['name']}")
    print(f"{'='*80}")

    results[prompt_key] = {}

    for model in models:
        print(f"\n[{model['name']}] Generating...")

        spec = {
            "modelId": model["id"],
            "prompt": prompt_info["prompt"],
            "width": 1024,
            "height": 1024,
            "num_images": 1,
            "alchemy": model["alchemy"]
        }

        # Add transparency for models that support it and for multi-object prompt
        if model["transparency"] and prompt_key == "multi_object":
            spec["transparency"] = "foreground_only"

        try:
            generation_id = client.create_generation(spec)
            print(f"  Submitted: {generation_id}")

            print(f"  Polling...")
            result = client.wait_for_generation(generation_id, poll_interval=2.0)

            if result.get("status") == "COMPLETE":
                images = result.get("generated_images", [])
                if images:
                    image_url = images[0].get("url")

                    # Save to organized folder
                    folder = Path("data/model_comparison") / prompt_info["folder"]
                    folder.mkdir(parents=True, exist_ok=True)

                    filename = f"{model['name']}.png"
                    filepath = folder / filename

                    client.download_image(image_url, str(filepath))
                    file_size = filepath.stat().st_size

                    print(f"  ✓ Saved: {filepath}")
                    print(f"    Size: {file_size/1024:.1f} KB")

                    results[prompt_key][model['name']] = {
                        "filepath": str(filepath),
                        "url": image_url,
                        "size_kb": file_size/1024
                    }
                else:
                    print(f"  ✗ No images returned")
            else:
                print(f"  ✗ Generation failed: {result.get('status')}")

        except Exception as e:
            print(f"  ✗ Error: {e}")

        # Small delay between requests to be nice to API
        time.sleep(2)

print("\n" + "="*80)
print("COMPARISON COMPLETE")
print("="*80)

for prompt_key, prompt_info in prompts.items():
    print(f"\n{prompt_info['name']}:")
    print(f"  Folder: data/model_comparison/{prompt_info['folder']}/")

    if prompt_key in results:
        for model_name, data in results[prompt_key].items():
            print(f"    {model_name}: {data['size_kb']:.1f} KB")

print("\n" + "="*80)
print("VIEW COMPARISONS")
print("="*80)

for prompt_key, prompt_info in prompts.items():
    print(f"\n{prompt_info['name']}:")
    folder = Path("data/model_comparison") / prompt_info["folder"]
    for filepath in sorted(folder.glob("*.png")):
        print(f"  open {filepath}")

print("\n" + "="*80)
