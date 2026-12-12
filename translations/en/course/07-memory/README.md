# 07 Memory

## What this chapter answers

- How do context, memory and logs differ?
- What should a match-memory store keep, and in what structure?
- How is memory written, retrieved, updated and forgotten?
- How are conflicting memories resolved, and how is cross-match contamination prevented?
- Why is cross-match memory more privacy-sensitive?

## Core concepts

```mermaid
flowchart TB
  L[Raw logs] --> S[Snapshot]
  S --> C[Current context]
  S --> M[Memory store]
  M --> C
```

| Layer | Lifetime | Example |
|---|---|---|
| Raw logs | Match or longer | `logs/lol-live-*.jsonl` |
| Match snapshot | Current match | `game-memory.js` |
| Current context | One request | `cloud-agent.mjs` |
| Cross-match memory | Multiple matches | Preferences, with explicit consent |

### Types of memory

| Type | Stores | Jinbao example |
|---|---|---|
| Working | Temporary state for the current step | Current stage, pending trigger |
| Episodic | What happened | Key events and broadcasts in a match |
| Semantic | Stable facts/preferences | Champion preference, common build |
| Procedural | How to do something | Stage playbook, skill/tool usage |

The psychology labels are optional; what matters is an explicit **lifecycle and retrieval entry point**. Otherwise “memory” is just a log.

### A memory lifecycle trace

| Stage | What happens | Check |
|---|---|---|
| 1. Event | Kill, purchase, augment choice | Belongs to the current match |
| 2. Extract | Build a structured memory item | Fact, not model inference |
| 3. Write | Source, time, scope, confidence, TTL | Permission and redaction |
| 4. Retrieve | Filter by user/match/semantics/time | Current scope only |
| 5. Rank | recency + relevance + importance + confidence | Conflicts flagged |
| 6. Inject | Trim and enter this turn's context | Source and freshness included |
| 7. Forget | TTL, user deletion, match cleanup | Really deleted, not just hidden |

### Minimum memory schema

```text
id, type, scope, source, created_at, updated_at,
confidence, ttl, version, content, evidence_ref
```

Every item should answer: where did it come from, who owns it, when was it true, how confident are we, and when does it expire?

### Conflict resolution and forgetting

| Case | Policy |
|---|---|
| New vs old | Newer version/timestamp wins; mark old `superseded` |
| Source conflict | Live external data > user confirmation > tool verification > model inference |
| Confidence conflict | Higher confidence wins; if close, mark `unknown` |
| Scope conflict | Current match > cross-match preference; cross-match is a hint |
| User deletion | Hard delete or irreversibly de-identify, with an audit record |
| TTL expiry | Filter on read and clean up periodically |

### Memory retrieval ranking

Do not rely on vector top-k alone. Score by recency, relevance, importance, confidence and scope; then deduplicate, flag conflicts and trim to the context budget.

### Privacy and consent

Cross-match memory requires explicit consent and is off by default. Minimize data (no chat text, player names or account data), support view/export/delete, isolate users/matches, and audit writes and reads.

### Failure modes

Logs treated as memory, cross-match contamination, wrong attribution (teammate augment counted as the player's), write-only stores, unbounded growth, privacy leaks. Fix with snapshots + matchId checks, scope filters, player identity, retrieval metrics, TTL/archiving, redaction/consent/deletion.

### Memory metrics

Retrieval hit rate, contamination rate, conflict rate, staleness rate, storage/retrieval latency, deletion completion and audit coverage.

![Memory layers](../../../../assets/media/diagrams/chapters-en/07-memory.gif)

*Figure: Logs, match snapshot, turn context and cross-match preferences; read by matchId/TTL and isolate privacy.*

## References

- [MemGPT](https://arxiv.org/abs/2310.08560) (2023-10)
- [Generative Agents](https://arxiv.org/abs/2304.03442) (2023-04)
- [Voyager](https://arxiv.org/abs/2305.16291) (2023-05)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) | ~22k | Memory stream and reflection |
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | ~7.3k | Skill memory across tasks |
| [CraftJarvis/JARVIS-1](https://github.com/CraftJarvis/JARVIS-1) | ~417 | Multimodal memory |
| [letta-ai/letta](https://github.com/letta-ai/letta) | ~20k | Tiered memory implementation |

## How this project does it

`game-memory.js` stores match snapshots, exposes recent facts and provides an event window to the cloud agent. `overlay-state.mjs` projects state for display; it is not model memory.

A memory API should answer: which match, which player, which version, and when does it expire? Cross-match preferences must be explicit and privacy-reviewed.

## Related work: reasoning-episode memory

Lumine 2 stores reasoning episodes in addition to recent frames and feeds them back later. This is closer to long-horizon human memory: it keeps not only state, but why a decision was made.

Jinbao's `game-memory.js` is centered on match snapshots and event windows. A stage-decision summary layer is worth exploring, after solving expiry, deduplication and privacy.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)

## Pitfalls

- Reparsing raw logs on every turn is slow and may read the wrong match.
- Reusing a snapshot after the match ends requires match ID and status checks.
- Cross-match contamination carries the previous champion or augment into the next match.
- Storing player names, chat or account data without minimization creates privacy risk.
- A write-only memory store with no retrieval path is not useful.

## Research Extension: A-MEM and evolving memory

> Paper: **A-MEM: Agentic Memory for LLM Agents** (NeurIPS 2025, [arXiv:2502.12110](https://arxiv.org/abs/2502.12110)).

**Key finding**: inspired by Zettelkasten, new memories become structured notes with context, keywords, and tags; links to historical notes and memory evolution update old representations.

**Relation to this chapter**: the chapter's memory layers are engineering snapshots; A-MEM adds a network view, especially linking and evolution.

**Open question**: detect, roll back, and isolate contaminated memories; study memory conflict resolution at scale.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you design Agent memory and prevent long-term contamination?

> Source: [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md), [Alibaba Cloud 65 questions](https://developer.aliyun.com/article/1739618).

**Question**: What belongs in working, short-term, and long-term memory? How do you resolve conflicts and expiry?

**Answer skeleton**
1. **Conclusion**: layer by lifecycle: working memory for the current step, short-term for the session, long-term for cross-session preferences/experience. Current external facts win over old memory.
2. **Mechanism**: use the chapter figure: logs → match snapshot → turn context → cross-match preferences; read by `matchId`/TTL and isolate privacy.
3. **Project**: `game-memory` stores snapshots, events, item/augment changes, and broadcast history; `currentFacts` supplies current-match facts to the cloud Agent; cross-match preferences are hints, never “owned” in this match.
4. **Trade-offs**: write only confirmed/tool-verified facts; read with user/match hard filters; resolve conflicts with timestamps, confidence, and explicit confirmation, not blind overwrite.

**Follow-up**: Is more memory better?  
**Answer**: No. Redundancy increases retrieval latency and distracts the model. Deduplicate, summarize, expire, and keep provenance.

**Follow-up 2: How do you guarantee a user's deletion request really removes memory?**  
**Answer**: Delete from the primary store, retrieval index, caches/summaries and backup policy; make it irreversible or controlled-audit; then verify retrieval cannot recall it through an old summary or vector index.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Useful memory is retrievable, expirable and isolated by match and player.
