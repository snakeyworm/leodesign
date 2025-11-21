from PIL import Image
import imagehash
import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional
import hashlib

from config import DUPLICATE_THRESHOLD, EXTRACTION_BG_COLOR, COLOR_TOLERANCE


class ImageProcessor:
    def __init__(self):
        self.hash_size = 16

    def calculate_phash(self, image_path: str) -> str:
        img = Image.open(image_path)
        return str(imagehash.phash(img, hash_size=self.hash_size))

    def calculate_file_hash(self, filepath: str) -> str:
        hasher = hashlib.sha256()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def compare_hashes(self, hash1: str, hash2: str) -> float:
        h1 = imagehash.hex_to_hash(hash1)
        h2 = imagehash.hex_to_hash(hash2)
        return 1.0 - (h1 - h2) / len(h1.hash) ** 2

    def is_duplicate(self, image_hash: str, existing_hashes: List[str]) -> bool:
        for existing in existing_hashes:
            similarity = self.compare_hashes(image_hash, existing)
            if similarity >= DUPLICATE_THRESHOLD:
                return True
        return False

    def remove_background(self, image_path: str, output_path: str) -> None:
        img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)

        if img.shape[2] == 4:
            alpha = img[:, :, 3]
            rgb = img[:, :, :3]
        else:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            _, alpha = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)
            rgb = img

        result = cv2.merge([rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2], alpha])
        cv2.imwrite(output_path, result)

    def detect_objects_colorkey(self, image_path: str) -> List[Tuple[int, int, int, int]]:
        img = cv2.imread(image_path, cv2.IMREAD_COLOR)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        # HSV Hue 145-160 for magenta, widen slightly to catch pink outlines
        lower_magenta = np.array([143, 90, 90])
        upper_magenta = np.array([165, 255, 255])

        bg_mask = cv2.inRange(hsv, lower_magenta, upper_magenta)
        object_mask = cv2.bitwise_not(bg_mask)

        # Find connected components - groups of touching pixels
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(object_mask, connectivity=8)

        bboxes = []
        # Start from 1 to skip background (label 0)
        for i in range(1, num_labels):
            x, y, w, h, area = stats[i]

            if area < 1000:
                continue
            if w < 30 or h < 30:
                continue

            bboxes.append((x, y, w, h))

        return sorted(bboxes, key=lambda b: b[2] * b[3], reverse=True)

    def crop_object_with_transparency(
        self,
        image_path: str,
        bbox: Tuple[int, int, int, int],
        output_path: str,
        padding: int = 10
    ) -> None:
        img_cv = cv2.imread(image_path, cv2.IMREAD_COLOR)
        img_hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)

        # HSV Hue 145-160 for magenta, widen slightly to catch pink outlines
        lower_magenta = np.array([143, 90, 90])
        upper_magenta = np.array([165, 255, 255])

        bg_mask_full = cv2.inRange(img_hsv, lower_magenta, upper_magenta)

        img_rgba = cv2.cvtColor(img_cv, cv2.COLOR_BGR2BGRA)
        img_rgba[bg_mask_full > 0, 3] = 0

        # Erode alpha channel by 2 pixels to remove edge artifacts
        alpha_channel = img_rgba[:, :, 3]
        kernel = np.ones((5, 5), np.uint8)
        eroded_alpha = cv2.erode(alpha_channel, kernel, iterations=1)
        img_rgba[:, :, 3] = eroded_alpha

        x, y, w, h = bbox

        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(img_rgba.shape[1], x + w + padding)
        y2 = min(img_rgba.shape[0], y + h + padding)

        cropped_rgba = img_rgba[y1:y2, x1:x2]

        cv2.imwrite(output_path, cropped_rgba)

    def extract_objects(
        self,
        image_path: str,
        output_dir: Path,
        base_name: str
    ) -> List[str]:
        bboxes = self.detect_objects_colorkey(image_path)

        output_dir.mkdir(parents=True, exist_ok=True)
        object_paths = []

        for idx, bbox in enumerate(bboxes):
            output_path = output_dir / f"{base_name}_obj_{idx}.png"
            self.crop_object_with_transparency(image_path, bbox, str(output_path))
            object_paths.append(str(output_path))

        return object_paths

    def validate_dimensions(self, image_path: str) -> bool:
        img = Image.open(image_path)
        return img.width % 8 == 0 and img.height % 8 == 0

    def resize_to_divisible_by_8(self, image_path: str, output_path: str) -> None:
        img = Image.open(image_path)
        new_width = (img.width // 8) * 8
        new_height = (img.height // 8) * 8

        if new_width != img.width or new_height != img.height:
            resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            resized.save(output_path)
        else:
            img.save(output_path)

    def get_image_info(self, image_path: str) -> dict:
        img = Image.open(image_path)
        return {
            "width": img.width,
            "height": img.height,
            "mode": img.mode,
            "format": img.format,
            "size_bytes": Path(image_path).stat().st_size
        }
