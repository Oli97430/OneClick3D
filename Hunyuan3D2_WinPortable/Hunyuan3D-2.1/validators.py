"""
OneClick3D - Input validation
Validation for images, prompts and generation parameters.
"""

import io
import logging
from dataclasses import dataclass, field
from typing import Optional

from PIL import Image

from i18n import t

logger = logging.getLogger("oneclick3d.validators")


# --- Validation constants ---

IMAGE_MAX_SIZE_MB = 20
IMAGE_MAX_DIMENSION = 4096
IMAGE_MIN_DIMENSION = 64
IMAGE_ALLOWED_FORMATS = {"PNG", "JPEG", "JPG", "WEBP", "BMP"}

PROMPT_MIN_LENGTH = 2
PROMPT_MAX_LENGTH = 1000

STEPS_MIN = 10
STEPS_MAX = 200
STEPS_DEFAULT = 50

GUIDANCE_SCALE_MIN = 1.0
GUIDANCE_SCALE_MAX = 30.0
GUIDANCE_SCALE_DEFAULT = 7.5

SEED_MIN = 0
SEED_MAX = 2**32 - 1  # Match api_models.py

OCTREE_RESOLUTION_VALID = {64, 128, 256, 384, 512, 768, 1024}
OCTREE_RESOLUTION_DEFAULT = 256

FACE_COUNT_MIN = 1000
FACE_COUNT_MAX = 1000000
FACE_COUNT_DEFAULT = 90000

EXPORT_FORMATS = {"stl", "glb", "obj"}


@dataclass
class ValidationResult:
    """Result of a validation check."""
    valid: bool
    value: object = None
    error: Optional[str] = None
    warnings: list = field(default_factory=list)


# --- Image validator ---

class ImageValidator:
    """Validate images before processing."""

    @staticmethod
    def validate(image, source="upload") -> ValidationResult:
        """
        Validate a PIL image.

        Args:
            image: PIL.Image or bytes.
            source: origin of the image ("upload", "api", "text2image").

        Returns:
            ValidationResult with the validated image or an error message.
        """
        warnings = []

        # Accept raw bytes
        if isinstance(image, bytes):
            if len(image) > IMAGE_MAX_SIZE_MB * 1024 * 1024:
                return ValidationResult(
                    valid=False,
                    error=t("validator.image_too_large", max_mb=IMAGE_MAX_SIZE_MB),
                )
            try:
                image = Image.open(io.BytesIO(image))
            except Exception as e:
                return ValidationResult(
                    valid=False,
                    error=t("validator.image_invalid_format", error=e),
                )

        # Check type
        if not isinstance(image, Image.Image):
            return ValidationResult(
                valid=False,
                error=t("validator.image_not_an_image"),
            )

        # Check format
        if image.format and image.format.upper() not in IMAGE_ALLOWED_FORMATS:
            return ValidationResult(
                valid=False,
                error=t(
                    "validator.image_format_unsupported",
                    format=image.format,
                    allowed=", ".join(sorted(IMAGE_ALLOWED_FORMATS)),
                ),
            )

        # Check dimensions
        width, height = image.size
        if width < IMAGE_MIN_DIMENSION or height < IMAGE_MIN_DIMENSION:
            return ValidationResult(
                valid=False,
                error=t(
                    "validator.image_too_small",
                    width=width, height=height, min_dim=IMAGE_MIN_DIMENSION,
                ),
            )

        if width > IMAGE_MAX_DIMENSION or height > IMAGE_MAX_DIMENSION:
            # Auto-resize instead of rejecting
            ratio = min(IMAGE_MAX_DIMENSION / width, IMAGE_MAX_DIMENSION / height)
            new_size = (int(width * ratio), int(height * ratio))
            image = image.resize(new_size, Image.LANCZOS)
            warnings.append(
                t("validator.image_resized",
                  w1=width, h1=height, w2=new_size[0], h2=new_size[1])
            )

        # Convert to RGB/RGBA if necessary
        if image.mode not in ("RGB", "RGBA", "L"):
            original_mode = image.mode
            try:
                image = image.convert("RGB")
                warnings.append(t("validator.image_converted_to_rgb", mode=original_mode))
            except Exception as e:
                logger.debug(f"Image conversion failed: {e}")
                return ValidationResult(
                    valid=False,
                    error=t("validator.image_conversion_failed", mode=original_mode),
                )

        return ValidationResult(valid=True, value=image, warnings=warnings)


# --- Prompt validator ---

class PromptValidator:
    """Validate text prompts."""

    @staticmethod
    def validate(prompt) -> ValidationResult:
        """
        Validate a text prompt.

        Args:
            prompt: text to validate.

        Returns:
            ValidationResult with the cleaned prompt or an error message.
        """
        if prompt is None:
            return ValidationResult(valid=False, error=t("validator.prompt_missing"))

        prompt = str(prompt).strip()
        warnings = []

        if len(prompt) < PROMPT_MIN_LENGTH:
            return ValidationResult(
                valid=False,
                error=t("validator.prompt_too_short", min_len=PROMPT_MIN_LENGTH),
            )

        if len(prompt) > PROMPT_MAX_LENGTH:
            prompt = prompt[:PROMPT_MAX_LENGTH]
            warnings.append(t("validator.prompt_truncated", max_len=PROMPT_MAX_LENGTH))

        return ValidationResult(valid=True, value=prompt, warnings=warnings)


