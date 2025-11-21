#!/usr/bin/env python3
import argparse
import logging
import sys
from pathlib import Path
from typing import Optional
import threading
import time

from grok_client import GrokClient
from leonardo_client import LeonardoClient
from db import Database
from image_processor import ImageProcessor
from upscaler import Upscaler
from webhook import run_webhook_server, register_generation, setup_ngrok
from config import (
    LEONARDO_API_KEY,
    GROK_API_KEY,
    FAILED_DIR
)
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DesignAutomation:
    def __init__(self, use_ngrok: bool = True, ngrok_token: Optional[str] = None):
        self.grok = GrokClient()
        self.db = Database()
        self.processor = ImageProcessor()
        self.upscaler = Upscaler()

        self.webhook_url = None
        self.webhook_thread = None

        if use_ngrok:
            self._setup_ngrok_webhook(ngrok_token)

        self.leonardo = LeonardoClient(webhook_url=self.webhook_url)

    def _setup_ngrok_webhook(self, ngrok_token: Optional[str] = None) -> None:
        self.webhook_thread = threading.Thread(
            target=run_webhook_server,
            daemon=True
        )
        self.webhook_thread.start()
        logger.info("Webhook server starting...")
        time.sleep(2)

        try:
            public_url = setup_ngrok(ngrok_token)
            self.webhook_url = f"{public_url}/webhook/leonardo"

            print("\n" + "="*60)
            print("NGROK TUNNEL ACTIVE")
            print("="*60)
            print(f"Webhook URL: {self.webhook_url}")
            print("="*60 + "\n")

        except Exception as e:
            logger.error(f"ngrok setup failed: {e}")
            logger.error("Make sure NGROK_AUTH_TOKEN is set or pass --ngrok-token")
            raise

    def validate_api_keys(self) -> bool:
        if not LEONARDO_API_KEY:
            logger.error("LEONARDO_API_KEY not set")
            return False
        if not GROK_API_KEY:
            logger.error("GROK_API_KEY not set")
            return False
        return True

    def calculate_budget_limit(self, budget_percent: Optional[float]) -> Optional[int]:
        if budget_percent is None:
            return None

        user_info = self.leonardo.get_user_info()
        total_credits = user_info.get("tokenBalance", 0)
        daily_cost = self.db.get_daily_cost()

        allowed_credits = int(total_credits * budget_percent / 100)
        remaining = allowed_credits - daily_cost

        logger.info(f"Budget: {budget_percent}% of {total_credits} = {allowed_credits} credits")
        logger.info(f"Daily cost so far: {daily_cost} credits")
        logger.info(f"Remaining budget: {remaining} credits")

        return max(0, remaining)

    def generate_designs_polling(
        self,
        num_designs: int,
        focus_mode: str,
        style_modifier: str,
        budget_limit: Optional[int] = None
    ) -> None:
        from datetime import datetime
        from pathlib import Path
        from config import IMAGES_DIR

        logger.info("Requesting design specs from Grok...")
        try:
            design_specs = self.grok.generate_design_specs(
                num_designs=num_designs,
                focus_mode=focus_mode,
                style_modifier=style_modifier,
                budget_limit=budget_limit
            )
        except Exception as e:
            logger.error(f"Grok request failed: {e}")
            return

        logger.info(f"Received {len(design_specs)} design specs")

        generation_map = {}

        for idx, spec in enumerate(design_specs, 1):
            if budget_limit is not None and self.db.get_daily_cost() >= budget_limit:
                logger.warning("Budget limit reached, stopping")
                break

            logger.info(f"[{idx}/{len(design_specs)}] Submitting: {spec['topic']}")

            try:
                generation_id = self.leonardo.create_generation(spec)
                cost = self._estimate_cost(spec)

                generation_map[generation_id] = {
                    "spec": spec,
                    "topic": spec["topic"],
                    "tags": spec.get("tags", []),
                    "mode_used": focus_mode,
                    "cost_credits": cost,
                    "separate_objects": spec.get("separate_objects", False),
                    "prompt": spec["prompt"]
                }

                logger.info(f"Submitted: {generation_id} (est. {cost} credits)")

            except Exception as e:
                logger.error(f"Generation failed for {spec['topic']}: {e}")
                continue

        if not generation_map:
            logger.warning("No generations submitted")
            return

        logger.info(f"Polling {len(generation_map)} generations (2s interval)...")
        results = self.leonardo.wait_for_multiple_generations(list(generation_map.keys()), poll_interval=2.0)

        for generation_id, result in results.items():
            metadata = generation_map[generation_id]

            if result.get("status") != "COMPLETE":
                logger.error(f"Generation {generation_id} failed: {result.get('status')}")
                continue

            images = result.get("generated_images", [])
            if not images:
                logger.error(f"No images for {generation_id}")
                continue

            for idx, image_data in enumerate(images):
                image_url = image_data.get("url")
                if not image_url:
                    continue

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                topic_slug = metadata["topic"].replace(" ", "_")[:30]
                filename = f"{topic_slug}_{timestamp}_{idx}.png"
                filepath = IMAGES_DIR / filename

                try:
                    self.leonardo.download_image(image_url, str(filepath))
                    logger.info(f"Downloaded: {filepath}")

                    image_hash = self.processor.calculate_phash(str(filepath))

                    if self.db.hash_exists(image_hash):
                        logger.warning(f"Duplicate detected: {image_hash}")
                        filepath.unlink()
                        continue

                    existing_hashes = self.db.get_recent_hashes()
                    if self.processor.is_duplicate(image_hash, existing_hashes):
                        logger.warning(f"Similar design detected: {image_hash}")
                        filepath.unlink()
                        continue

                    design_id = self.db.insert_design(
                        image_hash=image_hash,
                        filepath=str(filepath),
                        topic=metadata["topic"],
                        tags=metadata["tags"],
                        mode_used=metadata["mode_used"],
                        cost_credits=metadata["cost_credits"],
                        status="pending",
                        separate_objects=metadata.get("separate_objects", False)
                    )

                    self.db.insert_generation_log(
                        design_id=design_id,
                        prompt=metadata["prompt"],
                        parameters=metadata["spec"]
                    )

                    if metadata.get("separate_objects"):
                        try:
                            object_paths = self.processor.extract_objects(
                                str(filepath),
                                IMAGES_DIR / f"objects_{design_id}",
                                f"{topic_slug}_{timestamp}"
                            )

                            for obj_path in object_paths:
                                self.db.insert_object(design_id, obj_path, approved=False)

                            logger.info(f"Extracted {len(object_paths)} objects from design {design_id}")
                        except Exception as e:
                            logger.error(f"Object extraction failed for {design_id}: {e}")

                except Exception as e:
                    logger.error(f"Processing failed for {generation_id}: {e}")

        logger.info("All generations processed")

    def generate_designs_webhook(
        self,
        num_designs: int,
        focus_mode: str,
        style_modifier: str,
        budget_limit: Optional[int] = None
    ) -> None:
        logger.info("Requesting design specs from Grok...")
        try:
            design_specs = self.grok.generate_design_specs(
                num_designs=num_designs,
                focus_mode=focus_mode,
                style_modifier=style_modifier,
                budget_limit=budget_limit
            )
        except Exception as e:
            logger.error(f"Grok request failed: {e}")
            return

        logger.info(f"Received {len(design_specs)} design specs")

        for idx, spec in enumerate(design_specs, 1):
            if budget_limit is not None and self.db.get_daily_cost() >= budget_limit:
                logger.warning("Budget limit reached, stopping")
                break

            logger.info(f"[{idx}/{len(design_specs)}] Generating: {spec['topic']}")

            try:
                generation_id = self.leonardo.create_generation(spec)

                cost = self._estimate_cost(spec)

                register_generation(generation_id, {
                    "topic": spec["topic"],
                    "tags": spec.get("tags", []),
                    "mode_used": focus_mode,
                    "cost_credits": cost,
                    "separate_objects": spec.get("separate_objects", False),
                    "prompt": spec["prompt"],
                    "parameters": spec
                })

                logger.info(f"Generation started: {generation_id} (est. {cost} credits)")

            except Exception as e:
                logger.error(f"Generation failed for {spec['topic']}: {e}")
                continue

        logger.info("All generations submitted")

    def _estimate_cost(self, spec: dict) -> int:
        base_cost = 3
        if spec.get("alchemy"):
            base_cost *= 4

        width = spec.get("width", 1024)
        height = spec.get("height", 1024)
        if width > 1024 or height > 1024:
            base_cost *= 2

        return base_cost * spec.get("num_images", 1)

    def review_pending_designs(self) -> None:
        pending = self.db.get_pending_designs()
        logger.info(f"Reviewing {len(pending)} pending designs")

        for design in pending:
            filepath = design["filepath"]
            separate_objects = design.get("separate_objects", False)

            if not Path(filepath).exists():
                logger.warning(f"File not found: {filepath}")
                continue

            try:
                topic = design.get("topic")

                if separate_objects:
                    # For cutout mode, skip reviewing the whole image
                    # Individual cutouts will be reviewed separately
                    logger.info(f"Cutout mode: skipping whole image review for {filepath}")
                    # Mark design as approved (cutouts will be reviewed individually)
                    self.db.update_design_status(design["id"], "approved")
                else:
                    # For non-cutout mode, review the whole image
                    approved = self.grok.review_image_quality(filepath, expected_topic=topic)

                    if approved:
                        self.db.update_design_status(design["id"], "approved")
                        logger.info(f"✓ APPROVED: {filepath}")
                        print(f"✓ APPROVED: {Path(filepath).name}")
                    else:
                        self.db.update_design_status(design["id"], "rejected")
                        logger.info(f"✗ REJECTED: {filepath}")
                        print(f"✗ REJECTED: {Path(filepath).name}")

                        failed_path = FAILED_DIR / Path(filepath).name
                        Path(filepath).rename(failed_path)

            except Exception as e:
                logger.error(f"Review failed for {filepath}: {e}")

    def review_pending_objects(self) -> None:
        # Ensure failed directory exists
        FAILED_DIR.mkdir(parents=True, exist_ok=True)

        # Get all objects that haven't been reviewed yet (approved=False)
        with self.db._get_conn() as conn:
            cursor = conn.execute(
                "SELECT id, design_id, object_path FROM objects WHERE approved = 0"
            )
            pending_objects = cursor.fetchall()

        logger.info(f"Reviewing {len(pending_objects)} pending object cutouts")

        for obj in pending_objects:
            obj_id, design_id, obj_path = obj

            if not Path(obj_path).exists():
                logger.warning(f"Object file not found: {obj_path}")
                continue

            try:
                # Get the topic for this design
                design = self.db.get_design_by_id(design_id)
                topic = design.get("topic") if design else None

                approved = self.grok.review_image_quality(obj_path, expected_topic=topic)

                if approved:
                    # Mark object as approved
                    with self.db._get_conn() as conn:
                        conn.execute("UPDATE objects SET approved = 1 WHERE id = ?", (obj_id,))
                    logger.info(f"✓ APPROVED OBJECT: {Path(obj_path).name}")
                    print(f"✓ APPROVED OBJECT: {Path(obj_path).name}")
                else:
                    # Move rejected object to failed folder
                    logger.info(f"✗ REJECTED OBJECT: {Path(obj_path).name}")
                    print(f"✗ REJECTED OBJECT: {Path(obj_path).name}")

                    failed_obj_path = FAILED_DIR / Path(obj_path).name
                    Path(obj_path).rename(failed_obj_path)

                    # Remove from database
                    with self.db._get_conn() as conn:
                        conn.execute("DELETE FROM objects WHERE id = ?", (obj_id,))

            except Exception as e:
                logger.error(f"Review failed for object {obj_path}: {e}")

    def upscale_approved_designs(self) -> None:
        approved = self.db.get_approved_designs()
        logger.info(f"Upscaling {len(approved)} approved designs")

        filepaths = [d["filepath"] for d in approved if Path(d["filepath"]).exists()]

        if not filepaths:
            logger.info("No files to upscale")
            return

        self.upscaler.batch_upscale(filepaths)

    def run_full_workflow(
        self,
        num_designs: int,
        focus_mode: str,
        style_modifier: str,
        budget_percent: Optional[float] = None,
        use_polling: bool = True
    ) -> None:
        if not self.validate_api_keys():
            logger.error("API keys validation failed")
            return

        budget_limit = self.calculate_budget_limit(budget_percent)

        if use_polling:
            self.generate_designs_polling(num_designs, focus_mode, style_modifier, budget_limit)
        else:
            self.generate_designs_webhook(num_designs, focus_mode, style_modifier, budget_limit)
            logger.info("Waiting for webhook callbacks (60s)...")
            time.sleep(60)

        self.review_pending_designs()
        self.review_pending_objects()

        self.upscale_approved_designs()

        logger.info("Workflow complete")


