# 07 Memory

## What this chapter answers

- How do context, memory and logs differ?
- What should a match-memory store keep?
- Why is cross-match memory more dangerous?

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

## Summary

Useful memory is retrievable, expirable and isolated by match and player.
