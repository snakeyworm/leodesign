# CLI Reference - Complete Command Guide

## Quick Start

```bash
# Niche-focused batch generation (recommended)
venv/bin/python app/main.py --topics 10 --focus niche --preset ILLUSTRATION

# Budget-based with style modifier
venv/bin/python app/main.py --budget 50 --focus mixed --style-modifier "vintage retro aesthetic"

# Cinematic hero designs
venv/bin/python app/main.py --topics 5 --focus general --preset CINEMATIC
```

---

## All CLI Arguments

### Required (choose one):

**`--topics N`** - Generate exactly N designs
```bash
venv/bin/python app/main.py --topics 10 --focus niche
```

**`--budget X`** - Use X% of available credits
```bash
venv/bin/python app/main.py --budget 50 --focus trending
```

---

### Optional Arguments:

**`--focus MODE`** - Design discovery strategy
- Choices: `trending`, `niche`, `general`, `mixed` (default)
- Controls what types of designs/niches Grok discovers

**`--style-modifier "TEXT"`** - Inject text into every prompt
- Default: `""` (empty)
- Examples: `"kawaii style"`, `"vintage 80s aesthetic"`, `"minimalist clean"`
- Applied to ALL designs generated in this run

**`--preset STYLE`** - Leonardo rendering mode
- Choices: `DYNAMIC` (default), `CINEMATIC`, `CREATIVE`, `VIBRANT`, `ILLUSTRATION`, `SKETCH`, `NONE`
- Controls HOW Phoenix renders designs
- See `PRESET_STYLES_GUIDE.md` for details

**`--no-webhook`** - Use polling mode instead of webhooks
- Default: Uses ngrok webhooks
- Recommended: Always use this flag for simplicity

**`--ngrok-token TOKEN`** - Ngrok auth token (if using webhooks)
- Only needed if NOT using `--no-webhook`

**`--review-only`** - Only review pending designs (skip generation)
- Runs Grok vision quality review on existing pending designs

**`--upscale-only`** - Only upscale approved designs (skip generation and review)
- Runs Real-ESRGAN upscaling on approved designs

---

## Focus Modes Explained

### `trending`
- Viral topics from last 48 hours
- Sources: Reddit, Twitter, TikTok
- Fast saturation, high volume
- Best for: Riding viral waves

### `niche` (Recommended)
- Ultra-fine niche discovery (4+ levels deep)
- Low competition, active engagement
- Examples: "Left-handed crochet enthusiasts"
- Best for: Long-term evergreen sales

### `general`
- Evergreen designs (5+ year lifespan)
- Holidays, universal humor, classics
- Best for: Reliable baseline revenue

### `mixed` (Default)
- 40% niche + 30% trending + 30% evergreen
- Balanced diversified portfolio

---

## Preset Styles Explained

### `DYNAMIC` (Default)
- Balanced versatile style
- Natural lighting, photorealistic
- Good for: Most POD designs

### `CINEMATIC`
- Dramatic movie-like presentation
- High contrast, moody lighting
- Good for: Premium hero products

### `CREATIVE`
- Maximum artistic freedom
- Bold experimental choices
- Good for: Unique artistic prints

### `VIBRANT`
- High saturation, punchy colors
- Eye-catching energetic feel
- Good for: Youth market, trendy designs

### `ILLUSTRATION`
- Flat vector-style rendering
- Minimal shadows, clean edges
- **Good for: Multi-object batch extraction** (better separation)

### `SKETCH`
- Hand-drawn pencil aesthetic
- Artistic organic feel
- Good for: Sketch-style prints

### `NONE`
- No preset, pure model output
- Maximum prompt control

---

## Example Commands

### Batch Generation (Multi-Object Extraction)

```bash
# Recommended: ILLUSTRATION preset reduces shadows
venv/bin/python app/main.py --topics 10 --focus niche --preset ILLUSTRATION --no-webhook

# With style modifier
venv/bin/python app/main.py --topics 15 --focus mixed --preset ILLUSTRATION --style-modifier "cute kawaii characters" --no-webhook

# Budget-based batch
venv/bin/python app/main.py --budget 30 --focus niche --preset ILLUSTRATION --no-webhook
```