def parse_args():
    parser = argparse.ArgumentParser(description="Print-on-demand design automation")

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--topics", type=int, metavar="N", help="Generate N designs")
    group.add_argument("--budget", type=float, metavar="X", help="Use X%% of available credits")

    parser.add_argument(
        "--focus",
        choices=["trending", "niche", "general", "mixed", "none"],
        default="mixed",
        help="Design focus mode"
    )

    parser.add_argument(
        "--style-modifier",
        type=str,
        default="",
        help="Text to inject into every prompt (e.g. 'kawaii style', 'vintage 80s aesthetic', 'minimalist clean')"
    )

    parser.add_argument(
        "--ngrok-token",
        type=str,
        help="Ngrok auth token (or set NGROK_AUTH_TOKEN env var)"
    )

    parser.add_argument(
        "--no-webhook",
        action="store_true",
        help="Disable webhook mode (poll instead)"
    )

    parser.add_argument(
        "--review-only",
        action="store_true",
        help="Only review pending designs"
    )

    parser.add_argument(
        "--upscale-only",
        action="store_true",
        help="Only upscale approved designs"
    )

    return parser.parse_args()


def main():
    args = parse_args()

    use_polling = args.no_webhook
    use_ngrok = not args.no_webhook
    ngrok_token = args.ngrok_token or os.getenv("NGROK_AUTH_TOKEN")

    if use_polling:
        automation = DesignAutomation(use_ngrok=False, ngrok_token=None)
    else:
        automation = DesignAutomation(use_ngrok=use_ngrok, ngrok_token=ngrok_token)

    if args.review_only:
        automation.review_pending_designs()
        return

    if args.upscale_only:
        automation.upscale_approved_designs()
        return

    num_designs = args.topics if args.topics else 10
    budget_percent = args.budget if args.budget else None

    automation.run_full_workflow(
        num_designs=num_designs,
        focus_mode=args.focus,
        style_modifier=args.style_modifier,
        budget_percent=budget_percent,
        use_polling=use_polling
    )


if __name__ == "__main__":
    main()