# --- Generation parameters validator ---

class GenerationParamsValidator:
    """Validate 3D generation parameters."""

    @staticmethod
    def validate_steps(steps) -> ValidationResult:
        """Validate the step count."""
        try:
            steps = int(steps)
        except (TypeError, ValueError):
            return ValidationResult(
                valid=False,
                error=t("validator.steps_invalid", min_v=STEPS_MIN, max_v=STEPS_MAX),
            )
        steps = max(STEPS_MIN, min(STEPS_MAX, steps))
        return ValidationResult(valid=True, value=steps)

    @staticmethod
    def validate_guidance_scale(scale) -> ValidationResult:
        """Validate the guidance scale."""
        try:
            scale = float(scale)
        except (TypeError, ValueError):
            return ValidationResult(
                valid=False,
                error=t("validator.guidance_scale_invalid",
                        min_v=GUIDANCE_SCALE_MIN, max_v=GUIDANCE_SCALE_MAX),
            )
        scale = max(GUIDANCE_SCALE_MIN, min(GUIDANCE_SCALE_MAX, scale))
        return ValidationResult(valid=True, value=scale)

    @staticmethod
    def validate_seed(seed) -> ValidationResult:
        """Validate the seed."""
        try:
            seed = int(seed)
        except (TypeError, ValueError):
            return ValidationResult(
                valid=False,
                error=t("validator.seed_invalid", min_v=SEED_MIN, max_v=SEED_MAX),
            )
        seed = max(SEED_MIN, min(SEED_MAX, seed))
        return ValidationResult(valid=True, value=seed)

    @staticmethod
    def validate_octree_resolution(resolution) -> ValidationResult:
        """Validate the octree resolution."""
        try:
            resolution = int(resolution)
        except (TypeError, ValueError):
            return ValidationResult(
                valid=False,
                error=t("validator.resolution_invalid",
                        allowed=sorted(OCTREE_RESOLUTION_VALID)),
            )
        if resolution not in OCTREE_RESOLUTION_VALID:
            closest = min(OCTREE_RESOLUTION_VALID, key=lambda x: abs(x - resolution))
            return ValidationResult(
                valid=True,
                value=closest,
                warnings=[t("validator.resolution_adjusted",
                            requested=resolution, closest=closest)],
            )
        return ValidationResult(valid=True, value=resolution)

    @staticmethod
    def validate_face_count(count) -> ValidationResult:
        """Validate the face count."""
        try:
            count = int(count)
        except (TypeError, ValueError):
            return ValidationResult(
                valid=False,
                error=t("validator.face_count_invalid",
                        min_v=FACE_COUNT_MIN, max_v=FACE_COUNT_MAX),
            )
        count = max(FACE_COUNT_MIN, min(FACE_COUNT_MAX, count))
        return ValidationResult(valid=True, value=count)

    @staticmethod
    def validate_export_format(fmt) -> ValidationResult:
        """Validate the export format."""
        fmt = str(fmt).lower().strip()
        if fmt not in EXPORT_FORMATS:
            return ValidationResult(
                valid=False,
                error=t("validator.export_format_invalid",
                        fmt=fmt, allowed=", ".join(sorted(EXPORT_FORMATS))),
            )
        return ValidationResult(valid=True, value=fmt)

    @classmethod
    def validate_all(cls, params: dict) -> ValidationResult:
        """
        Validate all generation parameters at once.

        Args:
            params: dict with optional keys:
                steps, guidance_scale, seed, octree_resolution, face_count, export_format.

        Returns:
            ValidationResult with a dict of validated parameters.
        """
        validated = {}
        warnings = []

        validators = {
            "steps": (cls.validate_steps, STEPS_DEFAULT),
            "guidance_scale": (cls.validate_guidance_scale, GUIDANCE_SCALE_DEFAULT),
            "seed": (cls.validate_seed, 1234),
            "octree_resolution": (cls.validate_octree_resolution, OCTREE_RESOLUTION_DEFAULT),
            "face_count": (cls.validate_face_count, FACE_COUNT_DEFAULT),
            "export_format": (cls.validate_export_format, "glb"),
        }

        for param_name, (validator_func, default) in validators.items():
            value = params.get(param_name)
            if value is None:
                validated[param_name] = default
                continue

            result = validator_func(value)
            if not result.valid:
                return ValidationResult(valid=False, error=result.error)

            validated[param_name] = result.value
            warnings.extend(result.warnings)

        return ValidationResult(valid=True, value=validated, warnings=warnings)
