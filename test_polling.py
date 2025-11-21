#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, 'app')

os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"
os.environ["GROK_API_KEY"] = "test"

from leonardo_client import LeonardoClient
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_leonardo_connection():
    print("Testing Leonardo API connection...\n")

    client = LeonardoClient()

    try:
        user_info = client.get_user_info()
        print(f"✓ Connected to Leonardo API")
        print(f"  User ID: {user_info.get('id')}")
        print(f"  Credits: {user_info.get('tokenBalance', 0)}")
        print(f"  Username: {user_info.get('username', 'N/A')}\n")
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}\n")
        return False


def test_simple_generation():
    print("Testing simple generation with polling...\n")

    client = LeonardoClient()

    spec = {
        "modelId": "b24e16ff-06e3-43eb-8d33-4416c2d75876",
        "prompt": "a cute cat wearing sunglasses, simple illustration",
        "width": 512,
        "height": 512,
        "num_images": 1,
        "alchemy": False,
        "presetStyle": "NONE",
        "guidance_scale": 7,
        "contrast": 3.5
    }

    try:
        print("Submitting generation...")
        generation_id = client.create_generation(spec)
        print(f"✓ Generation ID: {generation_id}")

        print("Polling for completion (2s interval)...")
        result = client.wait_for_generation(generation_id, poll_interval=2.0)

        if result.get("status") == "COMPLETE":
            images = result.get("generated_images", [])
            print(f"✓ Generation complete!")
            print(f"  Images: {len(images)}")
            if images:
                print(f"  URL: {images[0].get('url')}")
            return True
        else:
            print(f"✗ Generation failed: {result.get('status')}")
            return False

    except Exception as e:
        print(f"✗ Generation error: {e}")
        return False


if __name__ == "__main__":
    if test_leonardo_connection():
        print("\nDo you want to test a simple generation? (costs ~1 credit)")
        print("Press Enter to continue or Ctrl+C to cancel...")
        try:
            input()
            test_simple_generation()
        except KeyboardInterrupt:
            print("\n\nCancelled")
