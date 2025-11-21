# Preset Style Locked to NONE

## What Changed

**Removed**: `--preset` CLI argument (was: DYNAMIC, CINEMATIC, CREATIVE, VIBRANT, ILLUSTRATION, SKETCH, NONE)

**Locked**: `presetStyle: "NONE"` as static parameter in all generations

## What This Means

### Before (with presetStyle: "DYNAMIC"):
```json
{
  "modelId": "Phoenix",
  "prompt": "cute kawaii office supplies...",
  "presetStyle": "DYNAMIC"
}
```
Leonardo would:
- Inject "balanced natural lighting" keywords
- Apply preset-specific parameter tweaks
- Possibly post-process with style filters

### Now (with presetStyle: "NONE"):
```json
{
  "modelId": "Phoenix",
  "prompt": "cute kawaii office supplies...",
  "presetStyle": "NONE"
}
```
Leonardo will:
- **Pure Phoenix model output**
- **No style injection or modifications**
- **Prompt has full control**
- Model interprets prompt literally without preset bias

## Benefits

1. **Maximum prompt control** - Your prompt (and `--style-modifier`) has complete control
2. **Predictable results** - No hidden preset modifications
3. **Cleaner baseline** - See what Phoenix actually does without Leonardo's abstractions
4. **More deterministic** - Same prompt = more consistent results

## Drawbacks

1. **Need explicit prompting** - Must include style keywords yourself
2. **No preset shortcuts** - Can't rely on "CINEMATIC" to add dramatic lighting automatically

## How to Achieve Previous Preset Effects

Use `--style-modifier` to inject what presets used to add:

### DYNAMIC equivalent:
```bash
--style-modifier "balanced natural lighting, photorealistic rendering"
```

### CINEMATIC equivalent:
```bash
--style-modifier "dramatic cinematic lighting, high contrast, film-like presentation, moody atmosphere"
```

### VIBRANT equivalent:
```bash
--style-modifier "vibrant saturated colors, bold bright palette, high energy"
```

### ILLUSTRATION equivalent:
```bash
--style-modifier "flat illustration style, minimal shadows, clean vector aesthetic"
```

### SKETCH equivalent:
```bash
--style-modifier "hand-drawn pencil sketch, artistic line work, sketch aesthetic"
```

## Updated CLI

**Old:**
```bash
venv/bin/python app/main.py --topics 10 --focus niche --preset ILLUSTRATION
```

**New:**
```bash
# Pure Phoenix (no style modifier)
venv/bin/python app/main.py --topics 10 --focus niche

# With style modifier (replaces preset)
venv/bin/python app/main.py --topics 10 --focus niche --style-modifier "flat illustration style, minimal shadows"
```

## What to Expect

Phoenix with `presetStyle: "NONE"` will likely:
- Be more literal in prompt interpretation
- Have neutral/balanced default rendering
- Require more explicit style direction in prompts
- Produce results similar to base SDXL behavior

**Recommendation**: Test with and without `--style-modifier` to see pure Phoenix output vs styled output.

## Files Modified

1. `/home/snakeyworm/leodesign/app/main.py`
   - Removed `--preset` argument
   - Removed `preset_style` parameter from all methods

2. `/home/snakeyworm/leodesign/app/grok_client.py`
   - Locked `presetStyle: "NONE"` in static parameters
   - Removed `preset_style` parameter
   - Updated example JSON

## Testing Pure Phoenix

```bash
# Pure Phoenix, no modifiers
venv/bin/python app/main.py --topics 3 --focus niche

# Compare with style modifier
venv/bin/python app/main.py --topics 3 --focus niche --style-modifier "vibrant cartoon style"
```

This will show you exactly what Phoenix does by itself vs with your style guidance.
