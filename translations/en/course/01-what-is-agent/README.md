# 01 What Is an Agent?

## What this chapter answers

- How is an agent different from a longer prompt?
- How do observation, decision, action and feedback form a loop?
- How do state, context, memory and stopping conditions connect in one turn?
- What are the differences between Tool, Context and Memory?
- When should you *not* use an agent?

## Core concepts

An agent is a loop, not just a larger prompt:

```mermaid
flowchart LR
  O[Observation] --> D[Decision]
  D --> A[Action]
  A --> O2[New Observation]
  O2 --> D
```

| Concept | Meaning | Common mistake |
|---|---|---|
| Tool | An external capability the agent can call | Treating model text as an executed result |
| Context | Everything sent to the model in one turn | Treating it as permanent memory |
| Memory | Information persisted across turns | Assuming it is automatically in context |

Every agent needs a stopping condition: enough information, a step limit, an unrecoverable error, or a human stop.

![Agent loop](../../../../assets/media/diagrams/chapters-en/01-what-is-agent.gif)

*Figure: The agent loop is not a single answer: tools, context and memory have boundaries, and termination stops the loop.*

### A concrete 30-second trace

This is an **illustrative trace**, not a frame-accurate replay. The timestamps explain the rhythm; the module names come from this project.

| Time | Stage | What happens |
|---|---|---|
| T+0.0s | Observation | `collector.mjs` reads the LCU phase, Live data and a screenshot; OCR finds three augment cards |
| T+0.1s | State update | `game-memory.js` records an `augment_offer` event; `offered` is 3, `owned` is unchanged |
| T+0.2s | Decision | `lol-coaching-plan.js` selects the `postAugment` stage and checks trigger, dedupe and validity |
| T+0.8s | Action | `cloud-agent.mjs` / `local-agent.mjs` returns which card and why; advice goes to broadcast/overlay, **no keyboard or mouse input** |
| T+1.0s | Feedback | `overlay-state.mjs` marks it displayed; new events/frames keep arriving; silence if nothing changes within the advice window |
| T+9.0s | Termination | Advice is displayed with no new evidence and is marked expired; the next trigger needs a new state change |

The loop is implemented with explicit modules, **not one long prompt** that observes, remembers, decides and outputs everything. Much of “agent engineering” is making this chain observable, deduplicatable and expirable.

### The seven parts of a minimal Agent

| Part | In this project | One-line meaning |
|---|---|---|
| Policy / Model | `cloud-agent.mjs` / `local-agent.mjs` | Decides the next step from the current context |
| Observation | `collector.mjs` | Logs, screenshots and tool results from the environment |
| State | `game-memory.js` | The system's internal representation of the situation |
| Context | `lol-coaching-plan.js` + `facts` | The small subset actually sent to the model this turn |
| Action | broadcast / `overlay-state.mjs` | An operation on the environment; currently advice only |
| Feedback | new events, next frame, player input | The new observation after acting; the loop's key edge |
| Termination / Budget | `auto-coach.mjs` scheduling and validity checks | When to continue and when to stop |

Three terms, again:

- **State** is what the system remembers about the current situation; it may contain fields never sent to the model.
- **Context** is the subset actually placed in the model window; it has a token budget.
- **Memory** is persisted across turns/matches and must be read and trimmed before it enters Context.

The recorded sequence of observations and actions is a **trajectory**. Replay, evaluation and failure attribution depend on it (Chapter 18).

### Illustrative pseudo-code

This is **pseudo-code for explanation, not a runnable example**. It shows the control points every loop needs:

```text
while steps < MAX_STEPS and not done(state):
    obs = observe()
    state = update(state, obs)
    if no_progress(state):
        return "no_progress"
    ctx = build_context(state, task)
    action = policy(ctx)
    result = execute(action)
    state = update(state, result)
return "success" if done(state) else "budget_exceeded"
```

Real implementations are more complex, but **step cap, state update, no-progress detection, context construction and termination reason** cannot be omitted.

### When not to use an Agent

An agent is not the default answer. Ask three questions:

```mermaid
flowchart TD
  Q1["Fixed, verifiable steps?"] -->|Yes| W["Workflow / rules"]
  Q1 -->|No| Q2["Need to observe and choose tools dynamically?"]
  Q2 -->|No| W
  Q2 -->|Yes| Q3["High-risk or irreversible actions?"]
  Q3 -->|Yes| H["Agent + human approval / sandbox"]
  Q3 -->|No| A["Agent"]
```

