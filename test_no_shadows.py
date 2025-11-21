#!/usr/bin/env python3
"""
Test No Shadows Approach for Cutouts
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from grok_client import GrokClient
from image_processor import ImageProcessor

print("=" * 80)
print("NO SHADOWS CUTOUT TEST")
print("=" * 80)

client = LeonardoClient()
grok = GrokClient()
processor = ImageProcessor()

test_dir = Path("data/no_shadows_test")
test_dir.mkdir(parents=True, exist_ok=True)

# Test Grok prompt generation
print("\nTEST 1: Grok Prompt Generation (no shadows)")
print("=" * 80)

specs = grok.generate_design_specs(
    num_designs=1,
    focus_mode="niche",
    style_modifier="",
    recent_topics=[],
    budget_limit=None
)

print(f"✓ Generated spec")
print(f"\nPrompt: {specs[0]['prompt'][:200]}...")

has_no_shadows = 'no shadow' in specs[0]['prompt'].lower()
has_flat_lighting = 'flat' in specs[0]['prompt'].lower()

print(f"\nValidation:")
print(f"  {'✓' if has_no_shadows else '✗'} Contains 'no shadow' keywords")
print(f"  {'✓' if has_flat_lighting else '✗'} Contains 'flat lighting' keywords")

# Test generation
print(f"\n{'=' * 80}")
print("TEST 2: Generation with No Shadows")
print("=" * 80)

spec = {
    "prompt": "10 cute kawaii kitchen utensils with flat top-down lighting, no shadows, studio lighting, no cast shadows, solid bright magenta background RGB(255,0,255), objects have blue yellow orange green red brown colors, clean separation, no overlapping, no pink or purple",
    "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "presetStyle": "NONE",
    "guidance_scale": 7,
    "contrast": 3.5
}

print("\nGenerating...")
generation_id = client.create_generation(spec)

results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)
result = results[generation_id]

if result["status"] == "COMPLETE":
    print(f"✓ Generation complete")

    import requests
    image_url = result["generated_images"][0]["url"]
    response = requests.get(image_url, timeout=30)

    original_path = test_dir / "original.png"
    with open(original_path, "wb") as f:
        f.write(response.content)

    print(f"✓ Downloaded: {len(response.content) / 1024:.1f} KB")

    print(f"\nDetecting objects...")
    bboxes = processor.detect_objects_colorkey(str(original_path))
    print(f"✓ Detected {len(bboxes)} objects")

    print(f"\nExtracting objects...")
    extracted_dir = test_dir / "extracted"
    object_paths = processor.extract_objects(str(original_path), extracted_dir, "object")

    print(f"✓ Extracted {len(object_paths)} objects")

    print(f"\nObject details:")
    for idx, path in enumerate(object_paths[:5]):
        info = processor.get_image_info(path)
        print(f"  Object {idx}: {info['width']}×{info['height']}px, {info['size_bytes'] / 1024:.1f} KB")

    print(f"\n{'=' * 80}")
    print("RESULTS")
    print("=" * 80)

    print(f"\nObjects extracted: {len(object_paths)}")
    print(f"\nComparison:")
    print(f"  Thick outlines (previous): 13 objects")
    print(f"  No shadows (this test): {len(object_paths)} objects")

    print(f"\nOutputs:")
    print(f"  Original: {original_path}")
    print(f"  Extracted: {extracted_dir}/")

else:
    print(f"✗ Failed: {result['status']}")
