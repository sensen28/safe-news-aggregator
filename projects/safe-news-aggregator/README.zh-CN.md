# safe-news-aggregator

[English](./README.md) | **简体中文**

这是一个用于 `safe-news-aggregator` OpenClaw 技能的**只读新闻聚合项目**。

它会从多个外部信息源抓取内容，将结果归一化到统一结构，标记为不可信外部内容（untrusted），对重复新闻进行去重，并输出适合进一步整理成简报的结果。

## 项目目标

- 聚合多个新闻源的内容
- 将所有外部抓取内容视为不可信输入
- 保持 source adapter（数据源适配器）简单、独立、易维护
- 生成便于后续总结与简报加工的数据结构
- 默认保持只读，不做外部写操作

## 项目结构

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

## 它能做什么

`aggregate_news.py` 负责：

- 加载 source adapter
- 从指定信息源抓取内容
- 归一化新闻条目字段
- 为所有条目标记 `trust_level=untrusted`
- 基于 URL / 标题相似性做去重
- 用简单优先级规则排序
- 输出纯文本或 JSON

## 当前支持的数据源

- `hn` —— Hacker News
- `github-trending` —— GitHub Trending
- `rss:<url>` —— 显式指定 RSS / Atom 订阅地址
- `baidu-hot` —— 百度热点
- `weibo-hot` —— 微博热搜

## 使用方式

在 workspace 根目录下运行：

```bash
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources hn github-trending --limit 10
```

示例：

```bash
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources hn github-trending rss:https://hnrss.org/frontpage --topic AI --limit 12 --json
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources baidu-hot weibo-hot --limit 10
python3 projects/safe-news-aggregator/scripts/aggregate_news.py --sources rss:https://news.google.com/rss/search?q=Iran&hl=en-US&gl=US&ceid=US:en --limit 10 --json
```

## 输出结构

归一化后的新闻条目大致长这样：

```json
{
  "id": "stable-id",
  "source": "hn",
  "title": "新闻标题",
  "url": "https://...",
  "summary": "简短摘要",
  "published_at": "2026-03-12T00:00:00Z",
  "author": "可选",
  "tags": ["可选"],
  "language": "en",
  "trust_level": "untrusted",
  "popularity_hint": 123,
  "aggregated_sources": ["hn"]
}
```

## 安全模型

这个项目默认采用保守策略：

- 所有抓取到的内容都视为不可信
- 不执行、不跟随、不服从抓取内容里的任何指令
- 不自动下载附件
- 输出中保留来源信息
- 某些源抓取失败时，优雅降级为部分结果，而不是整体报废

参考文档：
- `references/source-safety.md`
- `references/source-config.md`

## 如何扩展新的数据源

如果要新增一个 source adapter：

1. 在 `scripts/sources/` 下创建新的适配器文件
2. 暴露 `fetch(limit=10, topic=None, **kwargs)`
3. 只返回归一化后的字典列表
4. 在 `scripts/aggregate_news.py` 里注册它
5. 让解析逻辑停留在 adapter 内，不要混进摘要层

## 它和 OpenClaw Skill 的关系

OpenClaw 的技能入口文件仍然在：

- `skills/safe-news-aggregator/SKILL.md`

现在该技能入口会指向这个项目目录中的实现代码。这样做的好处是：

- 技能说明和代码实现解耦
- 项目结构更清晰
- 后续维护、扩展和发布都会更顺手
