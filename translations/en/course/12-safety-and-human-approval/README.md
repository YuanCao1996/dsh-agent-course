# 12 Safety and Human Approval

## What this chapter answers

- Why does "can act" not mean "should act automatically"?
- Which actions require human confirmation?
- Why does local simulation still need a safety boundary?

## Core concepts

```mermaid
flowchart LR
  P[Proposal] --> C{Policy check}
  C -->|allow| A[Action]
  C -->|block| H[Human review]
  H --> A
  A --> L[Audit log]
```

| Risk | Example | Mitigation |
|---|---|---|
| Account/compliance | Real-client automation | Prohibit |
| Misoperation | Wrong target or purchase | Whitelist and confirmation |
| Data | Credentials, chat, player names | Minimize and redact |
| Cost | Infinite model loop | Budgets and step limits |
| Explainability | Action without rationale | Record evidence |

![Tool boundary](../../../../assets/media/diagrams/chapters-en/12-safety-and-human-approval.gif)

*Figure: The model requests a tool; the host validates, approves and executes. Free coordinates, shell and unapproved writes stay outside the action space.*

## References

- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) (~28k stars)
- [AutoGen](https://github.com/microsoft/autogen) (~62k stars)
- [Shielded reinforcement learning survey](https://www.sciencedirect.com/science/article/pii/S2667305326001031) (2026)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | ~28k | Human approval and recoverable execution |
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Human-in-the-loop patterns |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | ~38k | Auditing decisions and actions |

## How this project does it

Jinbao deliberately stays advice-only:

- model output goes to speech and overlay, not to real client input;
- no real-client keyboard/mouse automation;
- fixture operations are local only;
- the release package excludes simulation and automation tools.

The simulation harness includes a real-client process check and aborts when one is running.

## Related work: Lumine 2's safety warning

Lumine 2 warns that OS-level input is not confined to the game window, that its server has no authentication and listens on `0.0.0.0`, and that users should isolate the environment, restrict the account and supervise runs.

This reinforces the point: stronger capability requires stronger execution boundaries. Jinbao's advice-only + fixture choice is a risk decision, not a technical limitation.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)

## Pitfalls

- Treating "local" as risk-free; custom games still run on Riot servers.
- Copying real credentials into an isolated test directory for convenience.
- Having no emergency stop when the agent loops.
- Logging only successful actions, making incidents hard to reconstruct.

## Summary

Safety is least privilege, human confirmation, auditability and an emergency stop.
