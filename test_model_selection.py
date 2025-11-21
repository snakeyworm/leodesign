#!/usr/bin/env python3
import sys
import os
import json

sys.path.insert(0, 'app')

from grok_client import GrokClient

grok = GrokClient()

print("\n" + "="*70)
print("TESTING GROK MODEL SELECTION LOGIC")
print("="*70)

test_cases = [
    {
        "name": "Multi-object stickers (should use Kino XL)",
        "num_designs": 2,
        "focus_mode": "niche",
        "style_bias": "illustration"
    },
    {
        "name": "Mixed designs (should vary models)",
        "num_designs": 3,
        "focus_mode": "mixed",
        "style_bias": "none"
    }
]

for test in test_cases:
    print(f"\n{'='*70}")
    print(f"TEST: {test['name']}")
    print(f"{'='*70}")

    try:
        specs = grok.generate_design_specs(
            num_designs=test['num_designs'],
            focus_mode=test['focus_mode'],
            style_bias=test['style_bias'],
            recent_topics=[]
        )

        print(f"\nGenerated {len(specs)} specs:\n")

        for i, spec in enumerate(specs, 1):
            model_id = spec.get('modelId')
            model_name = {
                "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3": "Phoenix",
                "aa77f04e-3eec-4034-9c07-d0f619684628": "Kino XL",
                "b24e16ff-06e3-43eb-8d33-4416c2d75876": "Lightning XL"
            }.get(model_id, "Unknown")

            print(f"[{i}] {spec.get('topic')}")
            print(f"    Model: {model_name} ({model_id})")
            print(f"    separate_objects: {spec.get('separate_objects')}")
            print(f"    transparency: {spec.get('transparency')}")
            print()

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

print("="*70)
print("ANALYSIS")
print("="*70)
print("\nCheck if Grok is:")
print("  ✓ Using Kino XL for separate_objects=true")
print("  ✓ Using Phoenix for separate_objects=false")
print("  ✓ Varying models based on design needs")
print("  ✗ Always using same model (stuck on template)")
print("="*70 + "\n")
