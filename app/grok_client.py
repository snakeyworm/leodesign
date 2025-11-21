import requests
from typing import Dict, Any, List, Optional
import json
import base64

from config import GROK_API_KEY, GROK_BASE_URL


class GrokClient:
    def __init__(self, api_key: str = GROK_API_KEY):
        self.api_key = api_key
        self.base_url = GROK_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    def _build_niche_emphasis(self) -> str:
        return """
NICHE STRATEGY - CRITICAL:
Multi-level niche discovery required:

1. MACRO NICHES (broad categories):
   - Pet owners (dogs, cats, exotic pets)
   - Fitness enthusiasts (yoga, CrossFit, running)
   - Gaming (retro, esports, tabletop)
   - Professional occupations (nurses, teachers, engineers)

2. MICRO NICHES (specific segments):
   - French Bulldog owners specifically
   - Pregnant yoga practitioners
   - Vintage Nintendo collectors
   - Pediatric ICU nurses

3. ULTRA-FINE NICHES (hyper-targeted):
   - Left-handed crochet enthusiasts
   - Sourdough bread bakers who hike
   - Cat owners who also play D&D
   - Plant-based bodybuilders over 40

DISCOVERY PROCESS:
- Cross-reference Reddit micro-communities (/r/breadit + /r/hiking)
- Pinterest long-tail searches (3-5 word phrases)
- Etsy category drilling (4+ levels deep)
- Google Trends rising queries (not just popular)
- TikTok subculture hashtags

NICHE VALIDATION:
- Search volume: 1K-50K/month (sweet spot)
- Competition: <500 listings on Printify/Etsy
- Community engagement: Active subreddit/Facebook group
- Price tolerance: Willing to pay $25+ for personalized item

NICHE COMBINATIONS:
- Hobby + Identity: "Vegan runner mom"
- Occupation + Interest: "Teacher who loves camping"
- Pet + Lifestyle: "Corgi owner minimalist"

AVOID:
- Oversaturated (generic cat/dog designs)
- Too broad (just "fitness" or "gaming")
- Dead trends (2023 fads)
"""

    def _build_focus_instructions(self, focus: str) -> str:
        instructions = {
            "trending": "Viral topics from last 48 hours. Reddit front page, Twitter trending, TikTok sounds. High volume, quick saturation window.",
            "niche": f"PRIORITIZE ULTRA-FINE NICHES. Drill 4+ levels deep. Cross-reference communities. Validate low competition + active engagement. {self._build_niche_emphasis()}",
            "general": "Evergreen designs with 5+ year lifespan. Holidays, universal humor, classic aesthetics. Proven sellers.",
            "mixed": f"Blend all approaches: 40% niche-focused, 30% trending, 30% evergreen. {self._build_niche_emphasis()}",
            "none": "No specific strategy. Generate based on style_modifier and general POD profitability."
        }
        return instructions.get(focus, instructions["mixed"])


    def generate_design_specs(
        self,
        num_designs: int,
        focus_mode: str,
        style_modifier: str,
        budget_limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        focus_instr = self._build_focus_instructions(focus_mode)

        if focus_mode == "none" and style_modifier:
            style_modifier_instr = f"TOPIC SPECIFICATION: Generate all designs about this topic: \"{style_modifier}\""
        elif style_modifier:
            style_modifier_instr = f"STYLE MODIFIER - You MUST append this EXACT text to the end of every prompt you generate: \"{style_modifier}\""
        else:
            style_modifier_instr = ""

        prompt = f"""ROLE: Generate print-on-demand designs via Leonardo API

WORKFLOW:
1. Search trends (Reddit, Pinterest, Google Trends, Etsy) based on focus mode
2. Design for profit on Printify
3. Output {num_designs} design specs

FOCUS MODE: {focus_mode}
{focus_instr}

{style_modifier_instr}

CONSTRAINTS:
- No copyrighted IP, no NSFW
- Dimensions divisible by 8

DESIGN TYPES - Choose intelligently per topic:

1. CUTOUT MODE (separate_objects=1):
   When topic can be represented as MULTIPLE DISTINCT ITEMS that would work as individual stickers/graphics.

   PROMPT STRUCTURE: "9 different [category items]: [item 1], [item 2], [item 3]... well-spaced with clear gaps between each object, pure flat solid bright magenta background RGB(255,0,255), no pink or purple, no text, no words, no letters"

   KEY CHARACTERISTICS:
   - Exactly 9 separate individual objects with significant spacing between them
   - Pure flat magenta background only
   - NO lines, NO borders, NO frames, NO separators between objects
   - Each object is complete and independent (not interacting with others)
   - Objects are enumerated/listed in prompt
   - MUST use bright magenta background RGB(255,0,255)
   - Objects cannot contain magenta/pink/purple colors
   - ABSOLUTELY NO TEXT/WORDS/LETTERS in the image

   CORRECT STRUCTURE: List of distinct items with magenta background and no text
   WRONG STRUCTURE: "a [person/character] with [items]" or "[scene description]"

2. UNIFIED DESIGN MODE (separate_objects=0):
   When topic is best represented as SINGLE COHESIVE ARTWORK, CHARACTER, or SCENE.

   PROMPT STRUCTURE: Standard scene/artwork description with any background

   KEY CHARACTERISTICS:
   - Single integrated design/composition
   - Elements interact or form unified whole
   - Narrative or atmospheric
   - Any background color allowed
   - Can use pink/purple/magenta freely

DECISION CRITERIA:
- Can topic be broken into list of distinct objects? → separate_objects=1
- Is topic inherently a scene/character/composition? → separate_objects=0
- When uncertain, prefer separate_objects=1 (better POD conversion)

PARAMETERS YOU CONTROL:
- topic: The niche/trend you discovered
- prompt: Design description following format above
- separate_objects: 1 for cutouts, 0 for unified design
- width: Image width (divisible by 8, typically 1024)
- height: Image height (divisible by 8, typically 1024)
- guidance_scale: Prompt adherence (1-15, recommend 7)
- tags: Array of relevant tags

COMPRESSED OUTPUT FORMAT - Return array of arrays (exactly {num_designs} items):
[
  ["topic", "prompt text", separate_objects, width, height, guidance_scale, ["tag1", "tag2"]],
  ...
]

Position order: [topic, prompt, separate_objects, width, height, guidance_scale, tags]

Return ONLY the JSON array, no explanation."""

        payload = {
            "model": "grok-2-1212",
            "messages": [
                {"role": "system", "content": "You are a print-on-demand design strategist. Output valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.8,
            "max_tokens": 4000
        }

        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=self.headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

        compressed = json.loads(content)

        # Decompress: [topic, prompt, separate_objects, width, height, guidance_scale, tags]
        decompressed = []
        PHOENIX_MODEL_ID = "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3"

        for item in compressed:
            decompressed.append({
                "topic": item[0],
                "prompt": item[1],
                "separate_objects": bool(item[2]),
                "modelId": PHOENIX_MODEL_ID,
                "width": item[3],
                "height": item[4],
                "num_images": 1,
                "alchemy": True,
                "presetStyle": "NONE",
                "guidance_scale": item[5],
                "tags": item[6]
            })

        return decompressed

    def review_image_quality(self, image_path: str, expected_topic: str = None) -> bool:
        topic_context = ""
        if expected_topic:
            topic_context = f"\nEXPECTED TOPIC: {expected_topic}\n"

        prompt = f"""Review this print-on-demand design. Only reject if it has serious issues.
{topic_context}
REJECT ONLY IF:
- Copyrighted characters (Mario, Pokemon, Disney, Marvel, DC, recognizable anime characters, brand logos)
- Trademarked content or brand names visible
- NSFW or inappropriate content
- Text visible (unless topic specifically requires text)
- Severely distorted or obviously broken rendering
- Completely unrelated to the topic above

APPROVE IF:
- Design looks clean and usable for print
- Reasonably matches the topic
- No copyright issues
- Acceptable quality

Be lenient with minor imperfections. The goal is commercial viability, not perfection.

OUTPUT: Single word only - "APPROVED" or "REJECTED"."""

        # Read and encode image as base64
        with open(image_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')

        # Determine image type
        if image_path.endswith('.png'):
            mime_type = "image/png"
        elif image_path.endswith('.jpg') or image_path.endswith('.jpeg'):
            mime_type = "image/jpeg"
        else:
            mime_type = "image/png"

        data_url = f"data:{mime_type};base64,{image_data}"

        payload = {
            "model": "grok-2-vision-1212",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": data_url}}
                    ]
                }
            ],
            "temperature": 0.3,
            "max_tokens": 500
        }

        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=self.headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        content_clean = content.strip().upper()

        # Parse response
        if "APPROVED" in content_clean:
            return True
        elif "REJECTED" in content_clean:
            return False
        else:
            # Log unexpected response
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Unexpected vision response: {content}")
            return False
