"""Playback history and metadata helpers for YouTube Player."""

from __future__ import annotations

import asyncio
import json
import logging
import os
from typing import TYPE_CHECKING, Any

from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

HISTORY_STORAGE_FILE = "ytube_player_history.json"
MAX_HISTORY_ITEMS = 20
MAX_METADATA_CACHE = 200

_HISTORY_DATA_KEY = "_play_history"
_METADATA_DATA_KEY = "_video_metadata"
_HISTORY_LOCK = asyncio.Lock()


def _get_history_file_path(hass: HomeAssistant) -> str:
    """Return the absolute path to the persisted playback history file."""
    return hass.config.path(".storage", HISTORY_STORAGE_FILE)


def _get_domain_store(hass: HomeAssistant) -> dict[str, Any]:
    """Return the mutable integration dict inside hass.data."""
    return hass.data.setdefault(DOMAIN, {})


def _normalize_history_item(item: Any) -> dict[str, Any] | None:
    """Validate and normalize a single history record."""
    if not isinstance(item, dict):
        return None
    video_id = item.get("id")
    if not isinstance(video_id, str) or not video_id:
        return None
    title = item.get("title")
    thumbnail = item.get("thumbnail")
    return {
        "id": video_id,
        "title": title if isinstance(title, str) and title else video_id,
        "thumbnail": thumbnail if isinstance(thumbnail, str) and thumbnail else None,
    }


def _sync_load_history(path: str) -> list[dict[str, Any]]:
    """Read playback history JSON from disk."""
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
    except (OSError, ValueError) as err:
        _LOGGER.warning("Failed to load playback history from %s: %s", path, err)
        return []

    if not isinstance(raw, list):
        return []

    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for entry in raw:
        normalized = _normalize_history_item(entry)
        if not normalized or normalized["id"] in seen:
            continue
        seen.add(normalized["id"])
        items.append(normalized)
        if len(items) >= MAX_HISTORY_ITEMS:
            break
    return items


def _sync_save_history(path: str, items: list[dict[str, Any]]) -> None:
    """Atomically persist playback history JSON to disk."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp_path = f"{path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    except OSError as err:
        _LOGGER.warning("Failed to save playback history to %s: %s", path, err)


def remember_video_metadata(hass: HomeAssistant, video_entries: list[dict[str, Any]]) -> None:
    """Cache title/thumbnail metadata from search results in memory."""
    store = _get_domain_store(hass)
    metadata: dict[str, dict[str, Any]] = store.setdefault(_METADATA_DATA_KEY, {})
    for entry in video_entries:
        normalized = _normalize_history_item(entry)
        if not normalized:
            continue
        video_id = normalized["id"]
        # Re-insert to keep insertion order recent
        metadata.pop(video_id, None)
        metadata[video_id] = normalized
    while len(metadata) > MAX_METADATA_CACHE:
        oldest_key = next(iter(metadata))
        metadata.pop(oldest_key, None)


async def _ensure_history_loaded(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return in-memory history list, loading from disk once if needed."""
    store = _get_domain_store(hass)
    history = store.get(_HISTORY_DATA_KEY)
    if isinstance(history, list):
        return history

    path = _get_history_file_path(hass)
    loaded = await hass.async_add_executor_job(_sync_load_history, path)
    store[_HISTORY_DATA_KEY] = loaded
    return loaded


async def async_get_play_history(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return a copy of recent playback history (most recent first)."""
    async with _HISTORY_LOCK:
        history = await _ensure_history_loaded(hass)
        return [dict(item) for item in history]


async def async_record_play_history(hass: HomeAssistant, video_id: str) -> None:
    """Record video_id at the top of playback history and persist it."""
    if not video_id:
        return

    async with _HISTORY_LOCK:
        history = await _ensure_history_loaded(hass)
        store = _get_domain_store(hass)
        metadata: dict[str, dict[str, Any]] = store.get(_METADATA_DATA_KEY, {})

        existing = next((item for item in history if item["id"] == video_id), None)
        cached_meta = metadata.get(video_id)

        title = (
            (cached_meta and cached_meta.get("title"))
            or (existing and existing.get("title"))
            or video_id
        )
        thumbnail = (
            (cached_meta and cached_meta.get("thumbnail"))
            or (existing and existing.get("thumbnail"))
            or None
        )

        new_entry = {
            "id": video_id,
            "title": title,
            "thumbnail": thumbnail,
        }
        updated = [new_entry, *[item for item in history if item["id"] != video_id]]
        updated = updated[:MAX_HISTORY_ITEMS]
        store[_HISTORY_DATA_KEY] = updated

        path = _get_history_file_path(hass)
        await hass.async_add_executor_job(_sync_save_history, path, updated)
