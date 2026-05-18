"""
User presets management for generation parameters.
Persists named presets as JSON files in ./presets/ directory.
"""
import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from i18n import t

logger = logging.getLogger(__name__)

PRESETS_DIR = Path(__file__).resolve().parent / "presets"


def _ensure_dir():
    PRESETS_DIR.mkdir(exist_ok=True)


def _safe_name(name: str) -> str:
    """Sanitize preset name for filesystem use."""
    return re.sub(r'[^\w\-. ]', '_', name).strip()


def list_presets() -> List[str]:
    """Return sorted list of preset names."""
    _ensure_dir()
    return sorted(f.stem for f in PRESETS_DIR.glob("*.json"))


def load_preset(name: str) -> Optional[Dict[str, Any]]:
    """Load a preset by name. Returns None if not found or unreadable."""
    _ensure_dir()
    safe = _safe_name(name)
    path = (PRESETS_DIR / f"{safe}.json").resolve()
    # Guard against path traversal
    if not str(path).startswith(str(PRESETS_DIR)):
        logger.warning("Path traversal attempt blocked: %r", name)
        return None
    if not path.exists():
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        logger.warning("Failed to load preset %r: %s", safe, e)
        return None


def save_preset(name: str, params: Dict[str, Any]) -> str:
    """Save a preset. Returns a user-facing status message."""
    _ensure_dir()
    if not name or not name.strip():
        return t("pm.empty_name")
    safe = _safe_name(name)
    if not safe:
        return t("pm.invalid_name")
    path = (PRESETS_DIR / f"{safe}.json").resolve()
    # Guard against path traversal
    if not str(path).startswith(str(PRESETS_DIR)):
        return t("pm.invalid_name")
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(params, f, indent=2, ensure_ascii=False)
        return t("pm.saved", name=safe)
    except OSError as e:
        return t("pm.save_error", error=e)


def delete_preset(name: str) -> str:
    """Delete a preset. Returns a user-facing status message."""
    _ensure_dir()
    safe = _safe_name(name)
    path = (PRESETS_DIR / f"{safe}.json").resolve()
    # Guard against path traversal
    if not str(path).startswith(str(PRESETS_DIR)):
        return t("pm.invalid_name")
    if path.exists():
        try:
            path.unlink()
        except OSError as e:
            return t("pm.save_error", error=e)
        return t("pm.deleted", name=safe)
    return t("pm.not_found", name=safe)
