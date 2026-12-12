# 06 Context Engineering

## What this chapter answers

- What should be in context, and what should be left out?
- How is structured context different from dumping logs into a prompt?
- How is the context budget allocated, and what gets cut first?
- How is context built and invalidated?
- Why do long contexts get rejected or become less useful?

## Core concepts

Context is everything sent to the model in one request. It is not memory. Context engineering is the discipline of selection:

```mermaid
flowchart LR
  S[State] --> C[Compact facts]
  E[Events] --> W[Window]
  K[Knowledge] --> R[Retrieved rows]
  C --> P[Prompt]
  W --> P
  R --> P
```

| Layer | Include | Avoid |
|---|---|---|
| System prompt | Role, rules, boundaries | Match-by-match log dumps |
| Current facts | Champion, items, augments, enemies | Every historical event |
| Event window | Recent important events | All kills and purchases |
| Knowledge | Rows relevant to the question | Entire guides |

![Context budget](../../../../assets/media/diagrams/chapters-en/06-context-engineering.gif)

*Figure: Context is cut down from raw logs to facts, compact data and a budgeted prompt; 7,800/8,000 is a hard constraint.*

### A context-construction trace

| Stage | What happens | Check |
|---|---|---|
| 1. State | `game-memory` provides current match state | Complete, current match only |
| 2. Facts | Build the facts needed for this turn | Candidate vs owned separated |
| 3. Compact | Trim events, enemies and observations by stage | Trigger reason preserved |
| 4. Budget fit | `fitPromptBudget` trims to budget | Output reserve respected |
| 5. Prompt | Rules + facts + task + output format | Rules were not trimmed |
| 6. Validity | Record evidence version; expire old replies | Stale advice cannot be reused |

### Budget: reserve output before input

A common mistake is counting only input tokens and forgetting the model must answer. Illustrative split (adjust to window and task):

| Area | Suggested share | Content |
|---|---:|---|
| System rules | 10–15% | Role, safety, output format |
| Current facts | 20–25% | Stage, champion, items, owned augments |
| Event window | 10–15% | Recent key events and triggers |
| Knowledge/RAG | 20–30% | Rows relevant to the question |
| Output reserve | 20–30% | Reply, tool arguments, retry room |

Jinbao's hard limit is 7,800 / 8,000; **8,000 is the window, not the available input budget**. Exceeding the gateway limit is not “slow model”; the request may be rejected.

### Trimming order when over budget

| Priority | Content | Action |
|---|---|---|
| 1 | Safety rules, output format | **Never trim** |
| 2 | Current facts (stage/hero/owned) | Keep only fields required by this stage |
| 3 | Trigger and recent key events | Keep last N; summarize the rest |
| 4 | Knowledge/RAG | Smaller top-k, shorter excerpts |
| 5 | Old events and conversation | Summarize or drop |
| 6 | Output reserve | Do not sacrifice output to save input |

Principle: **cut what can be re-retrieved or recomputed first**, and current-decision facts last.

### Context-quality metrics

Evidence relevance, evidence coverage, conflict rate, staleness rate, truncation rate, overflow-rejection rate, token cost and p95 latency. Shorter context with missing evidence can reduce task success.

### Common failure modes

Lost in the middle, over-trimming, conflicting facts, stale context, injected instructions inside retrieved data, and token-estimation errors. Put critical facts early/repeat them, define required fields per stage, resolve by version/source, add validity checks, separate data from instructions (Chapter 12), and use a real tokenizer with a safety margin.

## References

- [Lost in the Middle](https://arxiv.org/abs/2307.03172) (2023-07)
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) (~28k stars)
- [Building effective agents](https://www.anthropic.com/research/building-effective-agents) (2024-12)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | ~28k | Context, tools and human approval as principles |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | ~46k | State graphs and context passing |
| [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | ~82k | Context-engineering lessons |

## How this project does it

`cloud-agent.mjs` builds structured context rather than sending raw logs:

- `current_match_state`
- `equipment_decision`
- `client_context`
- `facts`

`lol-coaching-plan.js` compacts facts, for example by keeping only the last few events, observations and enemies. `auto-coach.mjs` applies prompt budgeting and stage-specific trimming so requests stay within gateway limits.

## Related work: SASH in Lumine 2

SASH splits context into two timescales: the last 24 seconds of frames for action continuity, and up to 15 reasoning episodes for long-horizon goals, combined within a 128K context.

The lesson is to layer context by timescale rather than simply adding more text. Jinbao trims by fact fields; it does not yet keep stage-level reasoning summaries as a separate context layer.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)

## Pitfalls

- Dumping every log line increases latency and hides key facts.
- Mixing candidate and owned augments makes the model reason from false premises.
- Leaving enemy items out without marking them unknown invites the model to invent threats.
- Truncating only by length, not by field relevance, still exceeds budgets.
- Reusing an old reply after the state changes produces stale advice.

## Research Extension: context engineering as a system

> Paper: **A Survey of Context Engineering for Large Language Models** ([arXiv:2507.13334](https://arxiv.org/abs/2507.13334)).

**Key finding**: context is a system of instructions, knowledge, tools, memory, and state; the survey categorizes retrieval, compression, orchestration, and failure modes.

**Relation to this chapter**: the budget funnel (logs → facts → compact → prompt) is one instance of context engineering; the survey provides a broader taxonomy.

**Open question**: measure context quality by relevance, coverage, conflict rate, and staleness, not only token count.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you avoid context corruption when the window is limited?

> Source: [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md), [Alibaba Cloud 65 questions](https://developer.aliyun.com/article/1739618).

**Question**: Adding more history makes results worse. Why, and how do you design context?

**Answer skeleton**
1. **Conclusion**: more context is not better. Irrelevant text dilutes attention, and models suffer from lost-in-the-middle. Select evidence for the current task instead of only truncating length.
2. **Mechanism**: use the chapter figure: raw logs → field trimming → `compact` → prompt; the 7,800/8,000 budget is a hard boundary.
3. **Project**: `cloud-agent` sends only `current_match_state`, `equipment_decision`, `client_context`, and `facts`; `compact` keeps the last six events, three triggering observations, and at most five enemies. Offers and owned augments are separate; unknown is explicit.
4. **Trade-offs**: aggressive trimming saves tokens but may drop key evidence; the stage task decides what must stay. After context changes, run a validity check instead of reusing old advice.

**Follow-up**: How do you measure context quality?  
**Answer**: Task accuracy, evidence hit rate, overflow-rejection rate, p95 latency, and cost; prompt length alone is not a quality metric.

**Follow-up 2: What if two facts in context conflict?**  
**Answer**: Resolve by source authority, timestamp/version, confidence and explicit confirmation. If unresolved, mark `unknown` and tell the model not to guess. Current external data wins; old memory is only a hint.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Context engineering is about relevance, structure and verifiability, not simply a longer prompt.
