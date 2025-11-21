# Quick Start Guide

## 1. Get ngrok Token

1. Sign up at [ngrok.com](https://ngrok.com)
2. Go to [your authtoken page](https://dashboard.ngrok.com/get-started/your-authtoken)
3. Copy your authtoken

## 2. Set Environment Variables

```bash
export LEONARDO_API_KEY="your_leonardo_key"
export GROK_API_KEY="your_grok_key"
export NGROK_AUTH_TOKEN="your_ngrok_token"
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Run First Test

```bash
python app/main.py --topics 3 --focus niche
```

You'll see:

```
============================================================
NGROK TUNNEL ACTIVE
============================================================
Webhook URL: https://abc123.ngrok.io/webhook/leonardo
============================================================
```

This webhook URL is automatically configured with Leonardo API. No manual setup needed.

## 5. Testing Without API Keys

For testing webhook functionality only:

```bash
python app/main.py --ngrok-token "your_token" --topics 1 --focus general
```

The ngrok URL will be displayed. You can test the webhook endpoint:

```bash
curl https://your-ngrok-url.ngrok.io/health
```

Expected response:
```json
{"status": "healthy", "pending_generations": 0}
```

## Troubleshooting

### ngrok Error: "authtoken not found"

Set the environment variable or pass via CLI:

```bash
python app/main.py --ngrok-token "2abc..." --topics 1
```

### Leonardo API Error

Check your API key is valid:

```bash
export LEONARDO_API_KEY="your_key"
```

### Database Locked

SQLite locked by another process:

```bash
rm data/designs.db
python app/main.py --topics 1
```

## CLI Options

```
--topics N              Generate N designs
--budget X              Use X% of available credits
--focus MODE            trending|niche|general|mixed
--style-bias STYLE      anime|photo|illustration|none
--ngrok-token TOKEN     Ngrok auth token
--no-webhook            Disable webhook mode
--review-only           Only review pending designs
--upscale-only          Only upscale approved designs
```

## Example Workflows

### Deep Niche Discovery

```bash
python app/main.py --topics 20 --focus niche --style-bias illustration
```

### Viral Trending

```bash
python app/main.py --topics 10 --focus trending --style-bias photo
```

### Budget-Constrained

```bash
python app/main.py --budget 15 --focus mixed
```

Uses max 15% of available Leonardo credits.
