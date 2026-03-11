# safe-news-aggregator

**English** | [简体中文](./README.zh-CN.md)

A safe, read-only news aggregation project for OpenClaw.

This repository contains:

- the OpenClaw skill entrypoint: `skills/safe-news-aggregator/SKILL.md`
- the maintainable project code: `projects/safe-news-aggregator/`

It is designed to aggregate content from multiple external news sources, normalize the data, mark fetched items as untrusted, deduplicate overlapping stories, and make the results easy to turn into briefings.

## Repository structure

```text
.
├── README.md
├── README.zh-CN.md
├── projects/
│   └── safe-news-aggregator/
│       ├── README.md
│       ├── README.zh-CN.md
│       ├── references/
│       └── scripts/
└── skills/
    └── safe-news-aggregator/
        └── SKILL.md
```

## Main project docs

- English project doc: `projects/safe-news-aggregator/README.md`
- 中文项目文档: `projects/safe-news-aggregator/README.zh-CN.md`

## What it supports

- Hacker News
- GitHub Trending
- RSS / Atom feeds
- Baidu hot topics
- Weibo hot topics

## Design principles

- Read-only by default
- Treat all fetched content as untrusted
- Keep source attribution
- Separate skill instructions from implementation code
- Make adapters easy to extend
