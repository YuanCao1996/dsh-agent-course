# 快速上升项目扫描

## 为什么要单独扫描

成熟的高星榜单会漏掉“刚发布但增长很快”的项目。Lumine 2 就是一个例子：

- 2026-11-30 创建；
- 2026-12-01 技术报告；
- 几天内约 643 star；
- 不在旧版 awesome list 里。

## 每周检查

### 1. GitHub 搜索

```text
created:>YYYY-MM-DD stars:>100
topic:ai-agents pushed:>YYYY-MM-DD
topic:game-ai stars:>50
topic:llm-agent stars:>100
```

### 2. 趋势/榜单

- GitHub Trending
- Hugging Face Trending / Papers
- arXiv cs.AI / cs.CL 最近 7 天
- X / Reddit / Hacker News 的 Show HN

### 3. 关键词

```text
game agent
generalist agent
computer use
GUI agent
embodied agent
long-horizon agent
real-time agent
```

## 记录表

| 日期 | 项目 | Star | 创建时间 | 是否相关 | 备注 |
|---|---|---:|---|---|---|
| 2026-12-05 | LumineResearch/Lumine2 | 643 | 2026-11-30 | 高 | 通用游戏 Agent，SASH 记忆 |

## 评估问题

- 它是论文/系统/课程/插件中的哪一类？
- 有没有官方代码、权重、数据？
- 声称的结果能否复现？
- 与我们的安全边界冲突吗？
- 能补课程哪一章？
