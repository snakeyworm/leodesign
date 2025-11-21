#!/usr/bin/env python3
import sys
import os
import json

sys.path.insert(0, 'app')

from grok_client import GrokClient

grok = GrokClient()

print("Testing Grok design spec generation...\n")

specs = grok.generate_design_specs(
    num_designs=2,
    focus_mode="niche",
    style_bias="illustration",
    recent_topics=[]
)

print(f"Generated {len(specs)} specs:\n")
print(json.dumps(specs, indent=2))
