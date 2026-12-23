"""Small filesystem and formatting helpers."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlparse

_KNOWN_EXTENSIONS = [
    "wav",
    "mp3",
    "flac",
    "m3u",
    "ogg",
    "m4a",
    "mp4",
    "wma",
    "wmv",
    "mov",
    "txt",
    "doc",
    "docx",
    "pdf",
    "brl",
    "brf",
    "htm",
    "html",
    "css",
]


# Most filesystems cap a filename at 255 bytes; leave room for an extension
# and a " (2)" style suffix.
_MAX_STEM_BYTES = 200


def get_extension(url: str) -> str:
    """Guesses a file extension from a URL. Most podcast episodes are MP3s,
    so that's the fallback when the extension can't be determined.

    Only the URL's path is looked at, so tracking query strings like
    `episode.mp3?source=rss` don't hide the real extension."""
    path = unquote(urlparse(url).path).lower()
    suffix = Path(path).suffix.lstrip(".")
    if suffix in _KNOWN_EXTENSIONS:
        return f".{suffix}"
    return "_unverified_extension.mp3"


def sanitize_filename(name: str, fallback: str = "Untitled episode") -> str:
    """Strips characters that aren't safe to use in a filename, and keeps
    the result short enough for the filesystem."""
    # Characters Windows forbids, plus control characters like newlines.
    cleaned = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", name)
    # Leading dots would make a hidden file; trailing dots and spaces
    # aren't allowed on Windows.
    cleaned = cleaned.strip().lstrip(".").rstrip(". ")
    encoded = cleaned.encode("utf-8")
    if len(encoded) > _MAX_STEM_BYTES:
        cleaned = encoded[:_MAX_STEM_BYTES].decode("utf-8", "ignore").rstrip(". ")
    return cleaned or fallback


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
