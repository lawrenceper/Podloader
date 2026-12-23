"""Fetching podcast feed metadata and episode lists."""

from __future__ import annotations

from dataclasses import dataclass

import feedparser


@dataclass(frozen=True)
class Episode:
    title: str
    url: str
    id: str


class Podcast:
    """A podcast feed and the episodes it contains."""

    def __init__(self, url: str, title: str | None = None):
        self.url = url
        self.feed = feedparser.parse(url)
        self.title = title or self.feed.feed.get("title", url)
        self.episodes = self._get_episodes()

        # feedparser never raises on a bad URL or network failure; it flags
        # the problem in `bozo_exception` and returns no entries instead.
        if not self.feed.entries and self.feed.get("bozo_exception"):
            raise ValueError(str(self.feed.bozo_exception))

    def _get_episodes(self) -> list[Episode]:
        episodes = []
        for entry in self.feed.entries:
            audio_url = next(
                (
                    enclosure.get("href")
                    for enclosure in entry.get("enclosures", [])
                    if enclosure.get("href")
                ),
                None,
            )
            if not audio_url:
                continue
            episode_id = entry.get("id") or audio_url
            title = entry.get("title") or "Untitled episode"
            episodes.append(Episode(title=title, url=audio_url, id=episode_id))
        return episodes
