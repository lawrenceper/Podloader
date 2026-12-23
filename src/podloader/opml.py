"""Reading of OPML podcast subscription files."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass


@dataclass(frozen=True)
class Subscription:
    title: str
    url: str


def parse_opml(path: str) -> list[Subscription]:
    """Parses an OPML file and returns the podcast feed subscriptions it contains.

    OPML lets podcast apps nest feeds inside folder outlines, so this walks
    the outline tree recursively and collects every outline with an xmlUrl.
    """
    tree = ET.parse(path)
    root = tree.getroot()
    body = root.find("body")
    if body is None:
        return []

    subscriptions: list[Subscription] = []

    def visit(outline: ET.Element) -> None:
        xml_url = outline.get("xmlUrl")
        if xml_url:
            title = outline.get("title") or outline.get("text") or xml_url
            subscriptions.append(Subscription(title=title, url=xml_url))
        for child in outline.findall("outline"):
            visit(child)

    for outline in body.findall("outline"):
        visit(outline)

    return subscriptions
