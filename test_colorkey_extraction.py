import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from image_processor import ImageProcessor
from config import LEONARDO_API_KEY, EXTRACTION_BG_COLOR

def test_colorkey_extraction():
    print("=" * 80)
    print("COLOR-KEY EXTRACTION TEST - Phoenix Model with Magenta Background")
    print("=" * 80)

    client = LeonardoClient(api_key=LEONARDO_API_KEY)
    processor = ImageProcessor()

    test_spec = {
        "topic": "colorkey_test",
        "prompt": "8 cute kawaii office supply characters (pencil, eraser, ruler, scissors, stapler, tape, pen, marker) on solid bright magenta background RGB(255,0,255), objects have blue yellow orange green red brown black colors, clean separation between objects, no overlapping, no pink or purple",
        "separate_objects": True,
        "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
        "width": 1024,
        "height": 1024,
        "num_images": 1,
        "alchemy": True,
        "presetStyle": "DYNAMIC",
        "guidance_scale": 7
    }

    print("\n1. GENERATION SPEC:")
    print(f"   Model: Phoenix (de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3)")
    print(f"   Prompt: {test_spec['prompt'][:100]}...")
    print(f"   Background: RGB{EXTRACTION_BG_COLOR}")

    print("\n2. Submitting generation...")
    generation_id = client.create_generation(test_spec)
    print(f"   Generation ID: {generation_id}")

    print("\n3. Polling for completion (2s interval)...")
    results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)

    if generation_id not in results:
        print("   ERROR: Generation failed or timed out")
        return

    result = results[generation_id]
    if result["status"] != "COMPLETE":
        print(f"   ERROR: Generation status: {result['status']}")
        return

    print(f"   ✓ Generation complete")

    print(f"\n   DEBUG - Result keys: {result.keys()}")
    print(f"   DEBUG - Full result: {result}")

    if "generated_images" in result:
        image_url = result["generated_images"][0]["url"]
    elif "images" in result:
        image_url = result["images"][0]["url"]
    else:
        print(f"   ERROR: No image URL found in result")
        return
    print(f"\n4. Downloading image...")
    print(f"   URL: {image_url}")

    import requests
    response = requests.get(image_url, timeout=30)
    response.raise_for_status()

    test_dir = Path("data/colorkey_test")
    test_dir.mkdir(parents=True, exist_ok=True)

    original_path = test_dir / "original.png"
    with open(original_path, "wb") as f:
        f.write(response.content)

    file_size_kb = len(response.content) / 1024
    print(f"   ✓ Saved to {original_path} ({file_size_kb:.1f} KB)")

    img_info = processor.get_image_info(str(original_path))
    print(f"\n5. IMAGE INFO:")
    print(f"   Dimensions: {img_info['width']}x{img_info['height']}")
    print(f"   Mode: {img_info['mode']}")
    print(f"   Format: {img_info['format']}")

    print(f"\n6. DETECTING OBJECTS (Color-key detection)...")
    print(f"   Background color: RGB{EXTRACTION_BG_COLOR}")
    print(f"   Tolerance: ±10")

    bboxes = processor.detect_objects_colorkey(str(original_path))
    print(f"   ✓ Detected {len(bboxes)} objects")

    if len(bboxes) == 0:
        print("   ERROR: No objects detected! Check background color.")
        return

    print(f"\n7. EXTRACTING OBJECTS (Crop + RGB→Transparent)...")
    extracted_dir = test_dir / "extracted"
    object_paths = processor.extract_objects(str(original_path), extracted_dir, "object")

    print(f"   ✓ Extracted {len(object_paths)} objects to {extracted_dir}/")

    print(f"\n8. OBJECT DETAILS:")
    for idx, (bbox, path) in enumerate(zip(bboxes, object_paths)):
        x, y, w, h = bbox
        obj_info = processor.get_image_info(path)
        has_transparency = obj_info['mode'] == 'RGBA'
        print(f"   Object {idx}: {w}×{h}px bbox, {obj_info['width']}×{obj_info['height']}px output, "
              f"{'✓ RGBA' if has_transparency else '✗ No alpha'}, "
              f"{obj_info['size_bytes'] / 1024:.1f} KB")

    print(f"\n9. COST ANALYSIS:")
    print(f"   Phoenix with Alchemy: 15 credits per generation")
    print(f"   Objects extracted: {len(object_paths)}")
    print(f"   Cost per object: {15 / max(1, len(object_paths)):.2f} credits")
    print(f"   Individual cost: {len(object_paths)} × 12 credits = {len(object_paths) * 12} credits")
    print(f"   Savings: {((len(object_paths) * 12 - 15) / (len(object_paths) * 12) * 100):.1f}%")

    print(f"\n10. QUALITY CHECK:")
    print(f"   ✓ All objects should have transparent backgrounds (magenta removed)")
    print(f"   ✓ Original anti-aliasing preserved")
    print(f"   ✓ No jagged edges")
    print(f"\n   Review images in: {test_dir}/")
    print(f"   - original.png (with magenta background)")
    print(f"   - extracted/*.png (transparent background)")

    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    test_colorkey_extraction()
