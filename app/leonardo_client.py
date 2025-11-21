import requests
from typing import Dict, Any, List, Optional
import time
import logging

from config import LEONARDO_API_KEY, LEONARDO_BASE_URL, MAX_CONCURRENT_REQUESTS

logger = logging.getLogger(__name__)


class LeonardoClient:
    def __init__(self, api_key: str = LEONARDO_API_KEY, webhook_url: Optional[str] = None):
        self.api_key = api_key
        self.base_url = LEONARDO_BASE_URL
        self.webhook_url = webhook_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        self.active_requests = 0
        self.models_cache: Optional[List[Dict[str, Any]]] = None

    def list_platform_models(self) -> List[Dict[str, Any]]:
        if self.models_cache:
            return self.models_cache

        response = requests.get(
            f"{self.base_url}/platformModels",
            headers=self.headers,
            timeout=30
        )
        response.raise_for_status()

        self.models_cache = response.json().get("custom_models", [])
        return self.models_cache

    def get_model_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        models = self.list_platform_models()
        for model in models:
            if name.lower() in model.get("name", "").lower():
                return model
        return None

    def create_generation(self, spec: Dict[str, Any]) -> str:
        while self.active_requests >= MAX_CONCURRENT_REQUESTS:
            time.sleep(1)

        PHOENIX_MODEL_ID = "de7d3faf-762f-48e0-b3b7-9d0ac3a3fcf3"
        if spec["modelId"] != PHOENIX_MODEL_ID:
            logger.warning(f"Non-Phoenix model rejected: {spec['modelId']}. Forcing Phoenix.")
            spec["modelId"] = PHOENIX_MODEL_ID

        payload = {
            "modelId": spec["modelId"],
            "prompt": spec["prompt"],
            "width": spec["width"],
            "height": spec["height"],
            "num_images": spec.get("num_images", 1)
        }

        if spec.get("alchemy"):
            payload["alchemy"] = True

        if spec.get("presetStyle") and spec["presetStyle"] != "NONE":
            payload["presetStyle"] = spec["presetStyle"]

        if spec.get("guidance_scale"):
            payload["guidance_scale"] = spec["guidance_scale"]

        if spec.get("contrast"):
            payload["contrast"] = spec["contrast"]

        if self.webhook_url:
            payload["webhook"] = self.webhook_url

        response = requests.post(
            f"{self.base_url}/generations",
            headers=self.headers,
            json=payload,
            timeout=30
        )

        if response.status_code != 200:
            error_msg = f"Leonardo API error: {response.status_code} - {response.text}"
            logger.error(f"Payload that failed: {payload}")
            raise Exception(error_msg)

        response.raise_for_status()

        self.active_requests += 1
        data = response.json()
        return data["sdGenerationJob"]["generationId"]

    def get_generation_status(self, generation_id: str) -> Dict[str, Any]:
        response = requests.get(
            f"{self.base_url}/generations/{generation_id}",
            headers=self.headers,
            timeout=30
        )
        response.raise_for_status()
        return response.json()["generations_by_pk"]

    def wait_for_generation(self, generation_id: str, max_wait: int = 300, poll_interval: float = 2.0) -> Dict[str, Any]:
        start = time.time()
        while time.time() - start < max_wait:
            status = self.get_generation_status(generation_id)
            if status["status"] == "COMPLETE":
                self.active_requests = max(0, self.active_requests - 1)
                return status
            elif status["status"] == "FAILED":
                self.active_requests = max(0, self.active_requests - 1)
                raise Exception(f"Generation failed: {status.get('error')}")
            time.sleep(poll_interval)

        raise TimeoutError(f"Generation {generation_id} timed out")

    def wait_for_multiple_generations(self, generation_ids: List[str], max_wait: int = 300, poll_interval: float = 2.0) -> Dict[str, Dict[str, Any]]:
        start = time.time()
        pending = set(generation_ids)
        results = {}

        while pending and (time.time() - start < max_wait):
            for gen_id in list(pending):
                try:
                    status = self.get_generation_status(gen_id)
                    if status["status"] == "COMPLETE":
                        results[gen_id] = status
                        pending.remove(gen_id)
                        self.active_requests = max(0, self.active_requests - 1)
                    elif status["status"] == "FAILED":
                        results[gen_id] = status
                        pending.remove(gen_id)
                        self.active_requests = max(0, self.active_requests - 1)
                except Exception as e:
                    results[gen_id] = {"status": "ERROR", "error": str(e)}
                    pending.remove(gen_id)

            if pending:
                time.sleep(poll_interval)

        for gen_id in pending:
            results[gen_id] = {"status": "TIMEOUT", "error": "Generation timed out"}

        return results

    def get_user_info(self) -> Dict[str, Any]:
        response = requests.get(
            f"{self.base_url}/me",
            headers=self.headers,
            timeout=30
        )
        response.raise_for_status()
        return response.json()["user_details"][0]

    def download_image(self, url: str, filepath: str) -> None:
        response = requests.get(url, timeout=60)
        response.raise_for_status()

        with open(filepath, "wb") as f:
            f.write(response.content)
