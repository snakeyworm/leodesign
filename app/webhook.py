from flask import Flask, request, jsonify
from pathlib import Path
from typing import Dict, Any, Optional
import logging
from datetime import datetime
import json
import os

from pyngrok import ngrok

from config import WEBHOOK_PORT, WEBHOOK_HOST, IMAGES_DIR
from leonardo_client import LeonardoClient
from image_processor import ImageProcessor
from db import Database

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

leonardo = LeonardoClient()
processor = ImageProcessor()
db = Database()

pending_generations: Dict[str, Dict[str, Any]] = {}
ngrok_tunnel = None


def register_generation(generation_id: str, metadata: Dict[str, Any]) -> None:
    pending_generations[generation_id] = metadata


def setup_ngrok(auth_token: Optional[str] = None) -> str:
    global ngrok_tunnel

    if auth_token:
        ngrok.set_auth_token(auth_token)
    elif os.getenv("NGROK_AUTH_TOKEN"):
        ngrok.set_auth_token(os.getenv("NGROK_AUTH_TOKEN"))

    ngrok_tunnel = ngrok.connect(WEBHOOK_PORT, bind_tls=True)
    public_url = ngrok_tunnel.public_url

    logger.info(f"ngrok tunnel established: {public_url}")
    return public_url


def get_ngrok_url() -> Optional[str]:
    return ngrok_tunnel.public_url if ngrok_tunnel else None


def stop_ngrok() -> None:
    global ngrok_tunnel
    if ngrok_tunnel:
        ngrok.disconnect(ngrok_tunnel.public_url)
        ngrok_tunnel = None


@app.route("/webhook/leonardo", methods=["POST"])
def leonardo_webhook():
    try:
        data = request.json
        logger.info(f"Received webhook: {json.dumps(data)}")

        generation_id = data.get("generationId")
        status = data.get("status")

        if status != "COMPLETE":
            logger.warning(f"Generation {generation_id} status: {status}")
            return jsonify({"status": "acknowledged"}), 200

        metadata = pending_generations.get(generation_id)
        if not metadata:
            logger.warning(f"Unknown generation ID: {generation_id}")
            return jsonify({"status": "unknown_generation"}), 200

        images = data.get("images", [])
        if not images:
            logger.error(f"No images in webhook for {generation_id}")
            return jsonify({"status": "no_images"}), 200

        for idx, image_data in enumerate(images):
            image_url = image_data.get("url")
            if not image_url:
                continue

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            topic_slug = metadata["topic"].replace(" ", "_")[:30]
            filename = f"{topic_slug}_{timestamp}_{idx}.png"
            filepath = IMAGES_DIR / filename

            leonardo.download_image(image_url, str(filepath))
            logger.info(f"Downloaded: {filepath}")

            image_hash = processor.calculate_phash(str(filepath))

            if db.hash_exists(image_hash):
                logger.warning(f"Duplicate detected: {image_hash}")
                filepath.unlink()
                continue

            existing_hashes = db.get_recent_hashes()
            if processor.is_duplicate(image_hash, existing_hashes):
                logger.warning(f"Similar design detected: {image_hash}")
                filepath.unlink()
                continue

            design_id = db.insert_design(
                image_hash=image_hash,
                filepath=str(filepath),
                topic=metadata["topic"],
                tags=metadata.get("tags", []),
                mode_used=metadata.get("mode_used", "unknown"),
                cost_credits=metadata.get("cost_credits", 0),
                status="pending"
            )

            db.insert_generation_log(
                design_id=design_id,
                prompt=metadata.get("prompt", ""),
                parameters=metadata.get("parameters", {})
            )

            if metadata.get("separate_objects"):
                try:
                    object_paths = processor.extract_objects(
                        str(filepath),
                        IMAGES_DIR / f"objects_{design_id}",
                        f"{topic_slug}_{timestamp}"
                    )

                    for obj_path in object_paths:
                        db.insert_object(design_id, obj_path, approved=False)

                    logger.info(f"Extracted {len(object_paths)} objects from design {design_id}")
                except Exception as e:
                    logger.error(f"Object extraction failed for {design_id}: {e}")

        del pending_generations[generation_id]

        return jsonify({"status": "processed"}), 200

    except Exception as e:
        logger.error(f"Webhook error: {e}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "pending_generations": len(pending_generations)
    }), 200


def run_webhook_server():
    app.run(host=WEBHOOK_HOST, port=WEBHOOK_PORT, debug=False)


if __name__ == "__main__":
    run_webhook_server()
