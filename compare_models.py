#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, 'app')
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from pathlib import Path
from config import IMAGES_DIR
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

print("\n" + "="*70)
print("PHOENIX vs KINO XL - QUALITY COMPARISON TEST")
print("="*70)
print("\nGenerating SAME design with both models:")
print("  1. Phoenix (no transparency)")
print("  2. Kino XL (with transparency)")
print("\nPrompt: Kawaii coffee cup character for merchandise")
print("\nCost: ~30 credits total")
print("\nPress Enter to continue...")

try:
    input()
except KeyboardInterrupt:
    print("\n\nCancelled")
    sys.exit(0)

client = LeonardoClient()

test_prompt = "cute kawaii coffee cup character with happy smiling face, perfect for t-shirt merchandise, detailed illustration with warm colors, professional quality"

specs = [
    {
        "name": "Phoenix",
        "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
        "prompt": test_prompt,
        "width": 1024,
        "height": 1024,
        "num_images": 1,
        "alchemy": True
    },
    {
        "name": "Kino_XL",
        "modelId": "aa77f04e-3eec-4034-9c07-d0f619684628",
        "prompt": test_prompt,
        "width": 1024,
        "height": 1024,
        "num_images": 1,
        "alchemy": True,
        "transparency": "foreground_only"
    }
]

results = []

for spec in specs:
    print(f"\n[{spec['name']}] Submitting...")

    try:
        generation_id = client.create_generation(spec)
        print(f"  ID: {generation_id}")

        print(f"  Polling...")
        result = client.wait_for_generation(generation_id, poll_interval=2.0)

        if result.get("status") == "COMPLETE":
            images = result.get("generated_images", [])
            if images:
                image_url = images[0].get("url")
                filename = f"compare_{spec['name'].lower()}.png"
                filepath = IMAGES_DIR / filename

                client.download_image(image_url, str(filepath))
                file_size = filepath.stat().st_size

                print(f"  ✓ Downloaded: {filename}")
                print(f"    Size: {file_size/1024:.1f} KB")
                print(f"    URL: {image_url}")

                results.append({
                    "model": spec['name'],
                    "filepath": str(filepath),
                    "url": image_url,
                    "size_kb": file_size/1024
                })
        else:
            print(f"  ✗ Failed: {result.get('status')}")

    except Exception as e:
        print(f"  ✗ Error: {e}")

print("\n" + "="*70)
print("COMPARISON RESULTS")
print("="*70)

for r in results:
    print(f"\n{r['model']}:")
    print(f"  File: {r['filepath']}")
    print(f"  Size: {r['size_kb']:.1f} KB")

print("\n" + "="*70)
print("View images to compare:")
for r in results:
    print(f"  open {r['filepath']}")
print("="*70 + "\n")
