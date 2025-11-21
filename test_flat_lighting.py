import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from image_processor import ImageProcessor

client = LeonardoClient()
processor = ImageProcessor()

test_spec = {
    "prompt": "8 cute kawaii office supply characters on solid bright magenta background RGB(255,0,255), flat top-down view, no shadows, even lighting, studio lighting, objects have blue yellow orange green red brown colors, clean separation, no overlapping, vector illustration style, no pink or purple",
    "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "presetStyle": "ILLUSTRATION",
    "guidance_scale": 7
}

print("Testing FLAT LIGHTING prompt to eliminate shadows...")
print(f"Prompt additions: 'flat top-down view, no shadows, even lighting, vector illustration style'")
print(f"Preset: ILLUSTRATION (vs previous DYNAMIC)")

generation_id = client.create_generation(test_spec)
print(f"\nGeneration ID: {generation_id}")
print("Polling...")

results = client.wait_for_multiple_generations([generation_id], max_wait=300, poll_interval=2.0)
result = results[generation_id]

if result["status"] == "COMPLETE":
    image_url = result["generated_images"][0]["url"]

    import requests
    response = requests.get(image_url, timeout=30)

    test_dir = Path("data/flat_lighting_test")
    test_dir.mkdir(parents=True, exist_ok=True)

    original_path = test_dir / "original.png"
    with open(original_path, "wb") as f:
        f.write(response.content)

    print(f"✓ Downloaded: {original_path} ({len(response.content) / 1024:.1f} KB)")

    bboxes = processor.detect_objects_colorkey(str(original_path))
    print(f"✓ Detected {len(bboxes)} objects")

    if len(bboxes) > 1:
        extracted_dir = test_dir / "extracted"
        object_paths = processor.extract_objects(str(original_path), extracted_dir, "object")
        print(f"✓ Extracted {len(object_paths)} objects")

        for idx, path in enumerate(object_paths[:5]):
            info = processor.get_image_info(path)
            print(f"  Object {idx}: {info['width']}×{info['height']}px")

    print(f"\nComparison:")
    print(f"  Photorealistic (DYNAMIC): 9 objects detected (shadows merged some)")
    print(f"  Flat lighting (ILLUSTRATION): {len(bboxes)} objects detected")
