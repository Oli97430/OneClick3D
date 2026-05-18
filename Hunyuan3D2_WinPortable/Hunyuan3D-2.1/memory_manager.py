"""
OneClick3D - GPU Memory Manager
VRAM monitoring, automatic cleanup, OOM error prevention.
"""

import gc
import logging
import os
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Optional

import torch

try:
    from i18n import t
except ImportError:
    def t(key, **kw):
        return key

logger = logging.getLogger("oneclick3d.memory")


@dataclass
class MemoryInfo:
    """GPU memory information."""
    available: bool
    device_name: str = ""
    total_gb: float = 0.0
    allocated_gb: float = 0.0
    reserved_gb: float = 0.0
    free_gb: float = 0.0
    usage_percent: float = 0.0

    def __str__(self):
        if not self.available:
            return "GPU not available (CPU mode)"
        return (
            f"{self.device_name} | "
            f"Used: {self.allocated_gb:.1f}/{self.total_gb:.1f} GB "
            f"({self.usage_percent:.0f}%) | "
            f"Free: {self.free_gb:.1f} GB"
        )

    def to_dict(self):
        return {
            "available": self.available,
            "device_name": self.device_name,
            "total_gb": self.total_gb,
            "allocated_gb": self.allocated_gb,
            "reserved_gb": self.reserved_gb,
            "free_gb": self.free_gb,
            "usage_percent": self.usage_percent,
        }


