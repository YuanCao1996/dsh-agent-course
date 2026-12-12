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

## Research Extension: AgentDojo and prompt injection through tools

> Paper: **AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents** (NeurIPS 2024, [arXiv:2406.13352](https://arxiv.org/abs/2406.13352)).

**Key finding**: 97 realistic tasks and 629 security cases show how untrusted tool outputs can hijack an Agent; existing attacks and defenses are both incomplete.

**Relation to this chapter**: tool boundaries and human approval are one defense layer; AgentDojo shows why data and instructions must be separated and tool outputs treated as untrusted.

**Open question**: migrate injection cases to OCR, web retrieval, and local files to build a game-agent security benchmark.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you prevent tool abuse, data leaks, and prompt injection?

> Source: [tool-calling interview guide](https://github.com/bcefghj/ai-agent-interview-guide), [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md).

**Question**: A user tricks the model into reading another user's data or calling a dangerous tool. What stops it?

**Answer skeleton**
1. **Conclusion**: the model never holds identity or secrets. The server checks the session user/tenant, tools follow least privilege, sensitive actions require human approval, and every call is auditable.
2. **Mechanism**: use the chapter figure: the model proposes a structured tool call; schema, permissions/approval, and the host execute it. Free coordinates, shell, arbitrary URLs, and unapproved writes are outside the action space.
3. **Project**: Jinbao is advice-only, with no real-client keyboard/mouse automation; fixture operations are local; the release excludes simulation/automation tools; users can disable broadcast/speech/overlay.
4. **Trade-offs**: safety adds friction and latency, but high-risk actions cannot rely on “the model is smart.” Treat prompt injection as untrusted input and sanitize tool outputs.

**Follow-up**: Is local execution safe?  
**Answer**: No. Custom games still run on a server; credentials, chat, and player names can leak. Local reduces operational risk, not data or compliance risk.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Safety is least privilege, human confirmation, auditability and an emergency stop.
