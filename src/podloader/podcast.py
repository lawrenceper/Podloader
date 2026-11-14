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

    def _get_episodes(self) -> list[Episode]:
        episodes = []
        for entry in self.feed.entries:
            enclosures = entry.get("enclosures")
            if not enclosures:
                continue
            audio_url = enclosures[0].href
            episode_id = entry.get("id") or audio_url
            episodes.append(Episode(title=entry.title, url=audio_url, id=episode_id))
        return episodes
