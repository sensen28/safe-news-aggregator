#!/usr/bin/env python3
import hashlib
import re
import urllib.request

URL = "https://tophub.today/n/Jb0vmloB1G"


def fetch(limit=10, topic=None, **kwargs):
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 OpenClaw SafeNews/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read(1024 * 1024).decode("utf-8", errors="ignore")

    items = []
    pattern = re.compile(r'\n\s*(\d+)\.\s*\n\s*\[(.*?)\]\((https://www\.baidu\.com/s\?wd=[^)]+)\)\s*\n\s*([0-9.万亿]+)', re.S)
    for m in pattern.finditer(html):
        title = m.group(2).strip()
        url = m.group(3).strip()
        heat_txt = m.group(4).strip()
        if topic and topic.lower() not in title.lower():
            continue
        items.append({
            "id": hashlib.sha1(url.encode()).hexdigest(),
            "source": "baidu-hot",
            "title": title,
            "url": url,
            "summary": "百度实时热点",
            "published_at": None,
            "author": None,
            "tags": ["hotlist"],
            "language": "zh",
            "popularity_hint": _heat_to_int(heat_txt),
        })
        if len(items) >= limit:
            break
    return items


def _heat_to_int(txt: str) -> int:
    txt = txt.replace(',', '')
    try:
        if txt.endswith('亿'):
            return int(float(txt[:-1]) * 100000000)
        if txt.endswith('万'):
            return int(float(txt[:-1]) * 10000)
        return int(float(txt))
    except Exception:
        return 0
