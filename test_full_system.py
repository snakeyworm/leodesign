#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, 'app')

os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient
from image_processor import ImageProcessor
from db import Database
from datetime import datetime
from pathlib import Path
from config import IMAGES_DIR
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_full_workflow():
    print("\n" + "="*60)
    print("FULL SYSTEM TEST - MINIMAL CREDITS")
    print("="*60)
    print("\nThis will:")
    print("  1. Generate 1 simple image (~3 credits)")
    print("  2. Download and process it")
    print("  3. Calculate perceptual hash")
    print("  4. Save to database")
    print("  5. Show all created files")
    print("\nPress Ctrl+C to cancel or Enter to continue...")

    try:
        input()
    except KeyboardInterrupt:
        print("\n\nCancelled")
        return

    client = LeonardoClient()
    processor = ImageProcessor()
    db = Database()

    print("\n[1/5] Creating simple test design spec...")

    spec = {
        "modelId": "b24e16ff-06e3-43eb-8d33-4416c2d75876",  # Lightning XL (fast, cheap)
        "prompt": "cute minimalist cat illustration, simple design for t-shirt print",
        "width": 512,
        "height": 512,
        "num_images": 1
    }

    topic = "Test: Minimalist Cat"
    tags = ["cat", "minimalist", "test"]

    print(f"  Topic: {topic}")
    print(f"  Model: Lightning XL")
    print(f"  Size: 512x512")
    print(f"  Estimated cost: ~3 credits")

    print("\n[2/5] Submitting to Leonardo...")
    generation_id = client.create_generation(spec)
    print(f"  Generation ID: {generation_id}")

    print("\n[3/5] Polling for completion (2s interval)...")
    print("  This typically takes 20-60 seconds...")

    result = client.wait_for_generation(generation_id, poll_interval=2.0)

    if result.get("status") != "COMPLETE":
        print(f"\n✗ Generation failed: {result.get('status')}")
        return

    images = result.get("generated_images", [])
    if not images:
        print("\n✗ No images returned")
        return

    print(f"\n✓ Generation complete! ({len(images)} image)")

    print("\n[4/5] Downloading and processing...")

    for idx, image_data in enumerate(images):
        image_url = image_data.get("url")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_cat_{timestamp}_{idx}.png"
        filepath = IMAGES_DIR / filename

        client.download_image(image_url, str(filepath))
        print(f"  ✓ Downloaded: {filepath}")

        image_hash = processor.calculate_phash(str(filepath))
        print(f"  ✓ Perceptual hash: {image_hash}")

        file_size = filepath.stat().st_size
        print(f"  ✓ File size: {file_size:,} bytes")

        img_info = processor.get_image_info(str(filepath))
        print(f"  ✓ Dimensions: {img_info['width']}x{img_info['height']}")

        design_id = db.insert_design(
            image_hash=image_hash,
            filepath=str(filepath),
            topic=topic,
            tags=tags,
            mode_used="test",
            cost_credits=3,
            status="pending"
        )
        print(f"  ✓ Saved to database (design_id: {design_id})")

        db.insert_generation_log(
            design_id=design_id,
            prompt=spec["prompt"],
            parameters=spec
        )
        print(f"  ✓ Generation log created")

    print("\n[5/5] Summary of created files:")
    print(f"\n  Database: data/designs.db")
    print(f"    - 1 design record")
    print(f"    - 1 generation log")

    print(f"\n  Image: {filepath}")
    print(f"    - URL: {image_url}")

    print("\n" + "="*60)
    print("DATABASE CONTENTS")
    print("="*60)

    designs = db.get_pending_designs()
    for design in designs:
        print(f"\nDesign ID: {design['id']}")
        print(f"  Topic: {design['topic']}")
        print(f"  Hash: {design['image_hash']}")
        print(f"  File: {design['filepath']}")
        print(f"  Tags: {design['tags']}")
        print(f"  Cost: {design['cost_credits']} credits")
        print(f"  Status: {design['status']}")
        print(f"  Date: {design['generation_date']}")

    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)
    print("\nWhat was created:")
    print(f"  ✓ 1 image file in data/images/")
    print(f"  ✓ 1 database record")
    print(f"  ✓ 1 generation log")
    print(f"  ✓ Perceptual hash calculated")
    print(f"\nCost: ~3 Leonardo credits")
    print("\nNext steps:")
    print("  - View image: open data/images/test_cat_*.png")
    print("  - Check database: sqlite3 data/designs.db")
    print("  - Run full workflow: ./run_polling.sh 3 niche")
    print("="*60 + "\n")


if __name__ == "__main__":
    test_full_workflow()
