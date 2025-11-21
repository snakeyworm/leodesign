#!/usr/bin/env python3
import sys
import os
import json
import requests

sys.path.insert(0, 'app')
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

spec = {
    "topic": "Sourdough bread bakers who hike",
    "prompt": "A hand-drawn illustration of a rustic sourdough loaf sitting on a hiking backpack",
    "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",  # Phoenix
    "width": 1024,
    "height": 1024,
    "num_images": 1,
    "alchemy": True,
    "transparency": "foreground_only",
    "presetStyle": "CINEMATIC",
    "guidance_scale": 7,
    "contrast": 3.5
}

print("Testing Grok-generated spec with Leonardo API...\n")
print("Full spec:")
print(json.dumps(spec, indent=2))

# Test 1: Full spec
print("\n[Test 1] Sending full spec...")
try:
    response = requests.post(
        "https://cloud.leonardo.ai/api/rest/v1/generations",
        headers={
            "Authorization": f"Bearer {os.environ['LEONARDO_API_KEY']}",
            "Content-Type": "application/json"
        },
        json=spec,
        timeout=30
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test 2: Minimal spec
print("\n[Test 2] Sending minimal spec (no advanced params)...")
minimal_spec = {
    "modelId": spec["modelId"],
    "prompt": spec["prompt"],
    "width": spec["width"],
    "height": spec["height"],
    "num_images": spec["num_images"]
}

try:
    response = requests.post(
        "https://cloud.leonardo.ai/api/rest/v1/generations",
        headers={
            "Authorization": f"Bearer {os.environ['LEONARDO_API_KEY']}",
            "Content-Type": "application/json"
        },
        json=minimal_spec,
        timeout=30
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")

# Test 3: With alchemy only
print("\n[Test 3] With alchemy only...")
alchemy_spec = {
    "modelId": spec["modelId"],
    "prompt": spec["prompt"],
    "width": spec["width"],
    "height": spec["height"],
    "num_images": spec["num_images"],
    "alchemy": True
}

try:
    response = requests.post(
        "https://cloud.leonardo.ai/api/rest/v1/generations",
        headers={
            "Authorization": f"Bearer {os.environ['LEONARDO_API_KEY']}",
            "Content-Type": "application/json"
        },
        json=alchemy_spec,
        timeout=30
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
