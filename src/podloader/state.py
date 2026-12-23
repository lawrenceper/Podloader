"""Tracks which episodes have already been downloaded successfully, so
re-running podloader doesn't redownload them."""

from __future__ import annotations

import json
import threading
from pathlib import Path

DEFAULT_STATE_FILENAME = ".podloader_state.json"


class DownloadState:
    def __init__(self, path: str | Path = DEFAULT_STATE_FILENAME):
        self._path = Path(path)
        self._lock = threading.Lock()
        self._completed: dict = self._load()

    def _load(self) -> dict:
        if not self._path.exists():
            return {}
        try:
            with self._path.open("r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return {}

    def is_downloaded(self, episode_id: str) -> bool:
        with self._lock:
            return episode_id in self._completed

    def mark_downloaded(
        self, episode_id: str, *, podcast: str, title: str, filename: str
    ) -> None:
        with self._lock:
            self._completed[episode_id] = {
                "podcast": podcast,
                "title": title,
                "filename": filename,
            }
            self._save()

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self._path.with_suffix(self._path.suffix + ".tmp")
        with tmp_path.open("w") as file:
            json.dump(self._completed, file, indent=2)
        tmp_path.replace(self._path)