class GPUMemoryManager:
    """GPU memory manager with monitoring and automatic cleanup."""

    def __init__(self, low_vram_mode=False, warning_threshold=0.85, critical_threshold=0.95):
        """
        Args:
            low_vram_mode: enable aggressive memory optimizations
            warning_threshold: warning threshold (usage percentage)
            critical_threshold: critical threshold (usage percentage)
        """
        self.low_vram_mode = low_vram_mode
        self.warning_threshold = warning_threshold
        self.critical_threshold = critical_threshold
        self.cuda_available = torch.cuda.is_available()

        if self.cuda_available:
            self.device = torch.device("cuda")
            self.device_name = torch.cuda.get_device_name(0)
            self.total_memory = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
            logger.info(f"GPU detected: {self.device_name} ({self.total_memory:.1f} GB)")

            if low_vram_mode:
                self._apply_low_vram_settings()
        else:
            self.device = torch.device("cpu")
            self.device_name = "CPU"
            self.total_memory = 0
            logger.warning("No CUDA GPU detected. CPU mode enabled.")

    def _apply_low_vram_settings(self):
        """Apply optimizations for low-VRAM GPUs."""
        torch.backends.cudnn.benchmark = False
        torch.backends.cudnn.deterministic = True

        # Limit memory fragmentation
        if hasattr(torch.cuda, 'set_per_process_memory_fraction'):
            try:
                torch.cuda.set_per_process_memory_fraction(0.95, 0)
            except RuntimeError:
                pass  # Already initialized

        os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
        logger.info("Low VRAM mode enabled: memory optimizations applied")

    def get_memory_info(self) -> MemoryInfo:
        """Return current GPU memory information."""
        if not self.cuda_available:
            return MemoryInfo(available=False)

        allocated = torch.cuda.memory_allocated(0) / (1024 ** 3)
        reserved = torch.cuda.memory_reserved(0) / (1024 ** 3)
        total = self.total_memory
        free = total - reserved

        return MemoryInfo(
            available=True,
            device_name=self.device_name,
            total_gb=round(total, 2),
            allocated_gb=round(allocated, 2),
            reserved_gb=round(reserved, 2),
            free_gb=round(free, 2),
            usage_percent=round((reserved / total) * 100, 1) if total > 0 else 0,
        )

    def check_memory(self, required_gb=0) -> tuple:
        """
        Check whether enough GPU memory is available.

        Args:
            required_gb: required memory in GB (0 = threshold check only)

        Returns:
            (ok: bool, info: MemoryInfo, message: str)
        """
        info = self.get_memory_info()

        if not info.available:
            return True, info, "CPU mode — no GPU memory check."

        # Check required memory
        if required_gb > 0 and info.free_gb < required_gb:
            return (
                False,
                info,
                f"Insufficient GPU memory: {info.free_gb:.1f} GB free, "
                f"{required_gb:.1f} GB required."
            )

        # Check critical threshold
        usage = info.usage_percent / 100
        if usage >= self.critical_threshold:
            return (
                False,
                info,
                f"GPU memory critical ({info.usage_percent:.0f}%). "
                f"Cleanup required."
            )

        # Warning
        if usage >= self.warning_threshold:
            logger.warning(
                f"GPU memory high: {info.usage_percent:.0f}% "
                f"({info.allocated_gb:.1f}/{info.total_gb:.1f} GB)"
            )

        return True, info, ""

    def clear_cache(self, force=False):
        """
        Clear GPU memory cache.

        Args:
            force: force cleanup even if not necessary
        """
        if not self.cuda_available:
            return

        if force or self.low_vram_mode:
            gc.collect()
            torch.cuda.empty_cache()
            logger.debug("GPU cache cleared (force=%s)", force)
        else:
            info = self.get_memory_info()
            if info.usage_percent / 100 > self.warning_threshold:
                gc.collect()
                torch.cuda.empty_cache()
                logger.debug("GPU cache cleared (threshold exceeded: %.0f%%)", info.usage_percent)

    @contextmanager
    def generation_context(self, stage="generation"):
        """
        Context manager for generation with automatic memory management.

        Usage:
            with memory_manager.generation_context("shape"):
                result = pipeline(...)

        Features:
            - Pre-generation cleanup in low_vram mode
            - Critical memory check
            - Automatic post-generation cleanup
            - Memory leak detection
        """
        # Pre-generation
        if self.low_vram_mode:
            self.clear_cache(force=True)

        initial_info = self.get_memory_info()

        # Check sufficient memory
        ok, info, message = self.check_memory()
        if not ok:
            self.clear_cache(force=True)
            ok, info, message = self.check_memory()
            if not ok:
                from error_handler import CUDAMemoryError
                raise CUDAMemoryError(message)

        logger.debug(
            "Begin %s | Memory: %s",
            stage, initial_info,
        )

        try:
            yield info
        finally:
            # Post-generation
            self.clear_cache()

            final_info = self.get_memory_info()
            logger.debug(
                "End %s | Memory: %s",
                stage, final_info,
            )

            # Memory leak detection
            if (
                final_info.available
                and initial_info.available
                and final_info.allocated_gb > initial_info.allocated_gb + 1.0
            ):
                leaked = final_info.allocated_gb - initial_info.allocated_gb
                logger.warning(
                    "Possible memory leak detected in '%s': +%.2f GB "
                    "(%.2f -> %.2f GB)",
                    stage, leaked, initial_info.allocated_gb, final_info.allocated_gb,
                )

    def optimize_for_generation(self, resolution=256):
        """
        Configure optimal parameters for generation.

        Args:
            resolution: expected octree resolution (for memory estimation)
        """
        if not self.cuda_available:
            return

        self.clear_cache(force=True)

        if self.low_vram_mode:
            torch.backends.cudnn.benchmark = False
            torch.backends.cudnn.deterministic = True
        else:
            torch.backends.cudnn.benchmark = True

        # Estimated memory required per resolution
        estimated_gb = {
            64: 2.0,
            128: 3.0,
            256: 5.0,
            384: 8.0,
            512: 12.0,
            768: 18.0,
            1024: 24.0,
        }.get(resolution, 5.0)

        ok, info, message = self.check_memory(required_gb=estimated_gb)
        if not ok:
            logger.warning(
                "Memory likely insufficient for resolution %d "
                "(%s). Attempting anyway.",
                resolution, message,
            )

    def format_status(self) -> str:
        """Return a formatted memory status summary for the UI."""
        info = self.get_memory_info()
        if not info.available:
            return "CPU mode (no GPU)"

        # Text progress bar
        bar_width = 20
        filled = int(bar_width * info.usage_percent / 100)
        bar = "█" * filled + "░" * (bar_width - filled)

        status = "OK"
        if info.usage_percent / 100 >= self.critical_threshold:
            status = "CRITICAL"
        elif info.usage_percent / 100 >= self.warning_threshold:
            status = "WARNING"

        return (
            f"GPU: {info.device_name}\n"
            f"VRAM: [{bar}] {info.usage_percent:.0f}% ({status})\n"
            f"Used: {info.allocated_gb:.1f} GB / {info.total_gb:.1f} GB\n"
            f"Free: {info.free_gb:.1f} GB"
        )


# --- Instance globale (singleton) ---

_instance: Optional[GPUMemoryManager] = None


def get_memory_manager(low_vram_mode=False, **kwargs) -> GPUMemoryManager:
    """
    Return the global memory manager instance.
    Creates the instance if it does not exist yet.
    """
    global _instance
    if _instance is None:
        _instance = GPUMemoryManager(low_vram_mode=low_vram_mode, **kwargs)
    return _instance
