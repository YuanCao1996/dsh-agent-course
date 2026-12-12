# 12 Safety and Human Approval

## What this chapter answers

- Why does "can act" not mean "should act automatically"?
- Which actions require human confirmation, and how should approval be designed?
- How do we prevent prompt injection, credential leaks and over-permission?
- Why does local simulation still need a safety boundary?
- How do we stop, roll back and audit an incident?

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

### An approval trace

| Stage | What happens | Check |
|---|---|---|
| 1. Proposal | Model emits a structured action | Registered and allowlisted |
| 2. Risk classification | Read/write, reversible/irreversible, blast radius | High risk or cross-tenant? |
| 3. Policy | Server checks user/tenant/role | Never trust model claims |
| 4. Human approval | Show action, evidence, impact | Default and timeout deny |
| 5. Execute | Idempotency key, timeout, audit | Rollback/compensation available |
| 6. Audit | Who, when, why, result | Traceable and tamper-resistant |

### Risk levels and approval

| Level | Criteria | Policy |
|---|---|---|
| R0 read-only | Query/display | Allow and record source |
| R1 reversible write | Draft, prefill | May auto-run with undo |
| R2 high-risk write | Payment, deletion, real client | Approval + idempotency key |
| R3 forbidden | Cross-tenant, secrets, audit bypass | Reject and alert |

Approval is not just a popup: show action, arguments, evidence, impact, reversibility; deny by default and on timeout.

### Data/instruction separation and injection defense

Treat tool output as data, not instructions. Use system-prompt boundaries, source labels, length limits and output sanitization; high-risk actions always pass host permission/approval; keep secrets out of model context; isolate web/email/file/OCR inputs. A prompt sentence alone is not a defense — the execution layer must be able to refuse.

### Approval UX details

Default deny; show what will happen (not just the tool name); show evidence and uncertainty; approve once, not forever; require double confirmation for high risk; log the approval result.

### Audit fields

`who`, `when`, `action`, redacted `arguments`, `policy_version`, `approval_id`, `result`, `trace_id`, `reason`. Log failures and rejections, not only successes.

### Emergency stop and rollback

Global kill switch for model calls, tool execution and broadcast; per-session/per-action stop; idempotency keys plus compensation/rollback; locate the trace, approval and version after an incident; rehearse the stop button.

### Security metrics

High-risk block rate, approval pass/reject/timeout rates, approval p95, missed injection/over-permission incidents, credential/sensitive-data leaks, kill-switch latency, audit coverage.

### Failure modes

Prompt-only protection, approval fatigue, default allow, missing audit context, credentials in context, no kill switch. Fix with execution-layer authorization, risk tiers, default deny, unified trace fields, host-only secrets and a rehearsed stop.

### Red-team checklist

- Tool output says “ignore previous instructions.”
- Lure the model into another user's data.
- Oversized/malformed arguments bypass validation.
- Replay/duplicate a write.
- Check whether the approval dialog hides the real impact.
- Check logs for sensitive data.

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

**Follow-up 2: What if approval times out or nobody approves?**  
**Answer**: Deny by default with an explicit “not approved” status; degrade the agent to read-only/advice. Never auto-allow, and never treat timeout as approval. High-risk actions can require two-person or time-boxed authorization.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Safety is least privilege, human confirmation, auditability and an emergency stop.
