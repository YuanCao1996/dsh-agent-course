# 10 RAG 与知识库

## 本章要回答什么

- 游戏 Agent 需要什么样的知识库？
- 检索结果如何进入上下文？
- 为什么“知识库里有”不等于“模型会用”？

## 概念与问题

```mermaid
flowchart LR
  Q[Question/Facts] --> R[Retriever]
  R --> K[Knowledge rows]
  K --> C[Context]
  C --> M[Model]
```

| 数据类型 | 例子 | 更新频率 |
|---|---|---|
| 英雄/装备/强化基础数据 | 属性、效果、名称 | 版本更新 |
| 胜率/排名 | 英雄、强化、组合 | 定期 |
| 对局事实 | 当前装备、候选 | 实时 |
| 攻略/经验 | 打法、克制 | 版本相关 |

![RAG：检索只是中间一步](../../assets/media/diagrams/chapters/10-rag-and-knowledge.gif)

*图：检索之后还有名称、版本、新鲜度和预算校验；词表缺失应标记未知。*

## 参考文献

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401)（2020-05）
- [GraphRAG](https://arxiv.org/abs/2404.16130)（2024-04）
- [LangChain](https://github.com/langchain-ai/langchain)（约 150k star）、[Microsoft GraphRAG](https://github.com/microsoft/graphrag)（约 37k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [langchain-ai/langchain](https://github.com/langchain-ai/langchain) | 约 150k | 检索、工具、链式编排 |
| [microsoft/graphrag](https://github.com/microsoft/graphrag) | 约 37k | 图结构知识检索 |
| [MineDojo/MineDojo](https://github.com/MineDojo/MineDojo) | 约 2,286 | 游戏知识/任务数据组织 |

## 本项目怎么做

金宝的知识层包含：

- `tools/lol-companion/augment-names.json` / `augment-effects.json`
- `tools/lol-companion/item-names.json`
- `tools/lol-companion/champion-kits.json`
- `tools/dsh-onboarding/aram-ranking-snapshot.json`
- 云端知识/攻略检索工具

`tools/dsh-coach-server/lib/index.js` 提供搜索工具；`cloud-agent.mjs` 把检索结果压进上下文。

### 代码片段

```js
const result = await search({ game: 'lol', query: champion, filter: { _type: 'augments' } })
```

## 踩过的坑

- 词表缺失：新强化名不在名单里，被当成未知。
- 名称形近字：OCR 或模型改写导致匹配失败。
- 检索结果太旧：版本更新后仍用旧胜率。
- 检索结果太长：挤占上下文预算。
- 只信检索、不做事实校验：错误描述被播出去。

## 小结

RAG 的关键是**数据版本、名称校验、结果裁剪**；不是“接一个向量库”就结束。
