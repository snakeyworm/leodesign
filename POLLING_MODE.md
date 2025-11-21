# Polling Mode - No Webhook Required

Fast polling mode - no ngrok, no webhooks, just works.

## Quick Start

```bash
export LEONARDO_API_KEY="0ebbc711-c9af-496a-a471-43de9855f571"
export GROK_API_KEY="your_grok_key"

python app/main.py --no-webhook --topics 3 --focus niche
```

## How It Works

1. Submits all generations to Leonardo
2. Polls status every 2 seconds (fast!)
3. Downloads completed images immediately
4. Processes and saves to database
5. No webhook server, no ngrok, no external dependencies

## Usage Examples

### Generate 5 designs (niche focus)
```bash
./run_polling.sh 5 niche
```

### Generate 10 designs (trending focus)
```bash
./run_polling.sh 10 trending
```

### With custom style
```bash
python app/main.py --no-webhook --topics 5 --focus general --style-bias illustration
```

### Budget limited
```bash
python app/main.py --no-webhook --budget 20 --focus mixed
```

## Performance

**Polling interval**: 2 seconds (aggressive but safe)

**Example timeline** (3 images):
- 0s: Submit 3 generations
- 2s: Check status (all pending)
- 4s: Check status (all pending)
- 60s: Check status (all complete)
- 62s: Download all images
- 65s: Process and save

**Total**: ~65 seconds for 3 images

## API Usage

**For 10 images**:
- 10 create requests
- ~30 status checks (60s ÷ 2s per image)
- **Total: 40 API requests**

Leonardo rate limits are generous - won't hit them with normal usage.

## Advantages

✓ No ngrok setup
✓ No webhook server
✓ No external dependencies
✓ Simpler deployment
✓ Works behind firewalls
✓ Fast (2s polling)

## Disadvantages

✗ Uses more API requests
✗ Slightly slower than instant webhook
✗ Must stay running during generation

## Files

All images saved to `data/images/`
Database: `data/designs.db`
Failed: `data/failed/`

## Testing

### Just check API connection:
```bash
python test_polling.py
```

Output shows credits and user info.

### Generate one test image:
Modify test_polling.py to skip prompt, or run main with --topics 1
