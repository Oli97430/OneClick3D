"""
Generation cache manager - avoids re-generating identical models.
Cache key = SHA256(image_normalized_256x256 + relevant_params)
Thread-safe, LRU eviction, persistent across restarts.
"""
import hashlib
import json
import os
import shutil
import time
import threading
from pathlib import Path
from typing import Optional, Dict, Any
from PIL import Image
from io import BytesIO
import logging

logger = logging.getLogger(__name__)


class GenerationCache:
    """Thread-safe LRU cache for generated 3D models."""

    CACHE_VERSION = "1"
    IGNORED_KEYS = frozenset({'image', 'uid', 'save_dir', 'cache_path', 'host', 'port'})

    def __init__(self, cache_dir: str = "./persistent_cache", max_size_gb: float = 10.0):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_size_bytes = int(max_size_gb * 1024 ** 3)
        self.index_file = self.cache_dir / "cache_index.json"
        self._lock = threading.Lock()
        self._load_index()
        logger.info(f"GenerationCache ready: {cache_dir} (max {max_size_gb}GB, {len(self.index)} entries)")

    def _load_index(self):
        try:
            if self.index_file.exists():
                with open(self.index_file) as f:
                    data = json.load(f)
                if data.get("version") == self.CACHE_VERSION:
                    self.index = data.get("entries", {})
                    return
        except Exception as e:
            logger.warning(f"Cache index load failed: {e}, starting fresh")
        self.index = {}

    def _save_index(self):
        try:
            with open(self.index_file, 'w') as f:
                json.dump({"version": self.CACHE_VERSION, "entries": self.index}, f, indent=2)
        except Exception as e:
            logger.warning(f"Cache index save failed: {e}")

    def _compute_key(self, image: Image.Image, params: Dict[str, Any]) -> str:
        """Compute cache key from image content + generation params."""
        img_norm = image.convert("RGBA").resize((256, 256), Image.LANCZOS)
        buf = BytesIO()
        img_norm.save(buf, format='PNG')
        img_hash = hashlib.sha256(buf.getvalue()).hexdigest()
        relevant = {k: v for k, v in params.items() if k not in self.IGNORED_KEYS}
        params_str = json.dumps(relevant, sort_keys=True, default=str)
        combined = f"{img_hash}|{params_str}"
        return hashlib.sha256(combined.encode()).hexdigest()[:32]

    def get(self, image: Image.Image, params: Dict[str, Any]) -> Optional[str]:
        """Return path to cached file, or None if not cached."""
        key = self._compute_key(image, params)
        with self._lock:
            entry = self.index.get(key)
            if entry is None:
                return None
            cached_path = entry['path']
            if not os.path.exists(cached_path):
                del self.index[key]
                self._save_index()
                return None
            entry['last_access'] = time.time()
            entry['hits'] = entry.get('hits', 0) + 1
            self._save_index()
            logger.info(f"Cache HIT: {key} (hits={entry['hits']})")
            return cached_path

    def put(self, image: Image.Image, params: Dict[str, Any], file_path: str) -> str:
        """Store generated file in cache. Returns cached path."""
        key = self._compute_key(image, params)
        ext = os.path.splitext(file_path)[1]
        cached_path = str(self.cache_dir / f"{key}{ext}")
        with self._lock:
            try:
                shutil.copy2(file_path, cached_path)
                self.index[key] = {
                    'path': cached_path,
                    'hits': 0,
                    'created': time.time(),
                    'last_access': time.time(),
                    'size': os.path.getsize(cached_path)
                }
                self._save_index()
                self._evict_if_needed()
                logger.info(f"Cache PUT: {key} → {cached_path}")
                return cached_path
            except Exception as e:
                logger.warning(f"Cache put failed: {e}")
                return file_path

    def _evict_if_needed(self):
        total_size = sum(e.get('size', 0) for e in self.index.values())
        if total_size <= self.max_size_bytes:
            return
        target = self.max_size_bytes * 0.8
        sorted_entries = sorted(self.index.items(), key=lambda x: x[1].get('last_access', 0))
        keys_to_delete = []
        for key, entry in sorted_entries:
            if total_size <= target:
                break
            path = entry.get('path', '')
            size = entry.get('size', 0)
            if os.path.exists(path):
                try:
                    os.remove(path)
                    total_size -= size
                except Exception:
                    pass
            keys_to_delete.append(key)
        for key in keys_to_delete:
            del self.index[key]
        self._save_index()
        logger.info(f"Cache evicted {len(keys_to_delete)} entries, new size: {total_size / 1024**2:.1f} MB")

    def get_stats(self) -> dict:
        with self._lock:
            total_size = sum(e.get('size', 0) for e in self.index.values())
            total_hits = sum(e.get('hits', 0) for e in self.index.values())
            return {
                'entries': len(self.index),
                'total_size_mb': round(total_size / 1024 ** 2, 1),
                'max_size_gb': self.max_size_bytes / 1024 ** 3,
                'total_hits': total_hits,
                'cache_dir': str(self.cache_dir)
            }

    def clear(self):
        with self._lock:
            for entry in self.index.values():
                path = entry.get('path', '')
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except Exception:
                        pass
            self.index = {}
            self._save_index()
            logger.info("Cache cleared")


_cache_instance: Optional[GenerationCache] = None
_cache_lock = threading.Lock()


def get_cache(cache_dir: str = "./persistent_cache", max_size_gb: float = 10.0) -> GenerationCache:
    global _cache_instance
    if _cache_instance is None:
        with _cache_lock:
            if _cache_instance is None:
                _cache_instance = GenerationCache(cache_dir, max_size_gb)
    return _cache_instance
