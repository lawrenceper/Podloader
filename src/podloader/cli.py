"""Command-line entry point for podloader."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from .downloader import download_episodes
from .feeds_file import DEFAULT_FEEDS_FILENAME, get_urls_from_file
from .opml import Subscription, parse_opml
from .podcast import Podcast
from .selection import select_subscriptions
from .state import DEFAULT_STATE_FILENAME, DownloadState


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def _positive_float(value: str) -> float:
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return number


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="podloader",
        description="Downloads podcast episodes for offline listening.",
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--opml",
        metavar="FILE",
        help="Path to an OPML file exported from a podcast app, containing your subscriptions.",
    )
    source.add_argument(
        "--feeds",
        metavar="FILE",
        help=f"Path to a plain-text feeds file, one RSS URL per line (default: {DEFAULT_FEEDS_FILENAME}).",
    )
    parser.add_argument(
        "--select",
        action="store_true",
        help="Choose which podcasts to download instead of downloading all of them.",
    )
    parser.add_argument(
        "--jobs",
        type=_positive_int,
        default=3,
        metavar="N",
        help="Number of episodes to download at the same time (default: 3).",
    )
    parser.add_argument(
        "--speed-limit",
        type=_positive_float,
        default=None,
        metavar="KBPS",
        help="Limit each download to this many kilobytes per second (default: unlimited).",
    )
    parser.add_argument(
        "--state-file",
        default=None,
        metavar="FILE",
        help=(
            "Where to record which episodes have already been downloaded successfully "
            f"(default: {DEFAULT_STATE_FILENAME} inside the download directory)."
        ),
    )
    parser.add_argument(
        "--download-dir",
        default=".",
        metavar="DIR",
        help="Directory to save downloaded episodes to (default: current directory).",
    )
    return parser.parse_args(argv)


def load_subscriptions(args: argparse.Namespace) -> list[Subscription]:
    if args.opml:
        return parse_opml(args.opml)
    return get_urls_from_file(args.feeds or DEFAULT_FEEDS_FILENAME)


def main(argv: list[str] | None = None) -> int:
    try:
        return _run(parse_args(argv))
    except KeyboardInterrupt:
        print(
            "\nStopped. Episodes that finished are saved, and podloader will "
            "pick up where it left off next time."
        )
        return 130


def _run(args: argparse.Namespace) -> int:
    try:
        subscriptions = load_subscriptions(args)
    except FileNotFoundError as error:
        print(f"Couldn't find the file {error.filename}.")
        return 1
    except ET.ParseError as error:
        print(f"That OPML file couldn't be read, it may be damaged: {error}")
        return 1
    except OSError as error:
        print(f"Couldn't read your subscriptions: {error}")
        return 1

    if not subscriptions:
        print("There are no podcast feeds to download episodes from.")
        return 0

    if args.select:
        subscriptions = select_subscriptions(subscriptions)
        if not subscriptions:
            print("No podcasts were selected.")
            return 0

    download_dir = Path(args.download_dir)
    state = DownloadState(args.state_file or download_dir / DEFAULT_STATE_FILENAME)

    for subscription in subscriptions:
        print(f"\nGetting podcast data for {subscription.title}...")
        try:
            podcast = Podcast(subscription.url, title=subscription.title)
        except Exception as error:
            print(f"Couldn't read the feed for {subscription.title}: {error}")
            continue

        if not podcast.episodes:
            print(f"No episodes found for {podcast.title}.")
            continue

        already_done = sum(
            1 for episode in podcast.episodes if state.is_downloaded(episode.id)
        )
        if already_done:
            print(f"Skipping {already_done} episode(s) already downloaded.")

        def report(episode, success, error, podcast_title=podcast.title):
            if success:
                print(f"Finished downloading: {episode.title}")
            elif error == "cancelled":
                pass
            else:
                print(f"Failed to download {episode.title} ({podcast_title}): {error}")

        download_episodes(
            podcast.title,
            podcast.episodes,
            download_dir,
            state,
            jobs=args.jobs,
            speed_limit_kbps=args.speed_limit,
            on_result=report,
        )

    print("\nAll done!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
