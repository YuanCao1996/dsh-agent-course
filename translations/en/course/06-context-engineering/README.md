# 06 Context Engineering

## What this chapter answers

- What should be in context, and what should be left out?
- How is structured context different from dumping logs into a prompt?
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

## Summary

Context engineering is about relevance, structure and verifiability, not simply a longer prompt.
