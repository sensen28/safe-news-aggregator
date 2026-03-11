#!/usr/bin/env python3
import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent
SOURCES_DIR = BASE_DIR / "sources"


def load_module(module_name: str, path: Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def clean_text(text: str) -> str:
    if text is None:
        return ""
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", str(text))
    text = re.sub(r"\s+", " ", text).strip()
    return text


def item_fingerprint(item):
    url = clean_text(item.get("url", ""))
    title = clean_text(item.get("title", "")).lower()
    base = url or title
    return hashlib.sha1(base.encode("utf-8", errors="ignore")).hexdigest()


def title_key(title: str) -> str:
    return re.sub(r"[^\w\u4e00-\u9fff]+", "", clean_text(title).lower())


def dedupe_items(items):
    seen = {}
    for item in items:
        fp = item_fingerprint(item)
        tkey = title_key(item.get("title", ""))
        key = fp if item.get("url") else f"title:{tkey}"
        prev = seen.get(key)
        if not prev:
            seen[key] = item
            continue
        prev_sources = set(prev.get("aggregated_sources", [prev.get("source")]))
        prev_sources.add(item.get("source"))
        prev["aggregated_sources"] = sorted(s for s in prev_sources if s)
        prev["popularity_hint"] = max(int(prev.get("popularity_hint") or 0), int(item.get("popularity_hint") or 0))
        if len(clean_text(item.get("summary"))) > len(clean_text(prev.get("summary"))):
            prev["summary"] = item.get("summary")
    return list(seen.values())


def priority(item):
    score = 0
    score += min(int(item.get("popularity_hint") or 0), 10**7) / 1000.0
    score += len(item.get("aggregated_sources", [])) * 50
    if item.get("source") in {"hn", "github-trending", "rss"}:
        score += 10
    return score


def parse_source_token(token: str):
    if token.startswith("rss:"):
        return "rss", {"feed_url": token[4:]}
    return token, {}


def ensure_safe_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported URL scheme: {parsed.scheme}")


def main():
    ap = argparse.ArgumentParser(description="Safely aggregate news from multiple sources")
    ap.add_argument("--sources", nargs="+", required=True, help="Sources like hn github-trending baidu-hot weibo-hot rss:https://example.com/feed.xml")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--topic", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    source_map = {
        "hn": SOURCES_DIR / "hn_source.py",
        "github-trending": SOURCES_DIR / "github_trending_source.py",
        "rss": SOURCES_DIR / "rss_source.py",
        "baidu-hot": SOURCES_DIR / "baidu_source.py",
        "weibo-hot": SOURCES_DIR / "weibo_source.py",
    }

    all_items = []
    errors = []

    for token in args.sources:
        source_name, extra = parse_source_token(token)
        path = source_map.get(source_name)
        if not path or not path.exists():
            errors.append({"source": token, "error": "unsupported source"})
            continue
        if source_name == "rss":
            ensure_safe_url(extra["feed_url"])
        try:
            module = load_module(source_name.replace("-", "_"), path)
            items = module.fetch(limit=args.limit, topic=args.topic, **extra)
            for item in items or []:
                item["title"] = clean_text(item.get("title"))
                item["summary"] = clean_text(item.get("summary"))
                item["source"] = item.get("source") or source_name
                item["trust_level"] = "untrusted"
                item.setdefault("aggregated_sources", [item["source"]])
                all_items.append(item)
        except Exception as e:
            errors.append({"source": token, "error": str(e)})

    deduped = dedupe_items(all_items)
    deduped.sort(key=priority, reverse=True)
    deduped = deduped[: args.limit]

    result = {
        "sources": args.sources,
        "topic": args.topic,
        "count": len(deduped),
        "errors": errors,
        "items": deduped,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"News briefing ({len(deduped)} items)")
    if args.topic:
        print(f"Topic: {args.topic}")
    for idx, item in enumerate(deduped, 1):
        srcs = ", ".join(item.get("aggregated_sources", [item.get("source", "unknown")]))
        print(f"{idx}. {item.get('title','(no title)')}")
        if item.get("summary"):
            print(f"   {item['summary'][:240]}")
        print(f"   Source: {srcs}")
        if item.get("url"):
            print(f"   URL: {item['url']}")
    if errors:
        print("\nPartial source failures:")
        for err in errors:
            print(f"- {err['source']}: {err['error']}")


if __name__ == "__main__":
    main()
