# Phoenix-Only Configuration

## Summary

System now **exclusively uses Phoenix model** with locked parameters. Grok only controls creative aspects (prompt, topic, tags, batch vs single).

## Confirmed Settings

✅ **No fallback logic** exists in codebase
✅ **Phoenix-only enforcement** in `/home/snakeyworm/leodesign/app/leonardo_client.py:48-51`
✅ **No free models** - Leonardo API has no free tier models
✅ **Step count** - Not controllable (Leonardo auto-sets `inferenceSteps: 12`)

## API Parameters

### STATIC (Hard-coded - Grok cannot change):

```json
{
  "modelId": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
  "width": 1024,
  "height": 1024,
  "num_images": 1,
  "alchemy": true,
  "presetStyle": "DYNAMIC",
  "guidance_scale": 7,
  "contrast": 3.5
}
```

### VARIABLE (Grok controls):

```json
{
  "topic": "string - the niche/trend",
  "prompt": "string - design description",
  "separate_objects": "boolean - batch extraction vs single design",
  "tags": ["array", "of", "strings"]
}
```

## What Each Parameter Does

**modelId**: Phoenix model UUID (de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3)
- Best quality for POD designs
- Generates 8-12 objects per batch
- Only model allowed in system

**width/height**: 1024×1024 pixels
- Standard resolution
- Will be upscaled 4× to 4096×4096 via Real-ESRGAN
- Divisible by 8 (Leonardo requirement)

**num_images**: 1 per generation
- One image per API request
- Multiple objects extracted from that one image (if `separate_objects=true`)

**alchemy**: true
- Premium quality enhancement
- 4× cost (12 credits vs 3 base)
- Worth it for commercial POD quality

**presetStyle: DYNAMIC**
- Allows variety within generation
- Phoenix interprets prompt with artistic flexibility
- NOT random - responds to prompt keywords
- Good for diverse POD catalog

**guidance_scale**: 7
- How strictly Phoenix follows prompt
- Range: 1-20 (no alchemy), 2-30 (with alchemy)
- 7 = balanced between creativity and accuracy

**contrast**: 3.5
- Visual contrast enhancement
- Higher = more dramatic
- 3.5 = balanced for POD designs

**inferenceSteps**: NOT controllable
- Leonardo auto-sets (typically 12 for Phoenix)
- Read-only parameter in API response
- Cannot be overridden

## Cost Per Generation

**Phoenix + Alchemy**: 12 credits
- Standard generation: 12 credits
- Batch with 10 objects: 1.2 credits per object
- Individual 10 objects: 120 credits
- **Savings: 90%**

## Safety Enforcement

`leonardo_client.py:48-51` validates model choice:
```python
PHOENIX_MODEL_ID = "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3"
if spec["modelId"] != PHOENIX_MODEL_ID:
    logger.warning(f"Non-Phoenix model rejected: {spec['modelId']}. Forcing Phoenix.")
    spec["modelId"] = PHOENIX_MODEL_ID
```

Even if Grok tries to use Kino XL or another model, it will be overridden to Phoenix.

## Updated Files

1. `/home/snakeyworm/leodesign/app/grok_client.py:118-171`
   - Removed all model options except Phoenix
   - Documented static vs variable parameters
   - Locked example specs to Phoenix-only

2. `/home/snakeyworm/leodesign/app/leonardo_client.py:48-51`
   - Added Phoenix enforcement validation
   - Removed transparency parameter handling (not needed with magenta background)

## Workflow

1. **Grok discovers niche** → generates `topic`, `prompt`, `tags`
2. **Grok decides batch vs single** → sets `separate_objects`
3. **Static config applied** → Phoenix, 1024×1024, Alchemy, DYNAMIC preset
4. **Leonardo generates** → ~12 credits per image
5. **If `separate_objects=true`**:
   - Extract 8-12 objects via color-key (magenta background)
   - Each object becomes transparent PNG
6. **Grok vision reviews** each object → approve/reject
7. **Approved objects upscaled** → 4× to 4096×4096
8. **Upload to Printify** → ready for sale

No free model fallback. No alternative models. Phoenix only.
