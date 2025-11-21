#!/bin/bash

export LEONARDO_API_KEY="0ebbc711-c9af-496a-a471-43de9855f571"
export GROK_API_KEY="your_grok_key_here"

echo "Running in POLLING MODE (no webhook required)"
echo "============================================================"
echo ""

python app/main.py --no-webhook --topics "${1:-3}" --focus "${2:-niche}" "${@:3}"
