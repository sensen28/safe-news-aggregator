#!/usr/bin/env python3
import hashlib
import json
import urllib.parse
import urllib.request

API = "https://hn.algolia.com/api/v1/search_by_date?tags=story&hitsPerPage={limit}"
SEARCH_API = "https://hn.algolia.com/api/v1/search_by_date?tags=story&hitsPerPage={limit}&query={query}"


def fetch(limit=10, topic=None, **kwargs):
    if topic:
        url = SEARCH_API.format(limit=max(limit, 10), query=urllib.parse.quote(topic))
    else:
        url = API.format(limit=max(limit, 10))
    req = urllib.request.Request(url, headers={"User-Agent": "OpenClaw SafeNews/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.load(resp)
    items = []
    for hit in data.get("hits", [])[:limit]:
        title = hit.get("title") or hit.get("story_title") or ""
        story_url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
        items.append({
            "id": hashlib.sha1(str(hit.get("objectID", story_url)).encode()).hexdigest(),
            "source": "hn",
            "title": title,
            "url": story_url,
            "summary": hit.get("story_text") or hit.get("comment_text") or "",
            "published_at": hit.get("created_at"),
            "author": hit.get("author"),
            "tags": ["tech"],
            "language": "en",
            "popularity_hint": int(hit.get("points") or 0),
        })
    return items
