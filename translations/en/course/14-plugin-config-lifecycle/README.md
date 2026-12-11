# 14 Plugin Configuration and Lifecycle

## What this chapter answers

- How do DSH plugins declare and validate configuration?
- How are resources registered in `apply` cleaned up?
- When do config updates, HMR and restarts take effect?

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

## Summary

Configuration and lifecycle require declarative schemas, disposable resources and explicit activation conditions.
