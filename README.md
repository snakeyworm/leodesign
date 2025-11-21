# Print-on-Demand Design Automation

Automated print-on-demand design generation system using Grok AI for strategy and Leonardo API for image generation.

## Architecture

- **Grok AI**: Design decisions, trend analysis, niche discovery
- **Leonardo API**: Image generation with multiple models
- **SQLite**: Tracking, deduplication, sales data
- **Real-ESRGAN**: Image upscaling
- **Printify API**: Product upload (separate integration)

## Setup

### Prerequisites

1. Python 3.11+
2. Real-ESRGAN binary: Download from [Real-ESRGAN releases](https://github.com/xinntao/Real-ESRGAN/releases)
3. ngrok account: Sign up at [ngrok.com](https://ngrok.com) and get auth token
4. API keys:
   - Leonardo AI: Get from [Leonardo.ai](https://leonardo.ai)
   - Grok (xAI): Get from [x.ai](https://x.ai)
   - Printify: Get from [Printify](https://printify.com)
   - ngrok: Get from [ngrok dashboard](https://dashboard.ngrok.com/get-started/your-authtoken)

### Installation

```bash
pip install -r requirements.txt
```

### Environment Variables

```bash
export LEONARDO_API_KEY="your_leonardo_key"
export GROK_API_KEY="your_grok_key"
export PRINTIFY_API_KEY="your_printify_key"
export NGROK_AUTH_TOKEN="your_ngrok_token"
```

Alternatively, pass ngrok token via CLI:

```bash
python app/main.py --topics 5 --ngrok-token "your_token"
```

## Usage

### Default Mode (with ngrok webhook)

ngrok tunnel automatically established. Webhook URL displayed on startup.

```bash
export NGROK_AUTH_TOKEN="your_token"
python app/main.py --topics 10 --focus niche --style-bias illustration
```

Output:
```
============================================================
NGROK TUNNEL ACTIVE
============================================================
Webhook URL: https://abc123.ngrok.io/webhook/leonardo
============================================================
```

### Pass ngrok Token via CLI

```bash
python app/main.py --topics 5 --ngrok-token "your_token" --focus trending
```

### Use Budget Limit

```bash
python app/main.py --budget 20 --focus mixed --style-bias photo
```

### Disable Webhook (polling mode)

```bash
python app/main.py --topics 5 --no-webhook --focus general
```

### Review Only

```bash
python app/main.py --review-only --topics 1
```

### Upscale Only

```bash
python app/main.py --upscale-only --topics 1
```

## Focus Modes

- **trending**: Viral topics from last 48 hours (Reddit, Twitter, TikTok)
- **niche**: Deep niche discovery with multi-level analysis (RECOMMENDED)
- **general**: Evergreen designs with long-term appeal
- **mixed**: 40% niche + 30% trending + 30% evergreen

## Niche Discovery

The system emphasizes deep niche finding:

- **Macro niches**: Broad categories (pet owners, fitness)
- **Micro niches**: Specific segments (French Bulldog owners)
- **Ultra-fine niches**: Hyper-targeted (left-handed crochet enthusiasts)

Validation criteria:
- Search volume: 1K-50K/month
- Competition: <500 listings
- Active community engagement
- Price tolerance: $25+

## Database Schema

### designs
- Stores generated designs with metadata
- Tracks sales, revenue, status

### objects
- Individual objects extracted from designs
- Approval status per object

### generation_log
- Audit trail for all generations
- Prompt and parameter tracking

## File Structure

```
/app
  main.py - CLI entry point
  grok_client.py - Grok API interaction
  leonardo_client.py - Leonardo API wrapper
  db.py - Database operations
  image_processor.py - Image processing, hashing
  webhook.py - Flask webhook server
  upscaler.py - Real-ESRGAN wrapper
  config.py - Configuration

/data
  designs.db - SQLite database
  /images - Generated images
  /upscaled - Upscaled images
  /failed - Rejected designs
```

## Workflow

1. Parse CLI arguments
2. Query database for recent topics (avoid duplicates)
3. Grok generates design specs based on focus mode
4. Submit specs to Leonardo API
5. Webhook receives completed generations
6. Calculate perceptual hash, check for duplicates
7. Extract objects if needed
8. Queue for quality review
9. Grok reviews designs (batch)
10. Upscale approved designs
11. Update database

## Cost Tracking

- Base generation: 2-4 credits
- Alchemy: +4x cost
- Higher resolution: +2-3x
- Budget mode stops at threshold

## Deduplication

- Perceptual hash (pHash) calculated per image
- >90% similarity within 7 days = skip
- Prevents duplicate uploads

## Error Handling

- Generation fails: logged, skipped (no retry)
- Webhook fails: hard failure
- Object detection errors: manual review queue

## Notes

- Max 5 concurrent Leonardo requests
- Webhook server runs on port 5000
- Quality review uses ~750 tokens/image
- T-shirt target: 4500×5400px
- Mug target: 2475×2475px
