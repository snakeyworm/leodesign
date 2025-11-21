#!/usr/bin/env python3
import sys
import os
import requests
import json

sys.path.insert(0, 'app')
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient

client = LeonardoClient()

print("Checking Leonardo API...\n")

print("[1] User Info:")
try:
    user_info = client.get_user_info()
    print(json.dumps(user_info, indent=2))
except Exception as e:
    print(f"Error: {e}")

print("\n[2] Platform Models:")
try:
    models = client.list_platform_models()
    print(f"Found {len(models)} models\n")
    for model in models[:5]:
        print(f"  - {model.get('name')} ({model.get('id')})")
except Exception as e:
    print(f"Error: {e}")

print("\n[3] Test Simple Generation:")
spec = {
    "height": 512,
    "modelId": "b24e16ff-06e3-43eb-8d33-4416c2d75876",
    "prompt": "a cute cat",
    "width": 512,
    "num_images": 1
}

print(f"Payload: {json.dumps(spec, indent=2)}")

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

    print(f"\nStatus: {response.status_code}")
    print(f"Response: {response.text}")

except Exception as e:
    print(f"Error: {e}")
