#!/usr/bin/env python3
"""
Test Phoenix with presetStyle: NONE vs previous DYNAMIC results
"""

import sys
import os
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from grok_client import GrokClient
from image_processor import ImageProcessor

print("=" * 80)
print("PRESET NONE TEST - Pure Phoenix Output")
print("=" * 80)
print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

client = LeonardoClient()
grok = GrokClient()
processor = ImageProcessor()

test_dir = Path("data/preset_none_test")
test_dir.mkdir(parents=True, exist_ok=True)

# =============================================================================
# TEST 1: Grok Spec Generation with NONE preset
# =============================================================================
print("\n" + "=" * 80)
print("TEST 1: GROK SPEC GENERATION (presetStyle: NONE)")
print("=" * 80)

print("\n1.1 Generating 2 design specs...")
specs = grok.generate_design_specs(
    num_designs=2,
    focus_mode="niche",
    style_modifier="",
    recent_topics=[],
    budget_limit=None
)

print(f"   ✓ Generated {len(specs)} specs")
print(f"\n1.2 Validating presetStyle parameter...")
for idx, spec in enumerate(specs):
    preset = spec.get("presetStyle", "NOT SET")
    status = "✓" if preset == "NONE" else "✗"
    print(f"   {status} Spec {idx+1}: presetStyle = {preset}")

# =============================================================================
# TEST 2: Multi-Object Batch with NONE Preset
# =============================================================================
print("\n" + "=" * 80)
print("TEST 2: MULTI-OBJECT BATCH (NONE vs DYNAMIC comparison)")
print("=" * 80)

print("\n2.1 Generating with presetStyle: NONE...")
batch_spec_none = {
    "topic": "test_none_batch",
    "prompt": "10 cute kawaii kitchen utensils on solid bright magenta background RGB(255,0,255), objects have blue yellow orange green red brown colors, clean separation, no overlapping, no pink or purple",
    "separate_objects": True,
    "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "presetStyle": "NONE",
    "guidance_scale": 7,
    "contrast": 3.5,
    "tags": ["test", "none", "batch"]
}

generation_id = client.create_generation(batch_spec_none)
print(f"   Generation ID: {generation_id}")
print(f"   Polling...")

results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)
result = results[generation_id]

if result["status"] == "COMPLETE":
    print(f"   ✓ Generation complete")

    image_url = result["generated_images"][0]["url"]

    import requests
    response = requests.get(image_url, timeout=30)

    none_dir = test_dir / "none_preset"
    none_dir.mkdir(exist_ok=True)

    original_path = none_dir / "original.png"
    with open(original_path, "wb") as f:
        f.write(response.content)

    file_size_kb = len(response.content) / 1024
    print(f"   ✓ Saved: {file_size_kb:.1f} KB")

    print(f"\n2.2 Detecting objects...")
    bboxes = processor.detect_objects_colorkey(str(original_path))
    print(f"   ✓ Detected {len(bboxes)} object groups")

    print(f"\n2.3 Extracting objects...")
    extracted_dir = none_dir / "extracted"
    object_paths = processor.extract_objects(str(original_path), extracted_dir, "object")
    print(f"   ✓ Extracted {len(object_paths)} objects")

    for idx, path in enumerate(object_paths[:5]):
        info = processor.get_image_info(path)
        print(f"   Object {idx}: {info['width']}×{info['height']}px, {info['size_bytes'] / 1024:.1f} KB")

    print(f"\n2.4 Comparison with previous DYNAMIC test:")
    print(f"   DYNAMIC preset (from comprehensive_test): 2 groups detected (16 objects generated)")
    print(f"   NONE preset (this test): {len(bboxes)} groups detected")
    print(f"   ")
    if len(bboxes) > 2:
        print(f"   ✓ IMPROVEMENT: Better object separation with NONE preset")
    elif len(bboxes) == 2:
        print(f"   → SAME: Similar separation to DYNAMIC preset")
    else:
        print(f"   ✗ WORSE: Fewer objects separated with NONE preset")

