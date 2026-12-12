# 02 DSH and the Plugin Model

## What this chapter answers

- What is DSH, and what is it not?
- What problems do Profile, Bundle, Patch, Host and Client solve?
- How is Jinbao related to DSH plugins?

## Core concepts

DSH is an agent harness: it manages models, tools, sessions and context, loads plugins and agent presets, and exposes host capabilities to client UI.

```mermaid
flowchart TB
  P[Profile] --> B[Bundle]
  B --> Y[cordis.patch.yml]
  B --> H[Host: index.js]
  B --> C[Client: client.js]
```

| Concept | Role | Common mistake |
|---|---|---|
| Profile | User configuration and plugin environment | Treating it as a repository directory |
| Bundle | Installable plugin package | Treating it as a single JS file |
| Patch | Declares how a plugin is inserted | Treating it as an npm script |
| Host | Process-side capability | Treating it as UI |
| Client | Browser-side UI | Treating it as tool implementation |

![Host and Client](../../../../assets/media/diagrams/chapters-en/02-dsh-and-plugins.gif)

*Figure: Host owns capability; Client owns presentation. Profile contains Bundle; Bundle declares Patch. Jinbao is an app, not a plugin bundle.*

## References

- DSH plugin documentation shipped with DSH: `dsh-doc` references.
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) (~3.2k stars)
- [cordiverse/cordis](https://github.com/cordiverse/cordis) (~10k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | ~3.2k | Real DSH plugin layout: `.dsh/`, patch, skills, docs |
| [cordiverse/cordis](https://github.com/cordiverse/cordis) | ~10k | Plugin context and lifecycle |
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Multi-agent framework organization |

## How this project does it

Jinbao is a **standalone desktop app**, not a DSH plugin bundle. Its `package.json` consumes DSH runtime packages such as `@deepseek-ai/dsh-tools`, `dsh-llm` and `dsh-session`, but its shell, game collector, overlay and updater are its own.

Do not use Jinbao as an example of a DSH plugin. Use the dedicated plugin repository and the DSH plugin templates for that.

## Pitfalls

- Treating an application as a plugin: Jinbao has its own main process, release packages and updater.
- Ignoring profile isolation when testing plugins.
- Checking only that installation succeeded, not that the plugin row is enabled and loaded in a new session.
- Assuming slot names and optional fields are stable across DSH versions.

## Research Extension: SWE-agent and the agent-computer interface

> Paper: **SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering** (NeurIPS 2024, [arXiv:2405.15793](https://arxiv.org/abs/2405.15793)).

**Key finding**: the Agent-Computer Interface (ACI) — command design, feedback format, error messages — strongly affects performance; the paper reports 12.5% pass@1 on SWE-bench.

**Relation to this chapter**: DSH's Host/Client model, plugin rows, diagnostics, and slots are an ACI. The five gates are an observability checklist for that interface.

**Open question**: design an ACI for game agents where screenshots, state, and tool errors become actionable feedback.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: What does “Agent = Model + Harness” mean, and how do DSH Host/Client reflect it?

> Source: [Harness interview questions](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/), [DSH source audit](../../appendices/dsh-source-audit.md).

**Question**: The model sets the capability ceiling. What does the Harness decide?

**Answer skeleton**
1. **Conclusion**: the Harness is the execution and governance layer around the model: sessions, tools, context, lifecycle, permissions, and observability. The model decides what is possible; the Harness decides what is engineering-safe.
2. **Mechanism**: use the chapter figure. Host owns models/tools/sessions; Client owns slots/components/UI. Profile contains Bundle; Bundle uses Patch to insert plugins.
3. **Project**: Jinbao is not a DSH plugin bundle; it depends on DSH runtime packages and assembles collector, Agent, overlay, and server in its own process. A plugin boundary should expose data/tools/commands/panels, not game capture, release, or real-client control.
4. **Trade-offs**: Host-only plugins may omit Client; Client may only render UI. Lifecycle, config validation, and cleanup are Harness responsibilities.

**Follow-up**: How do you verify a plugin is active?  
**Answer**: Not by install logs: check the plugin row, a new session, Host/Client diagnostics, and actual capability. Chapter 03 gives the checklist.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

DSH is a host/plugin runtime; Jinbao is a desktop agent application. Keep the two architectures separate.
