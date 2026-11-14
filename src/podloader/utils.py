"""Small filesystem and formatting helpers."""
from __future__ import annotations

import re
from pathlib import Path

_KNOWN_EXTENSIONS = [
    "wav", "mp3", "flac", "m3u", "ogg", "m4a", "mp4", "wma", "wmv",
    "mov", "txt", "doc", "docx", "pdf", "brl", "brf", "htm", "html", "css",
]


def get_extension(url: str) -> str:
    """Guesses a file extension from a URL. Most podcast episodes are MP3s,
    so that's the fallback when the extension can't be determined."""
    lower = url.lower()
    for extension in _KNOWN_EXTENSIONS:
        if lower.endswith(extension):
            return f".{extension}"
    return "_unverified_extension.mp3"


def sanitize_filename(name: str) -> str:
    """Strips characters that aren't safe to use in a filename."""
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()


def unique_path(directory: Path, filename: str) -> Path:
    """Returns `filename` under `directory`, disambiguating with a numeric
    suffix if a different file already claims that name."""
    candidate = directory / filename
    if not candidate.exists():
        return candidate
    stem, suffix = candidate.stem, candidate.suffix
    counter = 2
    while True:
        candidate = directory / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1
