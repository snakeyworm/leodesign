# Grok Model Selection - Current Behavior Analysis

**Date**: November 19, 2025

---

## 🔍 Current Logic (What's in the Prompt)

### Stated Rules
```
CRITICAL MODEL SELECTION RULES:
1. IF separate_objects=true → MUST use Kino XL, Lightning XL, Vision XL, or AlbedoBase XL (NOT Phoenix)
2. IF transparency needed → MUST use Kino XL, Lightning XL, Vision XL, or AlbedoBase XL (NOT Phoenix)
3. Phoenix ONLY for single unified designs with solid backgrounds
4. Default for multi-object: Kino XL
```

### Template Example
```json
{
  "modelId": "aa77f04e-3eec-4034-9c07-d0f619684628",  // Hardcoded Kino XL
  "separate_objects": true,
  "transparency": "foreground_only"
}
```

---

## 🧪 Actual Behavior (Test Results)

### Test 1: Niche/Illustration Focus
**Request**: 2 designs, niche mode, illustration style

**Result**:
```
[1] Sourdough bread bakers who hike
    Model: Phoenix ❌ (WRONG!)
    separate_objects: true
    transparency: foreground_only

[2] Cat owners who also play D&D
    Model: Phoenix ❌ (WRONG!)
    separate_objects: true
    transparency: foreground_only
```

**Analysis**: Grok chose Phoenix despite `separate_objects=true` and `transparency="foreground_only"`. Violates rules 1 & 2.

### Test 2: Mixed Focus
**Request**: 3 designs, mixed mode, no style bias

**Result**:
```
[1] Vegan runner mom
    Model: Kino XL ✓ (CORRECT)
    separate_objects: true
    transparency: foreground_only

[2] Cat owners who also play D&D
    Model: Kino XL ✓ (CORRECT)
    separate_objects: true
    transparency: foreground_only

[3] Plant-based bodybuilders over 40
    Model: Kino XL ✓ (CORRECT)
    separate_objects: true
    transparency: foreground_only
```

**Analysis**: Grok correctly chose Kino XL for all designs.

---

## 📊 Pattern Analysis

### Key Findings

1. **One model per request batch**
   - Grok picks ONE model and uses it for ALL designs in that batch
   - Does NOT vary per-design within a single request
   - Picks Phoenix for entire batch OR Kino XL for entire batch

2. **Inconsistent rule following**
   - Sometimes violates rules (Test 1: Phoenix with transparency)
   - Sometimes follows rules (Test 2: Kino XL with transparency)
   - No clear pattern for when it chooses which

3. **Style bias influence**
   - `style_bias="illustration"` → chose Phoenix (wrong)
   - `style_bias="none"` → chose Kino XL (correct)
   - May be prioritizing style match over transparency compatibility

4. **Template influence**
   - Template shows Kino XL hardcoded
   - When Grok "copies template" → correct
   - When Grok "thinks for itself" → sometimes wrong

---

## ⚠️ The Problem

**Current state**: Unreliable, inconsistent model selection

**Risk**:
- ~50% of batches may use Phoenix with transparency parameters
- Leonardo API rejects → transparency filtered out
- Multi-object extraction fails
- Batch strategy defeated

**Root cause**:
- Rules not enforced strictly enough
- "Choose best" instruction conflicts with hard rules
- Template hardcoded value confuses rather than guides
- Grok interprets "versatile" Phoenix as suitable for everything

---

## 💡 Solution Options

### Option 1: Force Kino XL Always (SIMPLE)
```python
# In Grok prompt:
MANDATORY: Always use Kino XL (aa77f04e-3eec-4034-9c07-d0f619684628) for ALL designs.
Never use Phoenix. This ensures transparency support.
```

**Pros**:
- 100% reliable
- Always works with transparency
- Simple, no decisions needed

**Cons**:
- Can't use Phoenix's higher quality (9/10 vs 7/10)
- Can't optimize per-design type
- Wastes Phoenix's capabilities

### Option 2: User Chooses Model Strategy (EXPLICIT)
```bash
python main.py --topics 10 --model-strategy batch  # Always Kino XL
python main.py --topics 10 --model-strategy quality  # Always Phoenix
python main.py --topics 10 --model-strategy auto  # Let Grok decide
```

**Pros**:
- User control
- Clear expectations
- Can optimize for use case

**Cons**:
- More CLI complexity
- User needs to understand tradeoffs
- Requires code changes

### Option 3: Improve Grok Prompt (COMPLEX)
```
ABSOLUTE REQUIREMENT - NO EXCEPTIONS:
When separate_objects=true OR transparency needed:
  modelId MUST be "aa77f04e-3eec-4034-9c07-d0f619684628" (Kino XL)
  DO NOT use Phoenix under any circumstances

When separate_objects=false AND no transparency:
  modelId can be "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3" (Phoenix)
```

**Pros**:
- Allows Grok to vary
- Uses Phoenix when appropriate
- Optimal model per design

**Cons**:
- Already tried this, still unreliable
- LLMs don't always follow strict rules
- May need multiple iterations to get right

### Option 4: Post-Process Fix (DEFENSIVE)
```python
# After Grok generates specs:
for spec in specs:
    if spec.get('separate_objects') or spec.get('transparency'):
        spec['modelId'] = KINO_XL_ID  # Force override
```

**Pros**:
- 100% reliable
- Defensive programming
- Grok can still suggest, we enforce

**Cons**:
- Undermines Grok's intelligence
- Extra processing step
- Defeats purpose of AI selection

---

## 📈 Current Production Impact

### Database Evidence

From `generation_log`:
```
Design 1: Lightning XL (manual test)
Design 2: Phoenix (Grok chose wrong - failed with transparency)
Design 3: Phoenix (Grok chose wrong - failed with transparency)
```

2 out of 3 Grok-generated designs used wrong model.

**Success rate**: ~33% (1/3 correct)

---

## 🎯 My Recommendation

### Immediate Fix: **Option 4 (Post-Process Override)**

**Why**:
- Guarantees reliability RIGHT NOW
- Zero user impact
- Simple 3-line code change
- Lets Grok suggest, we enforce safety

**Implementation**:
```python
# In main.py or leonardo_client.py
def ensure_transparency_compatible(spec: Dict) -> Dict:
    if spec.get('separate_objects') or spec.get('transparency'):
        # Force Kino XL for transparency compatibility
        spec['modelId'] = "aa77f04e-3eec-4034-9c07-d0f619684628"
    return spec
```

### Long-term: **Option 2 (User Strategy Choice)**

Add CLI flag for power users who want Phoenix quality for single designs:
```bash
--batch-strategy     # Force Kino XL (multi-object optimized)
--quality-strategy   # Force Phoenix (single hero designs)
--auto-strategy      # Let Grok decide (current, unreliable)
```

---

## 📋 Summary

| Aspect | Current State |
|--------|---------------|
| **Model variation** | One per batch, no per-design variation |
| **Rule compliance** | ~33-50% reliable |
| **Risk** | High - transparency failures common |
| **Recommendation** | Force Kino XL for all batch designs |
| **Quality tradeoff** | Accept 7/10 vs 9/10 for reliability |

**Bottom line**: Grok doesn't reliably choose correct models. Need to enforce compatibility at code level until Grok prompt can be perfected.
