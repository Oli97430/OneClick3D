"""
OneClick3D - Unified error handler
User-friendly messages (translated via i18n), standardized codes, pipeline decorator.
"""

import logging
import traceback
from functools import wraps

import torch

from i18n import t

logger = logging.getLogger("oneclick3d.errors")


# --- Standardized error codes ---

ERROR_CODES = {
    "CUDA_OOM": "E001",
    "CUDA_DEVICE": "E002",
    "CUDA_VERSION": "E003",
    "MODEL_LOAD": "E010",
    "MODEL_NOT_FOUND": "E011",
    "MODEL_CORRUPT": "E012",
    "GENERATION_FAILED": "E020",
    "GENERATION_TIMEOUT": "E021",
    "TEXTURE_FAILED": "E022",
    "SHAPE_FAILED": "E023",
    "EXPORT_FAILED": "E030",
    "EXPORT_FORMAT": "E031",
    "EXPORT_PATH": "E032",
    "INPUT_IMAGE": "E040",
    "INPUT_PROMPT": "E041",
    "INPUT_PARAMS": "E042",
    "REMBG_FAILED": "E050",
    "PIPELINE_INIT": "E060",
}


# --- Technical error → user-facing message patterns ---
# Keys are substrings matched against the technical message; values are i18n keys.
_ERROR_PATTERN_TO_KEY = [
    ("CUDA out of memory", "eh.cuda_oom"),
    ("CUDA driver version is insufficient", "eh.cuda_driver_old"),
    ("CUDA error", "eh.cuda_error"),
    ("out of memory", "eh.oom_generic"),
    ("No such file or directory", "eh.no_such_file"),
    ("Permission denied", "eh.permission_denied"),
    ("Connection", "eh.connection"),
    ("failed to load model", "eh.model_generic"),
    ("model not found", "eh.model_generic"),
    ("model loading", "eh.model_generic"),
]


# --- Exception classes ---

class OneClick3DError(Exception):
    """Base exception for OneClick3D."""

    def __init__(self, message, user_message=None, error_code=None):
        self.technical_message = message
        self.user_message = user_message or _translate_error(message)
        self.error_code = error_code
        super().__init__(self.user_message)

    def __str__(self):
        code_prefix = f"[{self.error_code}] " if self.error_code else ""
        return f"{code_prefix}{self.user_message}"

    def log(self, log_func=None):
        log_func = log_func or logger.error
        log_func(
            f"[{self.error_code or 'UNKNOWN'}] {self.technical_message}",
            exc_info=True,
        )


class CUDAMemoryError(OneClick3DError):
    """GPU is out of memory."""

    def __init__(self, message="CUDA out of memory"):
        super().__init__(
            message,
            user_message=t("eh.cuda_oom"),
            error_code=ERROR_CODES["CUDA_OOM"],
        )


class CUDADeviceError(OneClick3DError):
    """CUDA device error."""

    def __init__(self, message="CUDA error"):
        super().__init__(
            message,
            user_message=t("eh.cuda_error"),
            error_code=ERROR_CODES["CUDA_DEVICE"],
        )


class ModelLoadError(OneClick3DError):
    """Model loading failed."""

    def __init__(self, message="Model load failed", model_name=""):
        super().__init__(
            message,
            user_message=t("eh.model_load_failed", model_name=model_name),
            error_code=ERROR_CODES["MODEL_LOAD"],
        )


class GenerationError(OneClick3DError):
    """Error raised during generation."""

    def __init__(self, message="Generation failed", stage=""):
        super().__init__(
            message,
            user_message=t("eh.generation_stage", stage=stage, detail=message),
            error_code=ERROR_CODES["GENERATION_FAILED"],
        )


class ExportError(OneClick3DError):
    """Error raised during export."""

    def __init__(self, message="Export failed", format_type=""):
        super().__init__(
            message,
            user_message=t("eh.export_failed_format",
                           format_type=format_type or t("eh.format_file")),
            error_code=ERROR_CODES["EXPORT_FAILED"],
        )


class InputValidationError(OneClick3DError):
    """Input validation failed."""

    def __init__(self, message="Invalid input", field=""):
        prefix = f"{field}: " if field else ""
        super().__init__(
            message,
            user_message=t("eh.input_invalid", message=f"{prefix}{message}"),
            error_code=ERROR_CODES["INPUT_PARAMS"],
        )


# --- Utility functions ---

def _translate_error(error_message):
    """Translate a technical error into a user-friendly message via i18n."""
    error_str = str(error_message)
    for pattern, key in _ERROR_PATTERN_TO_KEY:
        if pattern.lower() in error_str.lower():
            return t(key)
    return t("eh.unknown_fallback", error=error_str)


def format_error_for_ui(error):
    """Format an error for display in the Gradio UI."""
    if isinstance(error, OneClick3DError):
        return str(error)
    return _translate_error(str(error))


# --- Decorators ---

def handle_generation_error(stage="generation"):
    """Decorator that handles generation errors and cleans up GPU memory."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except OneClick3DError:
                raise
            except torch.cuda.OutOfMemoryError as e:
                torch.cuda.empty_cache()
                logger.error(f"CUDA OOM in {func.__name__}: {e}")
                raise CUDAMemoryError(str(e))
            except RuntimeError as e:
                error_str = str(e)
                if "CUDA" in error_str or "cuda" in error_str:
                    torch.cuda.empty_cache()
                    logger.error(f"CUDA error in {func.__name__}: {e}")
                    raise CUDADeviceError(error_str)
                logger.error(f"Runtime error in {func.__name__}: {e}")
                raise GenerationError(error_str, stage=stage)
            except Exception as e:
                # Let Gradio user-facing errors pass through unmodified
                try:
                    import gradio
                    if isinstance(e, gradio.exceptions.Error):
                        raise
                except ImportError:
                    pass
                logger.error(
                    f"Unexpected error in {func.__name__}: {e}\n"
                    f"{traceback.format_exc()}"
                )
                raise GenerationError(str(e), stage=stage)

        return wrapper

    return decorator


def handle_export_error(func):
    """Decorator that handles export errors."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except OneClick3DError:
            raise
        except PermissionError as e:
            logger.error(f"Permission denied in {func.__name__}: {e}")
            raise ExportError(str(e), format_type=t("eh.format_file"))
        except OSError as e:
            logger.error(f"OS error in {func.__name__}: {e}")
            raise ExportError(str(e), format_type=t("eh.format_file"))
        except Exception as e:
            logger.error(f"Export error in {func.__name__}: {e}")
            raise ExportError(str(e))

    return wrapper
