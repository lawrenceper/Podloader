"""Downloading episode audio files, with optional speed limiting and
multiple simultaneous downloads."""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable, Iterable

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .podcast import Episode
from .state import DownloadState
from .utils import get_extension, sanitize_filename, unique_path

CHUNK_SIZE = 8192

OnResult = Callable[[Episode, bool, "str | None"], None]


def build_session(pool_size: int) -> requests.Session:
    session = requests.Session()
    retry_strategy = Retry(
        total=3,            # Retry up to 3 times
        backoff_factor=1,   # Wait 1s, then 2s, then 4s...
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy, pool_maxsize=max(pool_size, 1))
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def _throttled_chunks(response: requests.Response, speed_limit_kbps: "float | None"):
    """Yields response chunks, sleeping as needed to cap the rate at
    `speed_limit_kbps` kilobytes per second. No limit means no sleeping."""
    if not speed_limit_kbps:
        yield from response.iter_content(chunk_size=CHUNK_SIZE)
        return

    max_bytes_per_sec = speed_limit_kbps * 1024
    start = time.monotonic()
    downloaded = 0
    for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
        downloaded += len(chunk)
        yield chunk
        expected_elapsed = downloaded / max_bytes_per_sec
        actual_elapsed = time.monotonic() - start
        if expected_elapsed > actual_elapsed:
            time.sleep(expected_elapsed - actual_elapsed)


def download_episode(
    session: requests.Session,
    podcast_title: str,
    episode: Episode,
    destination_dir: Path,
    state: DownloadState,
    speed_limit_kbps: "float | None" = None,
) -> "tuple[Episode, bool, str | None]":
    """Downloads a single episode. Returns (episode, success, error_message)."""
    filename = sanitize_filename(episode.title) + get_extension(episode.url)
    path = unique_path(destination_dir, filename)

    try:
        with session.get(episode.url, stream=True, timeout=30) as response:
            response.raise_for_status()
            with path.open("wb") as file:
                for chunk in _throttled_chunks(response, speed_limit_kbps):
                    file.write(chunk)
    except requests.exceptions.RequestException as error:
        path.unlink(missing_ok=True)
        return episode, False, str(error)

    state.mark_downloaded(
        episode.id, podcast=podcast_title, title=episode.title, filename=str(path)
    )
    return episode, True, None


def download_episodes(
    podcast_title: str,
    episodes: Iterable[Episode],
    destination_dir: Path,
    state: DownloadState,
    jobs: int = 1,
    speed_limit_kbps: "float | None" = None,
    on_result: "OnResult | None" = None,
) -> None:
    """Downloads `episodes` for a podcast, skipping ones already marked
    complete in `state`, using up to `jobs` simultaneous downloads."""
    pending = [episode for episode in episodes if not state.is_downloaded(episode.id)]
    if not pending:
        return

    destination_dir.mkdir(parents=True, exist_ok=True)
    session = build_session(pool_size=jobs)
    with ThreadPoolExecutor(max_workers=max(jobs, 1)) as executor:
        futures = {
            executor.submit(
                download_episode,
                session,
                podcast_title,
                episode,
                destination_dir,
                state,
                speed_limit_kbps,
            ): episode
            for episode in pending
        }
        for future in as_completed(futures):
            episode, success, error = future.result()
            if on_result:
                on_result(episode, success, error)
