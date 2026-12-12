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

## 科研延伸：Self-RAG：按需检索与自我反思

> 论文：**Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection（ICLR 2024）**，[原文](https://arxiv.org/abs/2310.11511)。
>
> **核心发现**：用 reflection token 让模型判断是否检索、证据是否相关/支持结论/有用；在开放域 QA、推理和事实核查上提升事实性与引用准确率。
>
> **与本章的关系**：本章强调名称/版本/新鲜度校验；Self-RAG 把“要不要查、查得对不对”变成可学习策略。
>
> **可继续研究**：研究游戏知识的时效性与冲突：版本更新后，旧攻略如何被自动降权。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：RAG 系统怎么评估？混合检索和 Rerank 怎么用？

> 来源：[淘天 Agent 一面 RAG 记录](https://github.com/yuyouyu32/llm-interview)、[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)。

**题目**：知识库“有答案”但模型答错，你怎么定位是检索、排序还是生成的问题？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：分层评估：检索看 Recall@K/MRR/nDCG，生成看 Faithfulness/相关性，端到端看答案正确率、延迟和成本。
2. **画机制**：对照本章图，问题 → 检索 → 名称/版本/新鲜度校验 → 裁剪 → 上下文；词表缺失要标记未知，不能猜。
3. **落到本项目**：金宝的知识层是本地 JSON 快照 + 搜索工具，不接向量库；先做名称归一、版本/新鲜度校验，再按预算裁剪。名称对不上、版本过期、结果太长，都会让 RAG 失效。
4. **讲权衡**：混合检索（BM25+向量+RRF）提升召回，但增加延迟和调参成本；Rerank 提精度但更贵。没有标注集时，先做小规模人工评估和 bad case 分析。

**面试官追问**：RAG 和微调怎么选？  
**答**：让模型“知道新知识”优先 RAG；让模型“稳定学会某种输出/推理模式”才考虑微调。多数应用先 RAG。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

RAG 的关键是**数据版本、名称校验、结果裁剪**；不是“接一个向量库”就结束。
