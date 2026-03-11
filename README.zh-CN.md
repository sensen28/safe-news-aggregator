# safe-news-aggregator

[English](./README.md) | **简体中文**

这是一个面向 OpenClaw 的安全、只读新闻聚合项目。

这个仓库包含两部分：

- OpenClaw 技能入口：`skills/safe-news-aggregator/SKILL.md`
- 便于长期维护的项目代码：`projects/safe-news-aggregator/`

它的目标是从多个外部新闻源抓取内容，做统一归一化、标记为不可信外部输入（untrusted）、对重复新闻去重，并让结果更方便进一步加工成简报。

## 仓库结构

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

## 主要项目文档

- 英文项目文档：`projects/safe-news-aggregator/README.md`
- 中文项目文档：`projects/safe-news-aggregator/README.zh-CN.md`

## 当前支持

- Hacker News
- GitHub Trending
- RSS / Atom 订阅源
- 百度热点
- 微博热搜

## 设计原则

- 默认只读
- 所有抓取内容都视为不可信输入
- 保留来源信息
- 技能说明与实现代码分离
- 数据源适配器易于扩展
