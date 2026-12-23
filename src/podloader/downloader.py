"""Downloading episode audio files, with optional speed limiting and
multiple simultaneous downloads."""

from __future__ import annotations

import os
import tempfile
import threading
import time
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .podcast import Episode
from .state import DownloadState
from .utils import get_extension, sanitize_filename, unique_path

CHUNK_SIZE = 8192

# Held while choosing an episode's final filename and moving it into place,
# so two simultaneous downloads with the same title can't grab the same name.
_naming_lock = threading.Lock()


# Temporary files are created readable only by you; finished episodes get
# the normal permissions a new file would have. Reading the umask means
# briefly changing it, so do that once at import, before any threads exist.
_UMASK = os.umask(0)
os.umask(_UMASK)
_FILE_MODE = 0o666 & ~_UMASK


class DownloadCancelled(Exception):
    """Raised inside a download when the user asks podloader to stop."""


OnResult = Callable[[Episode, bool, "str | None"], None]


def build_session(pool_size: int) -> requests.Session:
    session = requests.Session()
    retry_strategy = Retry(
        total=3,  # Retry up to 3 times
        backoff_factor=1,  # Wait 1s, then 2s, then 4s...
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy, pool_maxsize=max(pool_size, 1))
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def _throttled_chunks(
    response: requests.Response,
    speed_limit_kbps: float | None,
    stop_event: threading.Event | None = None,
):
    """Yields response chunks, sleeping as needed to cap the rate at
    `speed_limit_kbps` kilobytes per second. No limit means no sleeping.
    Raises DownloadCancelled as soon as `stop_event` is set."""
    max_bytes_per_sec = speed_limit_kbps * 1024 if speed_limit_kbps else None
    start = time.monotonic()
    downloaded = 0
    for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
        if stop_event is not None and stop_event.is_set():
            raise DownloadCancelled
        downloaded += len(chunk)
        yield chunk
        if max_bytes_per_sec:
            expected_elapsed = downloaded / max_bytes_per_sec
            actual_elapsed = time.monotonic() - start
            if expected_elapsed > actual_elapsed:
                # Wait on the event rather than sleeping, so Ctrl+C is
                # noticed right away even while throttled.
                delay = expected_elapsed - actual_elapsed
                if stop_event is not None:
                    if stop_event.wait(delay):
                        raise DownloadCancelled
                else:
                    time.sleep(delay)


def download_episode(
    session: requests.Session,
    podcast_title: str,
    episode: Episode,
    destination_dir: Path,
    state: DownloadState,
    speed_limit_kbps: float | None = None,
    stop_event: threading.Event | None = None,
) -> tuple[Episode, bool, str | None]:
    """Downloads a single episode. Returns (episode, success, error_message).

    The audio is written to a temporary .part file first and only renamed to
    its real name once it's complete, so an interrupted download never leaves
    a half-finished file that looks like a real episode."""
    if stop_event is not None and stop_event.is_set():
        return episode, False, "cancelled"

    filename = sanitize_filename(episode.title) + get_extension(episode.url)
    tmp_path: Path | None = None
    try:
        with session.get(episode.url, stream=True, timeout=30) as response:
            response.raise_for_status()
            fd, tmp_name = tempfile.mkstemp(
                dir=destination_dir, prefix=".podloader-", suffix=".part"
            )
            tmp_path = Path(tmp_name)
            with os.fdopen(fd, "wb") as file:
                for chunk in _throttled_chunks(response, speed_limit_kbps, stop_event):
                    file.write(chunk)
        with _naming_lock:
            path = unique_path(destination_dir, filename)
            tmp_path.chmod(_FILE_MODE)
            tmp_path.replace(path)
        tmp_path = None
    except DownloadCancelled:
        return episode, False, "cancelled"
    except (requests.exceptions.RequestException, OSError) as error:
        return episode, False, str(error)
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)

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
    speed_limit_kbps: float | None = None,
    on_result: OnResult | None = None,
) -> None:
    """Downloads `episodes` for a podcast, skipping ones already marked
    complete in `state`, using up to `jobs` simultaneous downloads."""
    pending = [episode for episode in episodes if not state.is_downloaded(episode.id)]
    if not pending:
        return

    destination_dir.mkdir(parents=True, exist_ok=True)
    session = build_session(pool_size=jobs)
    stop_event = threading.Event()
    executor = ThreadPoolExecutor(max_workers=max(jobs, 1))
    try:
        futures = [
            executor.submit(
                download_episode,
                session,
                podcast_title,
                episode,
                destination_dir,
                state,
                speed_limit_kbps,
                stop_event,
            )
            for episode in pending
        ]
        for future in as_completed(futures):
            episode, success, error = future.result()
            if on_result:
                on_result(episode, success, error)
    except KeyboardInterrupt:
        # Tell in-progress downloads to stop, drop the queued ones, and wait
        # for the workers to clean up their partial files before exiting.
        stop_event.set()
        executor.shutdown(wait=True, cancel_futures=True)
        raise
    finally:
        executor.shutdown(wait=True)
        session.close()
