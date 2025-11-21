# Leonardo Preset Styles Guide

## Available Preset Styles

Phoenix model supports multiple preset styles via `--preset` CLI argument.

### DYNAMIC (Default - Recommended)

**What it does**: Balanced, versatile style with artistic variety
**Best for**: Most POD designs, general catalog
**Characteristics**:
- Natural lighting and shadows
- Photorealistic rendering
- Artistic interpretation of prompt
- Good detail and texture
- Balanced between creativity and accuracy

**Example output**: Kitchen utensils with realistic shadows, coffee shop logos with natural styling

**Use when**: No specific style needed, want high-quality varied designs

---

### CINEMATIC

**What it does**: Movie-like dramatic presentation
**Best for**: Epic designs, hero products, feature graphics
**Characteristics**:
- Dramatic lighting (rim lights, spotlights)
- High contrast
- Depth of field effects
- Moody atmospheric rendering
- Film-like color grading

**Example output**: Product shots with spotlight effects, dramatic hero designs

**Use when**: Premium/featured products, want "wow factor"

---

### CREATIVE

**What it does**: Maximum artistic freedom and interpretation
**Best for**: Abstract designs, artistic prints, unique aesthetics
**Characteristics**:
- Bold artistic choices
- Less literal interpretation
- Experimental compositions
- Unexpected color palettes
- More "designed" than "realistic"

**Example output**: Abstract art prints, stylized graphics, artistic interpretations

**Use when**: Want surprising/unique results, artistic catalog sections

---

### VIBRANT

**What it does**: High saturation, bold punchy colors
**Best for**: Eye-catching designs, youth market, energetic products
**Characteristics**:
- Increased color saturation
- Bold bright palettes
- High energy feel
- Pop art influences
- Attention-grabbing

**Example output**: Bright colorful characters, neon-style designs, bold graphics

**Use when**: Target younger demographics, want shelf-popping designs

---

### ILLUSTRATION

**What it does**: Flat illustration style, less photorealistic
**Best for**: Vector-style designs, clean graphics, minimal shadows
**Characteristics**:
- Flat lighting
- Minimal shadows
- Illustration/vector aesthetic
- Clean edges
- Less dimensional depth

**Example output**: Flat-design icons, minimalist graphics, clean kawaii characters

**Use when**: Want clean cutouts, avoid shadow separation issues, vector-style catalog

---

### SKETCH

**What it does**: Hand-drawn pencil/sketch aesthetic
**Best for**: Artistic prints, sketch-style products, hand-made feel
**Characteristics**:
- Pencil drawing appearance
- Sketch lines and hatching
- Less polished/more organic
- Artistic hand-drawn feel
- Black and white or minimal color

**Example output**: Sketch portraits, hand-drawn illustrations, artistic line work

**Use when**: Want hand-made aesthetic, artistic prints, sketch-style catalog

---

### NONE

**What it does**: No preset applied, pure model output
**Best for**: Maximum control via prompt, testing, specific use cases
**Characteristics**:
- Phoenix's default behavior
- Prompt has full control
- No style modifiers applied
- Most predictable results

**Example output**: Depends entirely on prompt

**Use when**: Want baseline results, testing prompts, maximum prompt control

---

## CLI Usage

```bash
# Default (DYNAMIC)
venv/bin/python app/main.py --topics 10 --focus niche

# Cinematic dramatic style
venv/bin/python app/main.py --topics 5 --focus trending --preset CINEMATIC

# Flat illustration style (better for object extraction)
venv/bin/python app/main.py --topics 10 --focus niche --preset ILLUSTRATION

# High saturation vibrant
venv/bin/python app/main.py --topics 5 --preset VIBRANT

# Sketch style
venv/bin/python app/main.py --topics 3 --preset SKETCH
```

---

## Recommended Presets by Use Case

### Multi-Object Batch Extraction
**Best**: `ILLUSTRATION` or `NONE`
- Flat lighting reduces shadow connections
- Cleaner object separation
- Easier background removal

**Avoid**: `DYNAMIC`, `CINEMATIC`
- Photorealistic shadows connect objects
- Harder to separate individual items

### Single Unified Designs
**Best**: `DYNAMIC` (default)
- Professional quality
- Natural appearance
- Versatile for all products

**Alternative**: `CINEMATIC` for premium hero products

### Youth/Trendy Market
**Best**: `VIBRANT`
- Eye-catching colors
- Modern aesthetic
- High energy

### Artistic/Premium Catalog
**Best**: `CREATIVE` or `SKETCH`
- Unique artistic appeal
- Higher perceived value
- Differentiated from mass market

### Professional/Corporate
**Best**: `DYNAMIC` or `NONE`
- Clean professional look
- Predictable results
- Safe choices

---

## Combining with Style Modifier

You can combine preset styles with `--style-modifier` for fine control:

```bash
# VIBRANT preset + kawaii modifier
venv/bin/python app/main.py --topics 10 --preset VIBRANT --style-modifier "cute kawaii aesthetic"

# CINEMATIC preset + vintage modifier
venv/bin/python app/main.py --topics 5 --preset CINEMATIC --style-modifier "retro 1980s aesthetic"

# ILLUSTRATION preset + minimalist modifier
venv/bin/python app/main.py --topics 8 --preset ILLUSTRATION --style-modifier "clean minimalist design"
```

**Style modifier** = Text injected into every prompt Grok generates
**Preset style** = Phoenix rendering mode

Both work together:
- Preset controls HOW Phoenix renders
- Style modifier controls WHAT Phoenix renders

---

## Performance Notes

**Shadow Separation Test Results**:
- **DYNAMIC**: 9/12 objects separated (photorealistic shadows)
- **ILLUSTRATION**: 8/9 objects separated (flatter lighting)
- **CINEMATIC**: Likely worse (dramatic shadows)
- **VIBRANT**: Similar to DYNAMIC
- **SKETCH**: Likely best (no photorealistic shadows)

**Recommendation for batch extraction**: Use `ILLUSTRATION` or `SKETCH` for maximum separation success.

---

## Current System Default

**Locked in code**: `DYNAMIC`

To change default, update `/home/snakeyworm/leodesign/app/main.py:392`:
```python
parser.add_argument(
    "--preset",
    choices=["DYNAMIC", "CINEMATIC", "CREATIVE", "VIBRANT", "ILLUSTRATION", "SKETCH", "NONE"],
    default="ILLUSTRATION",  # Change this
    help="Leonardo preset style mode"
)
```

**Recommended default for batch-heavy workflow**: `ILLUSTRATION`
**Recommended default for single-design workflow**: `DYNAMIC`
