# 10 RAG and Knowledge

## What this chapter answers

- What knowledge does a game agent need?
- How should indexing, chunking and metadata be designed?
- How are retrieved rows validated, ranked and placed into context?
- What do hybrid retrieval and reranking each solve?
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

### A RAG trace

| Stage | What happens | Check |
|---|---|---|
| 1. Query | Build a query from the question/facts | Version, champion and item context |
| 2. Normalize | Names, aliases, lookalikes | Missing terms → `unknown` |
| 3. Retrieve | Structured filter + keyword/vector recall | Patch, mode, champion filters |
| 4. Rerank | Rank candidate passages | Relevance, authority, freshness |
| 5. Verify | Check names/version/conflicts/source | Do not inject if mismatch |
| 6. Trim | Fit the token budget | Keep citations and key sentences |
| 7. Generate/Cite | Answer with evidence | Allow “unknown” without evidence |

### Indexing and chunking

| Data | Index | Metadata |
|---|---|---|
| Champion/item/augment data | Structured table + name index | Patch, aliases |
| Guides/long docs | Title/paragraph chunks | Source, author, patch, time |
| Win rates/rankings | Snapshot table | Sample size, timestamp, mode |
| Match facts | No long-term index | matchId, time, player |

Prefer **structured fields** for game data; do not shred everything into a vector store. Chunks must trace back to the source and version.

### Retrieval strategies

| Strategy | Good at | Cost |
|---|---|---|
| BM25/keyword | Exact names, error codes, item names | Weak semantic recall |
| Vector | Natural language and paraphrases | Weak on proper nouns/versions |
| Hybrid | Complementary recall | Score normalization/fusion |
| Rerank | Precision on the top candidates | Extra latency/cost |
| Structured filter | Hard patch/mode/champion constraints | Depends on metadata |

Typical flow: structured filter → keyword/vector recall in parallel → RRF/weighted fusion → rerank → budget trim.

### Version and freshness

Attach `version`/`patch`/`source`/`updated_at` to every row; filter to the current patch; downweight or expire old guides; prefer current official sources on conflict; mark unresolved conflicts unknown.

### Evaluation layers

Retrieval (Recall@K/MRR/nDCG), ranking (top-K hit after rerank), generation (faithfulness/relevance/citation), end-to-end (answer accuracy/latency/cost), and security (injection/over-permission/sensitive data). Without labels, start with small human review and bad cases.

### Failure modes

Missing vocabulary, stale versions, retrieved-but-irrelevant rows, conflicting evidence, context budget squeeze, and missing citations. Fix with aliases/unknown, version filters, reranking, source/time resolution, trimming, and mandatory citation or “unknown.”

### RAG vs long context vs fine-tuning

Use RAG when knowledge changes and citations/permissions matter; fine-tuning for a stable output/reasoning pattern; long context when material is fixed and the window is enough. They can be combined.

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

## Research Extension: Self-RAG, retrieve on demand and self-critique

> Paper: **Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection** (ICLR 2024, [arXiv:2310.11511](https://arxiv.org/abs/2310.11511)).

**Key finding**: reflection tokens let the model decide whether to retrieve, whether evidence is relevant/supportive/useful, and improve factuality and citation accuracy.

**Relation to this chapter**: the chapter checks names, versions, and freshness; Self-RAG turns “should we retrieve and is it right?” into a learned policy.

**Open question**: handle stale game knowledge and version conflicts — automatically downweight old guides after a patch.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you evaluate RAG, and when do you use hybrid retrieval or reranking?

> Source: [Taotian Agent interview](https://github.com/yuyouyu32/llm-interview), [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md).

**Question**: The knowledge base contains the answer, but the model answers incorrectly. Is it retrieval, ranking, or generation?

**Answer skeleton**
1. **Conclusion**: evaluate in layers: retrieval with Recall@K/MRR/nDCG, generation with faithfulness/relevance, end-to-end with answer accuracy, latency, and cost.
2. **Mechanism**: use the chapter figure: question → retrieve → validate name/version/freshness → trim → context. Missing terms must be marked unknown, not guessed.
3. **Project**: Jinbao uses local JSON snapshots plus search tools, not a vector database. It normalizes names and checks version/freshness before trimming to budget. Missing names, stale versions, or oversized results break RAG.
4. **Trade-offs**: hybrid retrieval (BM25 + vectors + RRF) improves recall but adds latency and tuning; reranking improves precision but costs more. Without labels, start with small human evaluation and bad-case analysis.

**Follow-up**: RAG or fine-tuning?  
**Answer**: RAG for new knowledge; fine-tuning when the model must learn a stable output/reasoning pattern. Most applications start with RAG.

**Follow-up 2: RAG or long context?**  
**Answer**: Depends on update cadence, citations, cost and attention decay. Fixed material with enough window is simpler as long context; frequently changing knowledge with source/permission isolation favors RAG. They can combine: retrieve, then place high-value passages into a longer context.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

RAG requires data versioning, name validation and result trimming; a vector store alone is not a solution.
