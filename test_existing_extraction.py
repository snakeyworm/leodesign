import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from image_processor import ImageProcessor

processor = ImageProcessor()

original_path = "data/colorkey_test/original.png"

print("Testing improved color-key detection on existing image...")
print(f"Image: {original_path}")

bboxes = processor.detect_objects_colorkey(original_path)
print(f"\nDetected {len(bboxes)} objects")

if len(bboxes) > 1:
    print("\nExtracting objects...")
    extracted_dir = Path("data/colorkey_test/extracted_v2")
    object_paths = processor.extract_objects(original_path, extracted_dir, "object")

    print(f"Extracted {len(object_paths)} objects to {extracted_dir}/")

    for idx, path in enumerate(object_paths):
        info = processor.get_image_info(path)
        print(f"  Object {idx}: {info['width']}×{info['height']}px, {info['size_bytes'] / 1024:.1f} KB")
else:
    print("Still detecting as single object - shadows may be too strong")
