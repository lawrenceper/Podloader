"""Reading of the legacy feeds.txt subscription format."""

from __future__ import annotations

from .opml import Subscription

DEFAULT_FEEDS_FILENAME = "feeds.txt"

_TEMPLATE = (
    "# Feeds file\n"
    "# Paste the RSS feeds of your favorite podcasts you wish to bulk download, "
    "and then rerun podloader.\n\n\n"
)


def get_urls_from_file(
    feeds_filename: str = DEFAULT_FEEDS_FILENAME,
) -> list[Subscription]:
    """Reads podcast RSS feed URLs from a plain-text file, one per line.

    Blank lines and lines starting with '#' are ignored. If the file doesn't
    exist, a blank template is created and an empty list is returned.
    """
    try:
        with open(feeds_filename, "r") as file:
            lines = file.read().replace("\r", "").split("\n")
    except FileNotFoundError:
        print(
            "You don't yet have a feeds file, so I created one for you. "
            f"Please add podcast RSS feed URLs to {feeds_filename}, one per line, "
            "and run podloader again."
        )
        with open(feeds_filename, "w") as file:
            file.write(_TEMPLATE)
        return []

    urls = [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]
    return [Subscription(title=url, url=url) for url in urls]
