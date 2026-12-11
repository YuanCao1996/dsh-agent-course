# 10 RAG and Knowledge

## What this chapter answers

- What knowledge does a game agent need?
- How do retrieved rows enter context?
- Why does "it is in the knowledge base" not mean "the model will use it"?

## Core concepts

```mermaid
flowchart LR
  Q[Question or facts] --> R[Retriever]
  R --> K[Knowledge rows]
  K --> C[Context]
  C --> M[Model]
```

| Data | Example | Update cadence |
|---|---|---|
| Champion/item/augment data | Effects, names | Patch |
| Win rates/rankings | Champion and augment combinations | Periodic |
| Match facts | Current items and offers | Real time |
| Guides | Matchups and strategies | Patch-dependent |

![RAG pipeline](../../../../assets/media/diagrams/chapters-en/10-rag-and-knowledge.gif)

*Figure: Retrieval is only one step: validate names, versions and freshness, then trim before the context window.*

## References

- [RAG](https://arxiv.org/abs/2005.11401) (2020-05)
- [GraphRAG](https://arxiv.org/abs/2404.16130) (2024-04)
- [LangChain](https://github.com/langchain-ai/langchain) (~150k stars)
- [Microsoft GraphRAG](https://github.com/microsoft/graphrag) (~37k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [langchain-ai/langchain](https://github.com/langchain-ai/langchain) | ~150k | Retrieval, tools and orchestration |
| [microsoft/graphrag](https://github.com/microsoft/graphrag) | ~37k | Graph-structured knowledge retrieval |
| [MineDojo/MineDojo](https://github.com/MineDojo/MineDojo) | ~2,286 | Game knowledge and task data organization |

## How this project does it

Jinbao maintains local game data such as augment names/effects, item names, champion kits and ranked snapshots. The coach server exposes search tools; the cloud agent compresses retrieved rows into context.

Retrieval must be versioned, name-validated and trimmed. A retrieved row is a candidate fact, not an unquestionable truth.

## Pitfalls

- Missing vocabulary causes new augments to be treated as unknown.
- OCR or model spelling variants break exact-name matching.
- Stale ranked snapshots survive a patch.
- Long retrieval results consume the context budget.
- Trusting retrieval without validation broadcasts incorrect descriptions.

## Summary

RAG requires data versioning, name validation and result trimming; a vector store alone is not a solution.
