#!/bin/bash

echo "Setting up Print-on-Demand Design Automation..."

if ! command -v python3 &> /dev/null; then
    echo "Python 3 not found. Install Python 3.11+"
    exit 1
fi

python3 -m venv venv
source venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

mkdir -p data/images data/upscaled data/failed

if ! command -v realesrgan-ncnn-vulkan &> /dev/null; then
    echo ""
    echo "WARNING: Real-ESRGAN binary not found"
    echo "Download from: https://github.com/xinntao/Real-ESRGAN/releases"
    echo "Add to PATH or install in project directory"
fi

echo ""
echo "Setup complete!"
echo ""
echo "Set environment variables:"
echo "  export LEONARDO_API_KEY='your_key'"
echo "  export GROK_API_KEY='your_key'"
echo "  export PRINTIFY_API_KEY='your_key'"
echo ""
echo "Run: python app/main.py --topics 5 --focus niche"
