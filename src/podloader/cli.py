"""Command-line entry point for podloader."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .downloader import download_episodes
from .feeds_file import DEFAULT_FEEDS_FILENAME, get_urls_from_file
from .opml import Subscription, parse_opml
from .podcast import Podcast
from .selection import select_subscriptions
from .state import DEFAULT_STATE_FILENAME, DownloadState


def parse_args(argv: "list[str] | None" = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="podloader",
        description="Downloads podcast episodes for offline listening.",
    )
    parser.add_argument(
        "--opml",
        metavar="FILE",
        help="Path to an OPML file exported from a podcast app, containing your subscriptions.",
    )
    parser.add_argument(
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
        type=int,
        default=3,
        metavar="N",
        help="Number of episodes to download at the same time (default: 3).",
    )
    parser.add_argument(
        "--speed-limit",
        type=float,
        default=None,
        metavar="KBPS",
        help="Limit each download to this many kilobytes per second (default: unlimited).",
    )
    parser.add_argument(
        "--state-file",
        default=DEFAULT_STATE_FILENAME,
        metavar="FILE",
        help="Where to record which episodes have already been downloaded successfully.",
    )
    parser.add_argument(
        "--download-dir",
        default=".",
        metavar="DIR",
        help="Directory to save downloaded episodes to (default: current directory).",
    )
    return parser.parse_args(argv)


def load_subscriptions(args: argparse.Namespace) -> "list[Subscription]":
    if args.opml:
        return parse_opml(args.opml)
    return get_urls_from_file(args.feeds or DEFAULT_FEEDS_FILENAME)


def main(argv: "list[str] | None" = None) -> None:
    args = parse_args(argv)

    subscriptions = load_subscriptions(args)
    if not subscriptions:
        print("There are no podcast feeds to download episodes from.")
        return

    if args.select:
        subscriptions = select_subscriptions(subscriptions)
        if not subscriptions:
            print("No podcasts were selected.")
            return

    state = DownloadState(args.state_file)
    download_dir = Path(args.download_dir)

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

        already_done = sum(1 for episode in podcast.episodes if state.is_downloaded(episode.id))
        if already_done:
            print(f"Skipping {already_done} episode(s) already downloaded.")

        def report(episode, success, error, podcast_title=podcast.title):
            if success:
                print(f"Finished downloading: {episode.title}")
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


if __name__ == "__main__":
    sys.exit(main())
