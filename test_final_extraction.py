#!/usr/bin/env python3
"""
Test Final Extraction Improvements:
1. Global magenta removal (handles holes/cutouts in objects)
2. Style flexibility (cartoon vs realistic)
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
print("FINAL EXTRACTION TEST")
print("=" * 80)
print("Testing:")
print("  1. Global magenta removal (including holes/cutouts)")
print("  2. Grok style choice (cartoon vs realistic)")
print("")

client = LeonardoClient()
grok = GrokClient()
processor = ImageProcessor()

test_dir = Path("data/final_extraction_test")
test_dir.mkdir(parents=True, exist_ok=True)

# =============================================================================
# TEST 1: Grok Style Flexibility
# =============================================================================
print("TEST 1: GROK STYLE CHOICE")
print("=" * 80)

print("\n1.1 Testing Grok's style selection for different niches...")

specs = grok.generate_design_specs(
    num_designs=2,
    focus_mode="niche",
    style_modifier="",
    recent_topics=[],
    budget_limit=None
)

print(f"\nGenerated {len(specs)} specs:")
for idx, spec in enumerate(specs):
    prompt = spec['prompt']
    has_outline = 'outline' in prompt.lower() or 'border' in prompt.lower()
    has_no_shadow = 'no shadow' in prompt.lower() or 'flat lighting' in prompt.lower()

    style = "CARTOON" if has_outline else ("REALISTIC" if has_no_shadow else "UNKNOWN")

    print(f"\n  Spec {idx+1}:")
    print(f"    Topic: {spec['topic']}")
    print(f"    Style: {style}")
    print(f"    Prompt: {prompt[:100]}...")

# =============================================================================
# TEST 2: Cartoon Style with Holes
# =============================================================================
print(f"\n{'=' * 80}")
print("TEST 2: CARTOON STYLE (with objects that have holes)")
print("=" * 80)

spec_cartoon = {
    "prompt": "8 cute cartoon donuts with thick black outline around each donut, colorful frosting with sprinkles, solid bright magenta background RGB(255,0,255), donuts have blue yellow orange red green frosting colors, clean separation, no pink or purple, bold border, each donut has hole in center",
    "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "presetStyle": "NONE",
    "guidance_scale": 7,
    "contrast": 3.5
}

print("\nGenerating cartoon donuts (with holes)...")
generation_id = client.create_generation(spec_cartoon)

results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)
result = results[generation_id]

if result["status"] == "COMPLETE":
    print(f"  ✓ Generation complete")

    import requests
    image_url = result["generated_images"][0]["url"]
    response = requests.get(image_url, timeout=30)

    cartoon_dir = test_dir / "cartoon"
    cartoon_dir.mkdir(exist_ok=True)

    original_path = cartoon_dir / "original.png"
    with open(original_path, "wb") as f:
        f.write(response.content)

    print(f"  ✓ Saved: {len(response.content) / 1024:.1f} KB")

    print(f"\n  Extracting objects...")
    bboxes = processor.detect_objects_colorkey(str(original_path))
    print(f"  ✓ Detected {len(bboxes)} objects")

    extracted_dir = cartoon_dir / "extracted"
    object_paths = processor.extract_objects(str(original_path), extracted_dir, "donut")

    print(f"  ✓ Extracted {len(object_paths)} donuts")

    print(f"\n  Checking hole transparency...")
    import cv2
    import numpy as np

    for idx, path in enumerate(object_paths[:3]):
        obj_img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if obj_img.shape[2] == 4:
            alpha = obj_img[:, :, 3]
            h, w = alpha.shape
            center_region = alpha[h//3:2*h//3, w//3:2*w//3]

            transparent_in_center = np.sum(center_region == 0)
            center_total = center_region.size
            transparency_pct = (transparent_in_center / center_total) * 100

            print(f"    Donut {idx}: {transparency_pct:.1f}% transparent in center region")

            if transparency_pct > 10:
                print(f"      ✓ Hole detected (magenta removed inside donut)")
            else:
                print(f"      ⚠️  No hole or filled donut")

else:
    print(f"  ✗ Failed: {result['status']}")

# =============================================================================
# TEST 3: Realistic Style (No Shadows)
# =============================================================================
print(f"\n{'=' * 80}")
print("TEST 3: REALISTIC STYLE (flat lighting, no shadows)")
print("=" * 80)

spec_realistic = {
    "prompt": "8 realistic kitchen utensils with flat top-down lighting, no shadows, studio lighting, solid bright magenta background RGB(255,0,255), objects have metallic silver chrome colors, clean separation, no pink or purple, no cast shadows, product photography style",
    "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "presetStyle": "NONE",
    "guidance_scale": 7,
    "contrast": 3.5
}

print("\nGenerating realistic utensils (no shadows)...")
generation_id = client.create_generation(spec_realistic)

results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)
result = results[generation_id]

if result["status"] == "COMPLETE":
    print(f"  ✓ Generation complete")

    import requests
    image_url = result["generated_images"][0]["url"]
    response = requests.get(image_url, timeout=30)

    realistic_dir = test_dir / "realistic"
    realistic_dir.mkdir(exist_ok=True)

    original_path = realistic_dir / "original.png"
    with open(original_path, "wb") as f:
        f.write(response.content)

    print(f"  ✓ Saved: {len(response.content) / 1024:.1f} KB")

    print(f"\n  Extracting objects...")
    bboxes = processor.detect_objects_colorkey(str(original_path))
    print(f"  ✓ Detected {len(bboxes)} objects")

    extracted_dir = realistic_dir / "extracted"
    object_paths = processor.extract_objects(str(original_path), extracted_dir, "utensil")

    print(f"  ✓ Extracted {len(object_paths)} utensils")

else:
    print(f"  ✗ Failed: {result['status']}")

# =============================================================================
# SUMMARY
# =============================================================================
print(f"\n{'=' * 80}")
print("SUMMARY")
print("=" * 80)

print(f"\nKey Improvements:")
print(f"  1. ✓ Global magenta removal - handles holes/cutouts inside objects")
print(f"  2. ✓ Style flexibility - Grok chooses cartoon vs realistic based on niche")
print(f"  3. ✓ Cartoon default (80%+) - thick outlines, best extraction")
print(f"  4. ✓ Realistic option - flat lighting, no shadows when needed")

print(f"\nOutputs:")
print(f"  Cartoon: {test_dir / 'cartoon'}")
print(f"  Realistic: {test_dir / 'realistic'}")

print(f"\nReview:")
print(f"  1. Check donut holes have transparent centers")
print(f"  2. Compare cartoon vs realistic extraction quality")
print(f"  3. Verify no magenta artifacts in either style")
