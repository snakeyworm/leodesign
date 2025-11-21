import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = DATA_DIR / "images"
UPSCALED_DIR = DATA_DIR / "upscaled"
FAILED_DIR = DATA_DIR / "failed"
DB_PATH = DATA_DIR / "designs.db"

LEONARDO_API_KEY = os.getenv("LEONARDO_API_KEY", "")
GROK_API_KEY = os.getenv("GROK_API_KEY", "")
PRINTIFY_API_KEY = os.getenv("PRINTIFY_API_KEY", "")

LEONARDO_BASE_URL = "https://cloud.leonardo.ai/api/rest/v1"
GROK_BASE_URL = "https://api.x.ai/v1"

WEBHOOK_PORT = 5000
WEBHOOK_HOST = "0.0.0.0"

MAX_CONCURRENT_REQUESTS = 10
DUPLICATE_THRESHOLD = 0.90
DAYS_LOOKBACK = 7
BATCH_WRITE_SIZE = 20

UPSCALE_FACTOR = 4
TARGET_TSHIRT_SIZE = (4500, 5400)
TARGET_MUG_SIZE = (2475, 2475)

EXTRACTION_BG_COLOR = (255, 0, 255)  # Bright magenta
COLOR_TOLERANCE = 10

MODEL_IDS = {
    "phoenix": "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3",
    "kino_xl": "aa77f04e-3eec-4034-9c07-d0f619684628",
    "lightning_xl": "b24e16ff-06e3-43eb-8d33-4416c2d75876"
}
