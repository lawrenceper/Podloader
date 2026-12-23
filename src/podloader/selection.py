"""Interactive selection of which podcasts to download."""

from __future__ import annotations

from .opml import Subscription


def select_subscriptions(subscriptions: list[Subscription]) -> list[Subscription]:
    """Prompts the user to choose which podcasts to download.

    Accepts a comma-separated list of numbers, ranges like '1-3', or 'all'.
    """
    print("\nWhich podcasts would you like to download?")
    for index, subscription in enumerate(subscriptions, start=1):
        print(f"{index}. {subscription.title}")
    print("Enter numbers separated by commas (e.g. 1,3,5), a range like 1-3, or 'all'.")

    while True:
        choice = input("> ").strip().lower()
        if choice in ("all", "*"):
            return list(subscriptions)

        indices: set[int] = set()
        valid = True
        for part in choice.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                start_str, _, end_str = part.partition("-")
                if not (start_str.strip().isdigit() and end_str.strip().isdigit()):
                    valid = False
                    break
                indices.update(range(int(start_str), int(end_str) + 1))
            elif part.isdigit():
                indices.add(int(part))
            else:
                valid = False
                break

        selected = sorted(i for i in indices if 1 <= i <= len(subscriptions))
        if valid and selected:
            return [subscriptions[i - 1] for i in selected]

        print("Sorry, I didn't understand that. Please try again.")
