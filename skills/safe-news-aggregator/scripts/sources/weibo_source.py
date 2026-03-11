#!/usr/bin/env python3
import hashlib
import json
import re
import urllib.parse
import urllib.request

URL = "https://weibo.com/ajax/side/hotSearch"


def fetch(limit=10, topic=None, **kwargs):
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0 OpenClaw SafeNews/1.0",
        "Referer": "https://weibo.com/hot/search",
    })
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read(1024 * 1024)
        ctype = resp.headers.get_content_type()
    items = []
    if ctype == 'application/json' or raw[:1] in (b'{', b'['):
        data = json.loads(raw)
        realtime = ((data.get('data') or {}).get('realtime') or [])
        for row in realtime:
            title = row.get('word') or row.get('note') or ''
            if not title:
                continue
            if topic and topic.lower() not in title.lower():
                continue
            scheme = row.get('scheme') or ''
            url = f"https://s.weibo.com/weibo?q={urllib.parse.quote(title)}"
            if scheme.startswith('https://'):
                url = scheme
            items.append({
                "id": hashlib.sha1(title.encode()).hexdigest(),
                "source": "weibo-hot",
                "title": title,
                "url": url,
                "summary": "微博热搜",
                "published_at": None,
                "author": None,
                "tags": ["hotlist"],
                "language": "zh",
                "popularity_hint": int(row.get('num') or 0),
            })
            if len(items) >= limit:
                break
        return items

    text = raw.decode('utf-8', errors='ignore')
    for m in re.finditer(r'"word":"([^"]+)".*?"num":(\d+)', text):
        title = m.group(1)
        if topic and topic.lower() not in title.lower():
            continue
        items.append({
            "id": hashlib.sha1(title.encode()).hexdigest(),
            "source": "weibo-hot",
            "title": title,
            "url": f"https://s.weibo.com/weibo?q={title}",
            "summary": "微博热搜",
            "published_at": None,
            "author": None,
            "tags": ["hotlist"],
            "language": "zh",
            "popularity_hint": int(m.group(2)),
        })
        if len(items) >= limit:
            break
    return items
