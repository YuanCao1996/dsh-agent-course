# 13 Plugin UI

## What this chapter answers

- How does a DSH client plugin register UI?
- How do slots, components and lifecycle relate?
- How does data flow between Host and Client?
- Why is installation success not UI success?
- How do you handle duplicate registration or leaks after hot reload?

## Core concepts

```mermaid
flowchart TB
  B[Bundle] --> M[package.json dsh.client]
  M --> L[Client module loader]
  L --> S[Slots]
  S --> C[Component]
```

| Concept | Role |
|---|---|
| Slot | A page extension point |
| Client module | Browser-side JS module |
| Component | React component |
| inject | Declares client services the module needs |

![Plugin UI gates](../../../../assets/media/diagrams/chapters-en/13-plugin-ui.gif)

*Figure: Five gates: install, enable, Client load, slot registration and render. Any failure can look like 'nothing changed'.*

### A UI render trace

| Stage | What happens | Check |
|---|---|---|
| 1. Manifest | `dsh.client` declares platform/inject/external | Valid manifest |
| 2. Client load | Browser requests module and runs the factory | 200, no syntax error |
| 3. Slot register | Register component with name/kind/scope | Matches host contract |
| 4. React render | Component mounts and reads props/context | No runtime exception |
| 5. Data flow | Fetch via host service/API | No direct host internals |
| 6. Update/unmount | Hot reload or session end triggers cleanup | No duplicate registration/leaks |

### Slot contract

Confirm **name**, **kind** (list/single), **scope** (session/global), props/context, ordering/priority and visibility before registering. `conversation.composer.dock` is a child slot of `conversation.composer.bar`, kind=list, scope=session — confirmed in source — but the full registration API depends on the installed version.

### Host ↔ Client data flow

```mermaid
flowchart LR
  H[Host service/tool] --> A[Client API / event]
  A --> C[React component]
  C --> U[User interaction]
  U --> A
  A --> H
```

The UI should not read host files/memory directly. Use explicit services/events/APIs and handle loading, error and empty states.

### Lifecycle and cleanup

Register listeners/timers on mount; avoid duplicate registration on update; clean up listeners, timers and subscriptions on unmount/hot reload; never call setState after unmount; show an error state instead of a silent blank.

### Failure modes

Client module 404/syntax error, slot name/kind/scope mismatch, missing provider/context, failed data API, duplicate registration, stale hot-reload instances. Check Network/Console, the host slot source, mount position, load/error/empty states, cleanup and a fresh session.

### UI metrics

Client-load success, slot-registration success, mount success/render time, console error rate, duplicate-registration/leak count, and user interaction success.

## References

- DSH client-plugin documentation and the decoration template.
- [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples) (~10k stars)
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) (~3.2k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples) | ~10k | Extension points, commands and views |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | ~3.2k | DSH client-plugin engineering structure |
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Multi-agent UI/Studio reference |

## How this project does it

Jinbao's overlay is a separate WinForms process, not a DSH client plugin. Its relevant files are `strategy-overlay.ps1`, `overlay-ui.ps1` and `overlay-state.mjs`.

For a DSH plugin UI, follow the DSH client template instead of copying the Jinbao overlay.

## Pitfalls

- Hardcoding slot names that change between versions.
- Installation succeeds but the client module is never loaded.
- Missing locale/icon metadata.
- No cleanup logic, so hot reload registers duplicate UI.
- Checking only installation logs, not real rendering in a session.

## Research Extension: OSWorld and GUI agents on real desktops

> Paper: **OSWorld: Benchmarking Multimodal Agents in Real Computer Environments** (NeurIPS 2024, [arXiv:2404.07972](https://arxiv.org/abs/2404.07972)).

**Key finding**: 369 real desktop tasks; humans complete 72.36%, the best model only 12.24%; GUI grounding and operational knowledge are the main bottlenecks.

**Relation to this chapter**: slots, components, and render checks are plugin-UI engineering; OSWorld shows that “seeing” is not “clicking correctly.”

**Open question**: improve operability and observability of desktop overlays/plugins, and study recovery in multi-app workflows.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: A UI plugin installs but nothing changes. How do you debug it?

> Source: [Harness interview questions](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/), [DSH source audit](../../appendices/dsh-source-audit.md).

**Question**: The plugin appears in the list, but no widget shows up in the conversation. What is your checklist?

**Answer skeleton**
1. **Conclusion**: check five gates: install/enable, Client module load, slot registration, React render, and cleanup. Install success only passes the first gate.
2. **Mechanism**: use the chapter figure: `dsh.client` declaration → client-modules scan → `__DSH_BOOT__` → `ModuleLoader` → slot. A mismatch in slot name, kind, or scope can fail silently.
3. **Project**: Jinbao's overlay is a separate WinForms process, not a DSH Client plugin. For a DSH UI plugin, follow the `client.js` template and slot source instead of copying the overlay.
4. **Trade-offs**: verify install, enable, Client load, slot registration, and actual rendering; after hot reload, also check duplicate registration and cleanup.

**Follow-up**: What is `conversation.composer.dock`?  
**Answer**: Source confirms it is a child slot of `conversation.composer.bar`, kind=list, scope=session; the full registration API still depends on the installed version.

**Follow-up 2: Why does a component appear twice after hot reload?**  
**Answer**: Check duplicate slot registration (make registration idempotent), whether the old component unmounted, and whether listeners/timers were cleaned. A stale factory from module caching needs a hard refresh/new session; put cleanup in the component lifecycle.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Verify five things: installation, enablement, client loading, slot registration and actual rendering.