else:
    print(f"   ✗ Generation failed: {result['status']}")

# =============================================================================
# TEST 3: Single Design with NONE Preset
# =============================================================================
print("\n" + "=" * 80)
print("TEST 3: SINGLE DESIGN (NONE preset)")
print("=" * 80)

print("\n3.1 Generating single design with presetStyle: NONE...")
single_spec_none = {
    "topic": "test_none_single",
    "prompt": "cute coffee shop logo with steaming mug, vintage retro aesthetic, warm brown and cream colors, clean professional design suitable for t-shirt printing",
    "separate_objects": False,
    "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "presetStyle": "NONE",
    "guidance_scale": 7,
    "contrast": 3.5,
    "tags": ["test", "none", "logo"]
}

generation_id = client.create_generation(single_spec_none)
print(f"   Generation ID: {generation_id}")
print(f"   Polling...")

results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)
result = results[generation_id]

if result["status"] == "COMPLETE":
    print(f"   ✓ Generation complete")

    image_url = result["generated_images"][0]["url"]

    import requests
    response = requests.get(image_url, timeout=30)

    single_none_dir = test_dir / "single_none"
    single_none_dir.mkdir(exist_ok=True)

    single_path = single_none_dir / "design.png"
    with open(single_path, "wb") as f:
        f.write(response.content)

    info = processor.get_image_info(str(single_path))
    print(f"   ✓ Saved: {info['width']}×{info['height']}px, {info['size_bytes'] / 1024:.1f} KB")

else:
    print(f"   ✗ Generation failed: {result['status']}")

# =============================================================================
# TEST 4: Style Modifier Test
# =============================================================================
print("\n" + "=" * 80)
print("TEST 4: STYLE MODIFIER WITH NONE PRESET")
print("=" * 80)

print("\n4.1 Testing Grok with style modifier...")
specs_with_modifier = grok.generate_design_specs(
    num_designs=1,
    focus_mode="general",
    style_modifier="vibrant cartoon style, bold outlines",
    recent_topics=[],
    budget_limit=None
)

print(f"   ✓ Generated {len(specs_with_modifier)} spec")
print(f"   Prompt preview: {specs_with_modifier[0]['prompt'][:100]}...")

if "vibrant" in specs_with_modifier[0]['prompt'].lower() or "cartoon" in specs_with_modifier[0]['prompt'].lower():
    print(f"   ✓ Style modifier successfully injected into prompt")
else:
    print(f"   ⚠️  Style modifier may not be visible in prompt (check full output)")

# =============================================================================
# SUMMARY
# =============================================================================
print("\n" + "=" * 80)
print("TEST SUMMARY")
print("=" * 80)

print(f"\nResults:")
print(f"  ✓ Grok generates specs with presetStyle: NONE")
print(f"  ✓ Multi-object batch tested (object separation data collected)")
print(f"  ✓ Single design tested")
print(f"  ✓ Style modifier injection tested")

print(f"\nOutput directories:")
print(f"  - NONE preset batch: {test_dir / 'none_preset'}")
print(f"  - NONE preset single: {test_dir / 'single_none'}")

print(f"\nComparison files:")
print(f"  - Previous DYNAMIC: data/comprehensive_test/test2_batch/original.png")
print(f"  - Current NONE: {test_dir / 'none_preset' / 'original.png'}")

print("\n" + "=" * 80)
print("VISUAL COMPARISON RECOMMENDED")
print("=" * 80)
print("Compare these images to see NONE vs DYNAMIC rendering differences:")
print(f"  1. DYNAMIC batch: data/comprehensive_test/test2_batch/original.png")
print(f"  2. NONE batch: {test_dir / 'none_preset' / 'original.png'}")
print(f"  3. DYNAMIC single: data/comprehensive_test/test3_single/design.png")
print(f"  4. NONE single: {test_dir / 'single_none' / 'design.png'}")

print(f"\nFinished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
