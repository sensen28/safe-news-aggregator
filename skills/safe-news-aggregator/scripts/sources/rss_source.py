#!/usr/bin/env python3
import hashlib
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime


def _text(el, name):
    found = el.find(name)
    return (found.text or "").strip() if found is not None and found.text else ""


def _stable_id(url, title):
    return hashlib.sha1(f"{url}|{title}".encode()).hexdigest()


def fetch(limit=10, topic=None, feed_url=None, **kwargs):
    if not feed_url:
        raise ValueError("feed_url is required for rss source")
    req = urllib.request.Request(feed_url, headers={"User-Agent": "OpenClaw SafeNews/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read(1024 * 1024)
    root = ET.fromstring(raw)
    items = []

    channel = root.find("channel")
    if channel is not None:  # RSS
        entries = channel.findall("item")
        for entry in entries[:limit * 3]:
            title = _text(entry, "title")
            if topic and topic.lower() not in title.lower() and topic.lower() not in _text(entry, "description").lower():
                continue
            url = _text(entry, "link")
            summary = _text(entry, "description")
            pub = _text(entry, "pubDate")
            try:
                pub = parsedate_to_datetime(pub).isoformat()
            except Exception:
                pass
            items.append({
                "id": _stable_id(url, title),
                "source": "rss",
                "title": title,
                "url": url,
                "summary": summary,
                "published_at": pub,
                "author": _text(entry, "author") or None,
                "tags": [],
                "language": None,
                "popularity_hint": 0,
            })
            if len(items) >= limit:
                break
    else:  # Atom
        ns = {"a": "http://www.w3.org/2005/Atom"}
        entries = root.findall("a:entry", ns)
        for entry in entries[:limit * 3]:
            title = _text(entry, "{http://www.w3.org/2005/Atom}title")
            summary = _text(entry, "{http://www.w3.org/2005/Atom}summary") or _text(entry, "{http://www.w3.org/2005/Atom}content")
            if topic and topic.lower() not in title.lower() and topic.lower() not in summary.lower():
                continue
            link = entry.find("{http://www.w3.org/2005/Atom}link")
            url = link.attrib.get("href", "") if link is not None else ""
            updated = _text(entry, "{http://www.w3.org/2005/Atom}updated")
            items.append({
                "id": _stable_id(url, title),
                "source": "rss",
                "title": title,
                "url": url,
                "summary": summary,
                "published_at": updated,
                "author": None,
                "tags": [],
                "language": None,
                "popularity_hint": 0,
            })
            if len(items) >= limit:
                break

    return items
