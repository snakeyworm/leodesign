import subprocess
from pathlib import Path
from typing import List, Optional
import logging

from config import UPSCALED_DIR, UPSCALE_FACTOR

logger = logging.getLogger(__name__)


class Upscaler:
    def __init__(self, binary_path: str = "realesrgan-ncnn-vulkan"):
        self.binary_path = binary_path
        self._check_binary()

    def _check_binary(self) -> None:
        try:
            result = subprocess.run(
                [self.binary_path, "-h"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if "Usage:" not in result.stdout and "Usage:" not in result.stderr:
                raise FileNotFoundError(f"{self.binary_path} not working properly")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            raise FileNotFoundError(
                f"Real-ESRGAN binary not found at {self.binary_path}. "
                "Install from https://github.com/xinntao/Real-ESRGAN"
            )

    def upscale_image(
        self,
        input_path: str,
        output_path: str,
        scale: int = UPSCALE_FACTOR,
        model: str = "realesrgan-x4plus"
    ) -> bool:
        try:
            cmd = [
                self.binary_path,
                "-i", input_path,
                "-o", output_path,
                "-s", str(scale),
                "-n", model
            ]

            logger.info(f"Upscaling: {input_path} -> {output_path}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )

            if result.returncode != 0:
                logger.error(f"Upscale failed: {result.stderr}")
                return False

            logger.info(f"Successfully upscaled: {output_path}")
            return True

        except subprocess.TimeoutExpired:
            logger.error(f"Upscale timeout for {input_path}")
            return False
        except Exception as e:
            logger.error(f"Upscale error for {input_path}: {e}")
            return False

    def batch_upscale(
        self,
        input_files: List[str],
        output_dir: Path = UPSCALED_DIR,
        scale: int = UPSCALE_FACTOR
    ) -> List[str]:
        output_dir.mkdir(parents=True, exist_ok=True)

        successful = []
        for input_file in input_files:
            input_path = Path(input_file)
            output_path = output_dir / f"{input_path.stem}_upscaled{input_path.suffix}"

            if self.upscale_image(str(input_path), str(output_path), scale):
                successful.append(str(output_path))

        logger.info(f"Batch upscale complete: {len(successful)}/{len(input_files)} succeeded")
        return successful

    def upscale_approved_designs(self, design_filepaths: List[str]) -> List[str]:
        return self.batch_upscale(design_filepaths)
