# 14 Plugin Configuration and Lifecycle

## What this chapter answers

- How do DSH plugins declare and validate configuration?
- How are resources registered in `apply` cleaned up, and in what order?
- When do config updates, HMR and restarts take effect?
- How do we observe the lifecycle and detect “old code is still running”?

## Core concepts

```mermaid
flowchart LR
  M[Manifest] --> P[Patch config]
  P --> A[apply ctx config]
  A --> E[ctx.effect / ctx.on]
  E --> D[Dispose]
```

| Mechanism | Purpose |
|---|---|
| `Config` | Validate plugin configuration |
| `ctx.effect` | Register a resource and return cleanup |
| `ctx.on` | Listen for events |
| HMR | Hot update; not every change is live |
| Restart | Usually required for replacing installed packages or new JS modules |

![Config and lifecycle](../../../../assets/media/diagrams/chapters-en/14-plugin-config-lifecycle.gif)

*Figure: Fiber states and reverse effect cleanup; invalid config enters FAILED, and HMR does not apply every change.*

### A config-change trace

| Stage | What happens | Check |
|---|---|---|
| 1. Load | Load plugin config | Complete and from the right profile |
| 2. Validate | Synchronous schema validation | Fail → FAILED, no activation |
| 3. Apply | `apply(ctx, config)` registers tools/listeners | New config actually used |
| 4. Old resources | Dispose old effects, then register new | Reverse order, awaited, idempotent |
| 5. Live verify | Call the capability/trigger an event | Behavior really changed |
| 6. Observe | Record config version, Fiber state, effect count | Can locate old code |

Config is a **declarative schema**, not an arbitrary object. Validation is synchronous before startup and throws `ValidationError`; async validation is unsupported; a config update **replaces the whole object** (no deep merge). Keep secrets out of config.

### HMR or restart

| Change | HMR may work | Usually restart |
|---|---|---|
| Config value | Depends on implementation | Installed package replacement |
| Host logic | Partial | New entry/dependency |
| Client module | Partial | Module cache/new assets |
| Slot/API version | Not guaranteed | Yes |

Judge by whether the runtime actually loaded new code: new session, diagnostics, version, smoke test.

### Effect cleanup rules

Each `ctx.effect` returns a disposer; disposers run in **reverse registration order**, may be async and must be awaited, should be idempotent, and must not depend on destroyed context. Timers, listeners, subscriptions and child processes all need cleanup.

### Lifecycle states

`PENDING → LOADING → ACTIVE → UNLOADING → DISPOSED`; failure enters `FAILED`. States decide whether the capability is callable and whether old resources are released.

### Failure modes and metrics

Schema failure, config-merge assumptions, leaked effects, fake HMR success, over-permissive config permissions. Track validation failure rate, Fiber state distribution, effect register/dispose delta, new-session activation, config-vs-runtime version match, and startup/cleanup latency.

## References

- DSH configuration and host-plugin documentation.
- [cordiverse/cordis](https://github.com/cordiverse/cordis) (~10k stars)
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) (~3.2k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [cordiverse/cordis](https://github.com/cordiverse/cordis) | ~10k | Plugin context and lifecycle |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | ~3.2k | Real DSH config and compatibility files |
| [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples) | ~10k | Configuration and activation lifecycle |

## How this project does it

Jinbao is not a DSH plugin, but it has its own settings and lifecycle: settings JSON files, start/stop of collector, overlay and server, and cleanup scripts for simulation processes.

A plugin should register timers/listeners with `ctx.effect` and return cleanup. A configuration update replaces the complete config object; it is not a deep merge.

## Pitfalls

- Assuming config overrides are deep-merged.
- Leaving resources behind after hot reload.
- A config validation failure prevents activation without obvious logs.
- Misjudging restart timing and still running old code.
- Over-permissive config file permissions expose tokens.

## Research Extension: AgentOps and lifecycle observability

> Paper: **AgentOps: Enabling Observability of LLM Agents** ([arXiv:2411.05285](https://arxiv.org/abs/2411.05285)).

**Key finding**: the paper maps the artifacts and data that should be traced across the Agent lifecycle, and proposes an AgentOps taxonomy for monitoring, logging, and anomaly detection.

**Relation to this chapter**: config, state, cleanup, and hot reload are lifecycle governance; without traces, “old code is still running” is hard to diagnose.

**Open question**: define a lifecycle trace schema linking config versions, Fiber states, effect disposal, and live status.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you design plugin config, hot reload, and cleanup?

> Source: [Harness interview questions](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/), [DSH source audit](../../appendices/dsh-source-audit.md).

**Question**: Config changes do not take effect, or old resources survive a hot reload. How do you debug and design this?

**Answer skeleton**
1. **Conclusion**: config is validated synchronously before startup; resources must be disposable. HMR does not apply every change; replacing an installed package usually needs restart.
2. **Mechanism**: use the chapter figure: Config → Fiber states (PENDING/LOADING/ACTIVE/FAILED/UNLOADING/DISPOSED) → `apply` registers effects → reverse-order dispose.
3. **Project**: Jinbao has `settings.json`, overlay display settings, and cleanup scripts; starting/stopping collector, overlay, and server must have an explicit lifecycle to avoid orphan processes.
4. **Trade-offs**: config is replaced as a whole, not deep-merged; async config validation is unsupported; disposers can be async but must run in reverse order and be awaited.

**Follow-up**: What happens when validation fails?  
**Answer**: The plugin does not become ACTIVE; it usually enters FAILED. Logs may be quiet, so verify the plugin row and diagnostics.

**Follow-up 2: An old timer still runs after hot reload. How do you debug it?**  
**Answer**: Check whether the old Fiber reached UNLOADING/DISPOSED, whether the `ctx.effect` disposers ran in reverse order and were awaited, and whether timers/listeners were released in cleanup. Effect-count deltas, duplicate logs, or a fresh-session comparison confirm it.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Configuration and lifecycle require declarative schemas, disposable resources and explicit activation conditions.
