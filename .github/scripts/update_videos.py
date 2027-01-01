#!/usr/bin/env python3
"""Refresh videos.json from the public YouTube channel RSS feed.

No API key: the Atom feed is public. Runs server-side in GitHub Actions
because the feed sends no CORS header for browsers.
"""
import json
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CHANNEL_ID = "UCgmiSJdYCKcFz3NcdXcljJg"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
}


def main() -> None:
    req = urllib.request.Request(FEED, headers={"User-Agent": "athanor-pragma-site/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.fromstring(resp.read())
    videos = []
    for entry in root.findall("atom:entry", NS):
        vid = entry.findtext("yt:videoId", namespaces=NS)
        title = entry.findtext("atom:title", namespaces=NS)
        published = entry.findtext("atom:published", namespaces=NS)
        if vid and title:
            videos.append(
                {
                    "id": vid,
                    "title": title,
                    "url": f"https://youtube.com/shorts/{vid}",
                    "published": published,
                }
            )
    if not videos:
        raise SystemExit("feed returned no videos; keeping existing videos.json")
    out = {"channel_id": CHANNEL_ID, "source": "youtube-rss", "videos": videos}
    Path("videos.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(videos)} videos")


if __name__ == "__main__":
    main()
