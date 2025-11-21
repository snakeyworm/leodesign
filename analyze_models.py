#!/usr/bin/env python3
import sys
import os
import json

sys.path.insert(0, 'app')
os.environ["LEONARDO_API_KEY"] = "0ebbc711-c9af-496a-a471-43de9855f571"

from leonardo_client import LeonardoClient

client = LeonardoClient()

print("\n" + "="*80)
print("LEONARDO AI - AVAILABLE MODELS ANALYSIS")
print("="*80)

print("\nFetching platform models...")
models = client.list_platform_models()

print(f"\nFound {len(models)} total models")

# Filter for relevant models
relevant_keywords = ['phoenix', 'kino', 'lightning', 'vision', 'diffusion', 'albedo', 'anime', 'flux']
relevant_models = []

for model in models:
    name = model.get('name', '').lower()
    if any(keyword in name for keyword in relevant_keywords):
        relevant_models.append(model)

print(f"Filtered to {len(relevant_models)} relevant models\n")

print("="*80)
print("MODEL DETAILS")
print("="*80)

for model in relevant_models:
    print(f"\n{model.get('name')}")
    print(f"  ID: {model.get('id')}")
    print(f"  Type: {model.get('type', 'N/A')}")
    print(f"  Description: {model.get('description', 'N/A')[:100]}")

    # Show capabilities
    instance_prompt = model.get('instancePrompt')
    if instance_prompt:
        print(f"  Style: {instance_prompt[:80]}")

print("\n" + "="*80)
print("MODELS FOR POD DESIGN")
print("="*80)

pod_models = {
    "Phoenix": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "Kino XL": "aa77f04e-3eec-4034-9c07-d0f619684628",
    "Lightning XL": "b24e16ff-06e3-43eb-8d33-4416c2d75876"
}

for name, model_id in pod_models.items():
    found = next((m for m in models if m.get('id') == model_id), None)
    if found:
        print(f"\n{name}:")
        print(f"  ID: {model_id}")
        print(f"  Official Name: {found.get('name')}")
        print(f"  Description: {found.get('description', 'N/A')}")
    else:
        print(f"\n{name}: Not found in platform models")

print("\n" + "="*80)
