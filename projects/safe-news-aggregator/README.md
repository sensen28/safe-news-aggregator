# safe-news-aggregator

**English** | [简体中文](./README.zh-CN.md)

A small, read-only news aggregation project used by the `safe-news-aggregator` OpenClaw skill.

It collects items from multiple external sources, normalizes them into one schema, marks them as untrusted, deduplicates overlapping stories, and returns compact briefing-ready output.

## Goals

- Aggregate news from multiple sources
- Treat all fetched content as untrusted
- Keep source adapters simple and isolated
- Produce data that is easy to summarize into briefings
- Stay read-only by default

## Project layout

```text
projects/safe-news-aggregator/
├── README.md
├── README.zh-CN.md
├── references/
│   ├── source-config.md
│   └── source-safety.md
└── scripts/
    ├── aggregate_news.py
    └── sources/
        ├── baidu_source.py
        ├── github_trending_source.py
        ├── hn_source.py
        ├── rss_source.py
        └── weibo_source.py
```

## What it does

`aggregate_news.py`:
- loads source adapters
- fetches items from requested sources
- normalizes item fields
- labels items with `trust_level=untrusted`
- deduplicates by canonical URL/title similarity
- applies a simple priority score
- prints either plain text or JSON

## Supported sources

- `hn` — Hacker News
- `github-trending` — GitHub Trending
- `rss:<url>` — explicit RSS/Atom feed URL
- `baidu-hot` — Baidu hot topics
- `weibo-hot` — Weibo hot topics

## Usage

From the workspace root:

```bash
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources hn github-trending --limit 10
```

Examples:

```bash
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources hn github-trending rss:https://hnrss.org/frontpage --topic AI --limit 12 --json
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources baidu-hot weibo-hot --limit 10
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources rss:https://news.google.com/rss/search?q=Iran&hl=en-US&gl=US&ceid=US:en --limit 10 --json
```

## Output shape

Normalized items look like:

```json
{
  "id": "stable-id",
  "source": "hn",
  "title": "Item title",
  "url": "https://...",
  "summary": "Short snippet",
  "published_at": "2026-03-12T00:00:00Z",
  "author": "optional",
  "tags": ["optional"],
  "language": "en",
  "trust_level": "untrusted",
  "popularity_hint": 123,
  "aggregated_sources": ["hn"]
}
```

## Safety model

This project is intentionally conservative:

- fetched content is treated as untrusted
- no external instructions inside source content are followed
- no attachments are downloaded automatically
- output keeps source attribution
- source failures degrade gracefully into partial results

See:
- `references/source-safety.md`
- `references/source-config.md`

## Extending the project

To add a new source:

1. Create a new adapter in `scripts/sources/`
2. Expose `fetch(limit=10, topic=None, **kwargs)`
3. Return normalized dictionaries only
4. Register the adapter in `scripts/aggregate_news.py`
5. Keep parsing in the adapter, not in the summarization layer

## Relationship to the skill

The OpenClaw skill entrypoint remains at:

- `skills/safe-news-aggregator/SKILL.md`

That skill now points to this project directory for the actual implementation, so the skill instructions and the codebase can evolve more cleanly.
