"""
API Authentication and Rate Limiting for OneClick3D API.
- API key auth via X-API-Key header or ?api_key= query param
- Per-IP rate limiting (configurable requests/minute)
- API key management stored in api_keys.json
"""
import hashlib
import json
import os
import secrets
import time
import threading
from collections import defaultdict
from pathlib import Path
from typing import Optional
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import logging

logger = logging.getLogger(__name__)

# --- Config ---
AUTH_CONFIG_FILE = Path("./api_keys.json")
DEFAULT_RATE_LIMIT = 30  # requests per minute per IP
DEFAULT_RATE_WINDOW = 60  # seconds


class RateLimiter:
    """Thread-safe sliding window rate limiter."""

    def __init__(self, max_requests: int = DEFAULT_RATE_LIMIT, window_seconds: int = DEFAULT_RATE_WINDOW):
        self.max_requests = max_requests
        self.window = window_seconds
        self._requests = defaultdict(list)
        self._lock = threading.Lock()
        self._last_cleanup = time.time()
        self._cleanup_interval = 300  # purge stale IPs every 5 minutes

    def is_allowed(self, key: str) -> bool:
        now = time.time()
        with self._lock:
            # Periodically purge IPs with no recent requests (prevent unbounded growth)
            if now - self._last_cleanup > self._cleanup_interval:
                stale = [k for k, ts in self._requests.items() if not ts or now - ts[-1] >= self.window]
                for k in stale:
                    del self._requests[k]
                self._last_cleanup = now

            # Clean old entries for this key
            self._requests[key] = [t for t in self._requests[key] if now - t < self.window]
            if len(self._requests[key]) >= self.max_requests:
                return False
            self._requests[key].append(now)
            return True

    def get_remaining(self, key: str) -> int:
        now = time.time()
        with self._lock:
            self._requests[key] = [t for t in self._requests[key] if now - t < self.window]
            return max(0, self.max_requests - len(self._requests[key]))


class APIKeyManager:
    """Manage API keys stored in a JSON file."""

    def __init__(self, config_file: Path = AUTH_CONFIG_FILE):
        self.config_file = config_file
        self._lock = threading.Lock()
        self._load()

    def _load(self):
        try:
            if self.config_file.exists():
                with open(self.config_file) as f:
                    data = json.load(f)
                self.keys = data.get("keys", {})
                self.auth_enabled = data.get("auth_enabled", False)
                self.rate_limit = data.get("rate_limit", DEFAULT_RATE_LIMIT)
                return
        except Exception as e:
            logger.warning(f"Failed to load API keys: {e}")
        self.keys = {}
        self.auth_enabled = False
        self.rate_limit = DEFAULT_RATE_LIMIT

    def _save(self):
        try:
            with open(self.config_file, 'w') as f:
                json.dump({
                    "auth_enabled": self.auth_enabled,
                    "rate_limit": self.rate_limit,
                    "keys": self.keys
                }, f, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save API keys: {e}")

    def generate_key(self, name: str = "default") -> str:
        """Generate a new API key."""
        with self._lock:
            raw_key = secrets.token_urlsafe(32)
            key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
            self.keys[key_hash] = {
                "name": name,
                "created": time.time(),
                "last_used": None,
                "requests": 0
            }
            self._save()
            logger.info(f"Generated API key '{name}': {raw_key[:8]}...")
            return raw_key

    def validate_key(self, raw_key: str) -> bool:
        """Check if an API key is valid."""
        if not self.auth_enabled:
            return True
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        with self._lock:
            if key_hash in self.keys:
                self.keys[key_hash]["last_used"] = time.time()
                self.keys[key_hash]["requests"] += 1
                self._save()
                return True
        return False

    def list_keys(self) -> list:
        """List all registered keys (without revealing the actual keys)."""
        with self._lock:
            return [
                {"name": v["name"], "created": v["created"],
                 "last_used": v["last_used"], "requests": v["requests"],
                 "hash_prefix": k[:8]}
                for k, v in self.keys.items()
            ]

    def revoke_key(self, hash_prefix: str) -> bool:
        """Revoke a key by its hash prefix. Fails if prefix matches multiple keys."""
        with self._lock:
            matches = [k for k in self.keys if k.startswith(hash_prefix)]
            if len(matches) == 1:
                del self.keys[matches[0]]
                self._save()
                return True
            if len(matches) > 1:
                logger.warning("Ambiguous hash_prefix %r matches %d keys", hash_prefix, len(matches))
        return False

    def set_auth_enabled(self, enabled: bool):
        with self._lock:
            self.auth_enabled = enabled
            self._save()

    def set_rate_limit(self, limit: int):
        with self._lock:
            self.rate_limit = max(1, limit)
            self._save()


# --- Middleware ---

# Public paths that don't require auth
PUBLIC_PATHS = frozenset({"/health", "/ready", "/docs", "/openapi.json", "/redoc"})


class AuthRateLimitMiddleware(BaseHTTPMiddleware):
    """FastAPI middleware for API key auth + rate limiting."""

    def __init__(self, app, key_manager: APIKeyManager, rate_limiter: RateLimiter):
        super().__init__(app)
        self.key_manager = key_manager
        self.rate_limiter = rate_limiter

    async def dispatch(self, request: Request, call_next):
        path = request.url.path.rstrip("/")

        # Skip auth for public paths
        if path in PUBLIC_PATHS:
            return await call_next(request)

        # Rate limiting (by IP)
        client_ip = request.client.host if request.client else "unknown"
        if not self.rate_limiter.is_allowed(client_ip):
            remaining = self.rate_limiter.get_remaining(client_ip)
            return JSONResponse(
                {"error": "Rate limit exceeded", "retry_after_seconds": self.rate_limiter.window},
                status_code=429,
                headers={"Retry-After": str(self.rate_limiter.window),
                         "X-RateLimit-Remaining": str(remaining)}
            )

        # API key auth (only if enabled)
        if self.key_manager.auth_enabled:
            api_key = request.headers.get("X-API-Key") or request.query_params.get("api_key")
            if not api_key:
                return JSONResponse(
                    {"error": "API key required. Set X-API-Key header or ?api_key= param"},
                    status_code=401
                )
            if not self.key_manager.validate_key(api_key):
                return JSONResponse(
                    {"error": "Invalid API key"},
                    status_code=403
                )

        # Add rate limit headers
        response = await call_next(request)
        remaining = self.rate_limiter.get_remaining(client_ip)
        response.headers["X-RateLimit-Limit"] = str(self.rate_limiter.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response


# --- Singleton ---
_key_manager: Optional[APIKeyManager] = None
_rate_limiter: Optional[RateLimiter] = None


def get_key_manager() -> APIKeyManager:
    global _key_manager
    if _key_manager is None:
        _key_manager = APIKeyManager()
    return _key_manager


def get_rate_limiter(max_requests: int = DEFAULT_RATE_LIMIT) -> RateLimiter:
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter(max_requests=max_requests)
    return _rate_limiter


def setup_auth(app, auth_enabled: bool = False, rate_limit: int = DEFAULT_RATE_LIMIT):
    """Add auth + rate limiting middleware to a FastAPI app. Returns (key_manager, rate_limiter)."""
    km = get_key_manager()
    if auth_enabled:
        km.set_auth_enabled(True)
    rl = get_rate_limiter(max_requests=rate_limit)
    app.add_middleware(AuthRateLimitMiddleware, key_manager=km, rate_limiter=rl)
    return km, rl