- Prefer a workflow for fixed, decomposable, verifiable tasks.
- Without feedback or a way to evaluate success, an agent cannot close the loop.
- If the latency budget is below model latency, use rules, caching or a fast path.
- High-risk actions need approval, a sandbox or a read-only fallback, not just a prompt instruction.

See Chapter 20 for selection and Chapters 12 and 19 for safety boundaries.

### From classical agents to LLM agents

“Agent” did not appear with LLMs. In the classical definition (Russell & Norvig, *AIMA*), an agent:

> perceives its environment through sensors, acts through actuators, and chooses actions to pursue a goal.

In LLM-agent engineering:

| Classical concept | LLM agent counterpart |
|---|---|
| Sensors / observation | Logs, screenshots, tool results, user input |
| Actuators / action | Text output, tool calls, APIs, keyboard/mouse |
| Policy | LLM + prompt + planning/routing logic |
| Goal / utility | Task success plus latency, cost and safety constraints |
| Environment | Open digital environments: web, software, games, code |

An LLM agent is not a new species: it is an agent whose **policy is an LLM and whose action space includes language and tools**. What changes is scale and uncertainty — larger action space, more open environments, less reliable feedback — so context, tool contracts, evaluation and safety matter more.

## References

- [ReAct](https://arxiv.org/abs/2210.03629) (2022-10)
- [Generative Agents](https://arxiv.org/abs/2304.03442) (2023-04)
- [Agent AI survey](https://arxiv.org/abs/2401.03568) (2024-01)
- [The Rise and Potential of Large Language Model Based Agents](https://arxiv.org/abs/2309.07864) (2023-09)
- [AgentBench](https://arxiv.org/abs/2308.03688) (ICLR 2024)
- [Russell & Norvig, Artificial Intelligence: A Modern Approach](https://aima.cs.berkeley.edu/) (classical agent definition)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | ~4.3k | Thought / Action / Observation loop |
| [joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) | ~22k | Memory stream, reflection and planning |
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | ~7.3k | LLM planning plus a skill library |

Three more engineering-oriented projects (star counts change; not pinned):

- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph): explicit graph/state orchestration; good for seeing how loops are composed.
- [openai/openai-agents-python](https://github.com/openai/openai-agents-python): a lightweight agent SDK; minimal tools, handoffs and tracing.
- [mem0ai/mem0](https://github.com/mem0ai/mem0): a memory layer; compare State / Memory / Context from this chapter.

## How this project does it

Jinbao implements the loop with explicit modules:

```text
collector.mjs -> game-memory.js -> lol-coaching-plan.js
-> cloud-agent.mjs / local-agent.mjs -> auto-coach.mjs -> overlay-state.mjs
```

The collector observes LCU, Live Client API and game frames. The coaching plan selects a stage and facts. The cloud or local agent produces advice. The overlay displays the result. Current product behavior is advice-only; fixture actions are restricted to local simulation.

## Pitfalls

- Treating candidate augments as owned augments leads to wrong build advice.
- Attributing a teammate's augment to the player because both use the same champion.
- Assuming more context is always better; prompts have budgets and hard limits.
- Omitting stopping conditions causes repeated model calls and duplicate broadcasts.

## Failure modes and termination

The four pitfalls above are project-specific. General agent failures cluster into six patterns:

| Failure mode | Symptom | Engineering response |
|---|---|---|
| False observation | Candidates, OCR guesses or model inferences treated as facts | Evidence tiers, explicit `unknown`, cross-source checks |
| Tool-error propagation | A tool errors or returns empty, but the model keeps inventing | Error feedback, retry/degrade, stop when needed |
| No-progress loop | The same state is requested repeatedly | State hash, action dedupe, step/time caps |
| Context drift | The agent gradually forgets the task | Stage task, evidence trimming, re-anchor the goal |
| Over-permissioned action | High-risk or irreversible operation is attempted | Allowlist, approval, sandbox, read-only default |
| Duplicate broadcast | The same event is announced repeatedly | Event dedupe, advice TTL, silence policy |

Termination is not a single `if done` string; it is a set of observable states:

```mermaid
flowchart LR
  R["running"] --> S["success"]
  R --> B["budget_exceeded"]
  R --> N["no_progress"]
  R --> E["error"]
  R --> H["human_stop"]
```

- **success**: the success criterion must be observable, not just “the model says done”;
- **budget_exceeded**: steps, time or tokens exceed a limit;
- **no_progress**: the state hash or key fields do not change across rounds;
- **error**: an unrecoverable tool/model error triggers degradation;
- **human_stop**: a stop control is always available.

In `auto-coach.mjs` this maps to trigger, dedupe, validity and backpressure. Evaluation should count termination reasons too (Chapter 11), not only whether any output was produced.

## Metrics and action boundaries

### Metrics: do not just count model calls

| Metric | Question it answers | Jinbao view |
|---|---|---|
| Effective-advice rate | Is advice on time and grounded in current evidence? | Expired, duplicated or unsupported advice is ineffective |
| Task success | Was the player's problem solved? | Needs human sampling or verifiable goals |
| Steps / tool calls | Is the agent taking a detour? | A sudden increase often signals a loop |
| p95 end-to-end latency | Is advice early enough? | Not the same as one model call |
| Cost / tokens | Is it affordable at scale? | Track fast and deep paths separately |
| Human-intervention rate | How often must a human take over? | Balance safety and experience |
| Termination reasons | Why did the system stop? | success/budget/error/no_progress/human_stop |

Pick one **north-star metric** (for example, effective-advice rate) and a few guardrails (latency, cost, safety, duplicate rate). More metrics is not better; see Chapter 11.

### Action risk levels

| Level | Example | Default policy |
|---|---|---|
| R0 read-only / advice | Overlay advice, read-only query | Allowed, but traceable |
| R1 draft / confirm | Operation draft, prefilled form | Human confirms before execution |
| R2 reversible automation | Simulated actions inside a local fixture | Allowed with undo/replay |
| R3 irreversible / real client | Real keyboard/mouse, payment, deletion | Forbidden by default, or strong approval + audit |

R0–R3 are **action-risk levels**, not the L0–L4 capability ladder in Chapter 19.

Jinbao stays at **R0**: model output only writes to broadcast/overlay; simulated actions are allowed only in the fixture; real-client input is out of scope. The further right you go, the less prompt instructions are enough — use allowlists, approval, sandboxing and audit (Chapters 12 and 19).

## Research Extension: ReAct, interleaved reasoning and acting

> Paper: **ReAct: Synergizing Reasoning and Acting in Language Models** (ICLR 2023, [arXiv:2210.03629](https://arxiv.org/abs/2210.03629)).

**Key finding**: alternating reasoning traces and actions, with observations fed back, outperforms reasoning-only or acting-only baselines on knowledge-intensive and decision tasks.

**Relation to this chapter**: the chapter's loop is the engineering version of ReAct: observe → decide → act → feedback, plus tool/memory boundaries and termination.

**Open question**: when is extra reasoning worth the latency? Study the trade-off between reasoning depth and timely action under real-time constraints.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

> **Further reading**: [AgentBench](https://arxiv.org/abs/2308.03688) (ICLR 2024) evaluates agents across operating systems, databases, knowledge graphs and the web. It is a reminder that “can chat” is not “can act”: evaluation must separate environments and capabilities, not collapse into one score.

## Interview Question: What is the essential difference between an Agent and a chatbot?

> Source: [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md), [Alibaba Cloud 65 questions](https://developer.aliyun.com/article/1739618).

**Question**: Both call an LLM. Why is one an Agent and the other a chatbot?

**Answer skeleton**
1. **Conclusion**: a chatbot is a single, mostly stateless input-output call. An Agent is goal-driven and closes a loop with tools, memory, feedback, and explicit stopping conditions.
2. **Mechanism**: use the chapter figure: observe → decide → act → feedback, with Context, Tool, and Memory boundaries.
3. **Project**: Jinbao uses the same loop, but its “action” is writing advice to a broadcast/overlay. Real operations are not executed; only the fixture can execute actions. Without termination, the model repeats requests on the same state.
4. **Trade-offs**: more autonomy needs budgets, step limits, approvals, and observability. If a fixed workflow solves the task, do not force an Agent.

**Follow-up**: What are the components of an Agent?  
**Answer**: Planning, memory, and tool use are the classic trio; engineering adds termination, state management, and safety boundaries.

**Follow-up 2: Is an Agent always better than a workflow?**  
**Answer**: No. Fixed, decomposable and verifiable tasks are cheaper and more controllable as workflows; an Agent earns its keep when the path requires observing and choosing tools dynamically. Choose by predictability, latency, cost and verifiability, not by “autonomy.” High-risk tasks also need approval or a sandbox.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

The core of an agent is **first deciding whether a loop is really needed**, then designing the loop, tool/memory boundaries and verifiable stop conditions — not putting everything into one prompt.
