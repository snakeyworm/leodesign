#!/usr/bin/env python3
"""
Test Improved Extraction:
1. HSV color space for better background removal
2. Thick outlines in prompts for object separation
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
print("IMPROVED EXTRACTION TEST")
print("=" * 80)
print("Testing:")
print("  1. HSV color space for magenta removal")
print("  2. Thick outlines to separate objects")
print("")

client = LeonardoClient()
grok = GrokClient()
processor = ImageProcessor()

test_dir = Path("data/improved_extraction_test")
test_dir.mkdir(parents=True, exist_ok=True)

# =============================================================================
# TEST 1: Grok with Thick Outline Prompts
# =============================================================================
print("TEST 1: GROK PROMPT GENERATION (with thick outlines)")
print("=" * 80)

specs = grok.generate_design_specs(
    num_designs=1,
    focus_mode="general",
    style_modifier="",
    recent_topics=[],
    budget_limit=None
)

print(f"✓ Generated {len(specs)} spec")
print(f"\nPrompt preview:")
print(f"  {specs[0]['prompt'][:150]}...")

has_outline = any(keyword in specs[0]['prompt'].lower() for keyword in ['outline', 'border', 'thick', 'bold'])
has_magenta = 'magenta' in specs[0]['prompt'].lower()

print(f"\nValidation:")
print(f"  {'✓' if has_outline else '✗'} Contains outline/border keywords")
print(f"  {'✓' if has_magenta else '✗'} Contains magenta background requirement")

# =============================================================================
# TEST 2: Generation with Thick Outlines
# =============================================================================
print(f"\n{'=' * 80}")
print("TEST 2: GENERATION WITH THICK OUTLINES")
print("=" * 80)

spec = {
    "prompt": "10 cute kawaii kitchen utensils with thick black outline around each object, bold border, solid bright magenta background RGB(255,0,255), objects have blue yellow orange green red brown colors, clean separation, no overlapping, no pink or purple",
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
print(f"  Generation ID: {generation_id}")

results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)
result = results[generation_id]

if result["status"] != "COMPLETE":
    print(f"  ✗ Generation failed: {result['status']}")
    sys.exit(1)

print(f"  ✓ Generation complete")

import requests
image_url = result["generated_images"][0]["url"]
response = requests.get(image_url, timeout=30)

original_path = test_dir / "original.png"
with open(original_path, "wb") as f:
    f.write(response.content)

print(f"  ✓ Downloaded: {len(response.content) / 1024:.1f} KB")

# =============================================================================
# TEST 3: HSV Detection
# =============================================================================
print(f"\n{'=' * 80}")
print("TEST 3: HSV COLOR SPACE DETECTION")
print("=" * 80)

print("\nDetecting objects with HSV color space...")
bboxes = processor.detect_objects_colorkey(str(original_path))
print(f"  ✓ Detected {len(bboxes)} object groups")

print(f"\n  Comparison:")
print(f"    - RGB detection (previous): 2-5 groups")
print(f"    - HSV detection (this test): {len(bboxes)} groups")

# =============================================================================
# TEST 4: HSV Background Removal
# =============================================================================
print(f"\n{'=' * 80}")
print("TEST 4: HSV BACKGROUND REMOVAL")
print("=" * 80)

print("\nExtracting objects with HSV background removal...")
extracted_dir = test_dir / "extracted"
object_paths = processor.extract_objects(str(original_path), extracted_dir, "object")

print(f"  ✓ Extracted {len(object_paths)} objects")

print(f"\n  Object details:")
for idx, path in enumerate(object_paths[:5]):
    info = processor.get_image_info(path)
    print(f"    Object {idx}: {info['width']}×{info['height']}px, {info['mode']}, {info['size_bytes'] / 1024:.1f} KB")

# =============================================================================
# TEST 5: Manual Background Removal Quality Check
# =============================================================================
print(f"\n{'=' * 80}")
print("TEST 5: BACKGROUND REMOVAL QUALITY")
print("=" * 80)

import cv2
import numpy as np

test_obj = cv2.imread(str(object_paths[0]), cv2.IMREAD_UNCHANGED)
if test_obj.shape[2] == 4:
    alpha_channel = test_obj[:, :, 3]

    total_pixels = alpha_channel.size
    transparent_pixels = np.sum(alpha_channel == 0)
    opaque_pixels = np.sum(alpha_channel == 255)
    partial_pixels = total_pixels - transparent_pixels - opaque_pixels

    print(f"\nAlpha channel analysis (first object):")
    print(f"  Total pixels: {total_pixels:,}")
    print(f"  Fully transparent (removed magenta): {transparent_pixels:,} ({transparent_pixels/total_pixels*100:.1f}%)")
    print(f"  Fully opaque (object): {opaque_pixels:,} ({opaque_pixels/total_pixels*100:.1f}%)")
    print(f"  Partial transparency (edges): {partial_pixels:,} ({partial_pixels/total_pixels*100:.1f}%)")

    if transparent_pixels > total_pixels * 0.3:
        print(f"\n  ✓ Good background removal (>30% transparent)")
    else:
        print(f"\n  ⚠️  Poor background removal (<30% transparent)")
else:
    print(f"  ✗ No alpha channel found")

# =============================================================================
# SUMMARY
# =============================================================================
print(f"\n{'=' * 80}")
print("SUMMARY")
print("=" * 80)

print(f"\nImprovements:")
print(f"  1. HSV color space - handles lighting variations")
print(f"  2. Hue range 140-165 - targets magenta regardless of brightness")
print(f"  3. Thick outlines in prompt - creates visual separation")
print(f"  4. Dilate mask - eats into edges for cleaner removal")

print(f"\nResults:")
print(f"  Object groups detected: {len(bboxes)}")
print(f"  Objects extracted: {len(object_paths)}")

print(f"\nOutput:")
print(f"  Original: {original_path}")
print(f"  Extracted: {extracted_dir}/")

print(f"\nNext: Review {extracted_dir}/ to verify:")
print(f"  1. Magenta background cleanly removed")
print(f"  2. No magenta artifacts around edges")
print(f"  3. Thick outlines visible on objects")
print(f"  4. Better object separation")