### Single Design Generation

```bash
# High-quality hero designs
venv/bin/python app/main.py --topics 5 --focus general --preset CINEMATIC --no-webhook

# Vibrant trendy designs
venv/bin/python app/main.py --topics 10 --focus trending --preset VIBRANT --no-webhook

# Vintage aesthetic
venv/bin/python app/main.py --topics 8 --focus niche --preset DYNAMIC --style-modifier "vintage 1950s retro" --no-webhook
```

### Testing & Development

```bash
# Quick test (3 designs, niche focus)
venv/bin/python app/main.py --topics 3 --focus niche --no-webhook

# Style modifier test
venv/bin/python app/main.py --topics 2 --focus general --style-modifier "minimalist monochrome" --no-webhook

# Preset comparison test
venv/bin/python app/main.py --topics 1 --focus general --preset SKETCH --no-webhook
```

### Workflow Operations

```bash
# Review existing pending designs
venv/bin/python app/main.py --review-only

# Upscale approved designs
venv/bin/python app/main.py --upscale-only
```

---

## Common Workflows

### Daily Batch Production (Niche-Focused)

```bash
# Morning: Generate 20 niche designs with flat lighting
venv/bin/python app/main.py --topics 20 --focus niche --preset ILLUSTRATION --no-webhook

# Afternoon: Review and upscale
venv/bin/python app/main.py --review-only
venv/bin/python app/main.py --upscale-only
```

### Viral Wave Riding

```bash
# Generate trending designs with vibrant style
venv/bin/python app/main.py --topics 15 --focus trending --preset VIBRANT --no-webhook
```

### Premium Catalog Update

```bash
# Generate cinematic hero designs
venv/bin/python app/main.py --topics 5 --focus general --preset CINEMATIC --style-modifier "premium luxury aesthetic" --no-webhook
```

### Budget-Controlled Auto-Run

```bash
# Use 25% of daily credits on mixed strategy
venv/bin/python app/main.py --budget 25 --focus mixed --preset ILLUSTRATION --no-webhook
```

---

## Parameter Precedence

1. **Static (locked in code)**: modelId (Phoenix only), width (1024), height (1024), alchemy (true), guidance_scale (7), contrast (3.5)
2. **CLI controlled**: presetStyle (via `--preset`), focus mode (via `--focus`)
3. **Grok decides**: topic, prompt, separate_objects, tags
4. **Injected into all prompts**: style_modifier (via `--style-modifier`)

---

## File Outputs

**Generated images**: `/home/snakeyworm/leodesign/data/images/`
**Extracted objects**: `/home/snakeyworm/leodesign/data/images/objects_{design_id}/`
**Upscaled images**: `/home/snakeyworm/leodesign/data/upscaled/`
**Failed designs**: `/home/snakeyworm/leodesign/data/failed/`
**Database**: `/home/snakeyworm/leodesign/data/designs.db`

---

## Environment Variables

```bash
export LEONARDO_API_KEY="your-key-here"
export GROK_API_KEY="your-key-here"
export PRINTIFY_API_KEY="your-key-here"  # Optional
export NGROK_AUTH_TOKEN="your-token"     # Only if using webhooks
```

---

## Help

```bash
venv/bin/python app/main.py --help
```

---

## Troubleshooting

**"API keys validation failed"**
- Set `LEONARDO_API_KEY` and `GROK_API_KEY` environment variables

**"No objects detected"**
- Try `--preset ILLUSTRATION` for flatter lighting
- Check background is magenta RGB(255,0,255)

**Low object extraction rate (<70%)**
- Use `--preset ILLUSTRATION` or `--preset SKETCH`
- Add `--style-modifier "flat top-down view, no shadows"`

**Budget tracking issues**
- Check database: `sqlite3 data/designs.db "SELECT SUM(cost_credits) FROM designs WHERE created_at > date('now')"`

---

## Performance Tips

- **Use `--preset ILLUSTRATION`** for batch extraction (reduces shadow connections)
- **Use `--no-webhook`** for simplicity (no ngrok needed)
- **Batch extraction ROI**: 8+ objects = 84-90% cost savings
- **Review regularly**: `--review-only` prevents bad designs from upscaling
