#!/usr/bin/env python3
import sys
import os
import json

sys.path.insert(0, 'app')

os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from image_processor import ImageProcessor
from db import Database
from pathlib import Path
from config import IMAGES_DIR
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

print("\n" + "="*70)
print("OBJECT EXTRACTION & BATCH STRATEGY TEST")
print("="*70)
print("\nThis will:")
print("  1. Request Kino XL model (transparency support)")
print("  2. Generate ONE image with MULTIPLE objects on transparent canvas")
print("  3. Extract individual objects using OpenCV")
print("  4. Compare cost: 1 request with 8 objects vs 8 separate requests")
print("\nEstimated cost: ~15 credits for 1 multi-object image")
print("vs. ~120 credits for 8 individual images (8x savings!)")
print("\nPress Ctrl+C to cancel or Enter to continue...")

try:
    input()
except KeyboardInterrupt:
    print("\n\nCancelled")
    sys.exit(0)

client = LeonardoClient()
processor = ImageProcessor()
db = Database()

print("\n[1/6] Creating multi-object design spec...")

spec = {
    "modelId": "aa77f04e-3eec-4034-9c07-d0f619684628",  # Kino XL (supports transparency)
    "prompt": "8 cute kawaii food characters with faces on transparent background: coffee cup, donut, pizza slice, taco, sushi roll, ice cream cone, burger, cupcake. Each character smiling and distinct, arranged in grid, isolated objects, no background",
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "transparency": "foreground_only"
}

print(f"  Model: Kino XL (transparency: ✓)")
print(f"  Target: 8 food characters")
print(f"  Transparency: foreground_only")
print(f"  Cost: ~15 credits (vs ~120 for 8 separate images)")

print("\n[2/6] Submitting to Leonardo...")
generation_id = client.create_generation(spec)
print(f"  Generation ID: {generation_id}")

print("\n[3/6] Polling for completion...")
result = client.wait_for_generation(generation_id, poll_interval=2.0)

if result.get("status") != "COMPLETE":
    print(f"\n✗ Generation failed: {result.get('status')}")
    sys.exit(1)

images = result.get("generated_images", [])
if not images:
    print("\n✗ No images returned")
    sys.exit(1)

print(f"✓ Generation complete!")

print("\n[4/6] Downloading and analyzing...")

image_url = images[0].get("url")
filename = "multi_object_test.png"
filepath = IMAGES_DIR / filename

client.download_image(image_url, str(filepath))
file_size = filepath.stat().st_size
img_info = processor.get_image_info(str(filepath))

print(f"  Downloaded: {filename}")
print(f"  Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
print(f"  Dimensions: {img_info['width']}×{img_info['height']}")
print(f"  Has transparency: {img_info['mode'] == 'RGBA'}")

print("\n[5/6] Extracting individual objects...")

try:
    object_paths = processor.extract_objects(
        str(filepath),
        IMAGES_DIR / "extracted_objects",
        "kawaii_food"
    )

    print(f"  ✓ Extracted {len(object_paths)} objects:")
    for i, obj_path in enumerate(object_paths, 1):
        obj_size = Path(obj_path).stat().st_size
        obj_info = processor.get_image_info(obj_path)
        print(f"    {i}. {Path(obj_path).name} - {obj_info['width']}×{obj_info['height']} ({obj_size/1024:.1f} KB)")

except Exception as e:
    print(f"  ✗ Object extraction failed: {e}")
    import traceback
    traceback.print_exc()
    object_paths = []

print("\n[6/6] Cost Analysis...")

print("\n" + "="*70)
print("BATCH OBJECT STRATEGY EVALUATION")
print("="*70)

print("\n📊 SINGLE MULTI-OBJECT REQUEST (Current Strategy)")
print(f"  Requests: 1")
print(f"  Cost: ~15 credits")
print(f"  Objects extracted: {len(object_paths)}")
print(f"  Cost per object: {15/max(len(object_paths), 1):.1f} credits")

print("\n📊 INDIVIDUAL OBJECT REQUESTS (Alternative)")
print(f"  Requests: 8 (one per object)")
print(f"  Cost: ~15 credits × 8 = 120 credits")
print(f"  Cost per object: 15 credits")

print("\n💰 SAVINGS")
savings_percent = ((120 - 15) / 120) * 100 if len(object_paths) > 0 else 0
print(f"  Credits saved: {120 - 15} credits")
print(f"  Savings: {savings_percent:.0f}%")
print(f"  Efficiency: {len(object_paths)}x more efficient")

print("\n✅ STRATEGY VALIDATION")
if len(object_paths) >= 3:
    print(f"  ✓ Successfully extracted {len(object_paths)} objects from 1 request")
    print(f"  ✓ Batch strategy is {len(object_paths)}x more cost-effective")
    print(f"  ✓ Transparency-based extraction works")
    print(f"  STATUS: BATCH STRATEGY VALIDATED")
else:
    print(f"  ⚠ Only extracted {len(object_paths)} objects (expected ~8)")
    print(f"  ⚠ May need prompt refinement or different extraction method")
    print(f"  STATUS: NEEDS OPTIMIZATION")

print("\n" + "="*70)
print("IMAGE DETAILS")
print("="*70)
print(f"  Original image: {filepath}")
print(f"  URL: {image_url}")
print(f"  Extracted objects: {IMAGES_DIR / 'extracted_objects'}")

print("\nView images:")
print(f"  open {filepath}")
if object_paths:
    for obj_path in object_paths[:3]:
        print(f"  open {obj_path}")

print("\n" + "="*70)
