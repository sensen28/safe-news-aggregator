#!/usr/bin/env python3
import hashlib
import re
import urllib.request

URL = "https://github.com/trending"


def fetch(limit=10, topic=None, **kwargs):
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 OpenClaw SafeNews/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read(1024 * 1024).decode("utf-8", errors="ignore")

    blocks = re.findall(r'<article class="Box-row".*?</article>', html, flags=re.S)
    items = []
    for block in blocks:
        matches = re.findall(r'href="/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)"', block)
        repo = None
        for cand in matches:
            owner = cand.split('/')[0].lower()
            if owner in {'login', 'features', 'sponsors'}:
                continue
            repo = cand.strip()
            break
        if not repo:
            continue
        title = repo.replace("/", " / ")
        desc_m = re.search(r'<p[^>]*>(.*?)</p>', block, flags=re.S)
        desc = re.sub(r'<.*?>', ' ', desc_m.group(1)).strip() if desc_m else ''
        stars_m = re.search(r'([0-9,]+)\s*stars today', block, flags=re.I)
        stars = int((stars_m.group(1).replace(',', '') if stars_m else '0'))
        if topic and topic.lower() not in title.lower() and topic.lower() not in desc.lower():
            continue
        items.append({
            "id": hashlib.sha1(repo.encode()).hexdigest(),
            "source": "github-trending",
            "title": title,
            "url": f"https://github.com/{repo}",
            "summary": desc,
            "published_at": None,
            "author": repo.split('/')[0],
            "tags": ["code"],
            "language": "en",
            "popularity_hint": stars,
        })
        if len(items) >= limit:
            break
    return items
