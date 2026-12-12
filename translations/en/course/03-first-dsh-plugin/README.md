# 03 Your First DSH Plugin

## What this chapter answers

- What files make up a minimal DSH plugin?
- What do `package.json`, `cordis.patch.yml` and `index.js` do?
- Which gates must a plugin pass from files to “capability works”?
- Why is "installed" different from "capability actually works"?
- Does a host-only plugin need a Client?

## Core concepts

Minimal bundle:

```text
my-plugin/
├── package.json
├── cordis.patch.yml
└── index.js
```

| File | Responsibility |
|---|---|
| `package.json` | Package name, exports, `dsh.bundle.patch`, optional `dsh.client` |
| `cordis.patch.yml` | Inserts the plugin row into the DSH configuration |
| `index.js` | Host entry, usually exports `apply(ctx, config)` |
| `client.js` | Optional client UI |
| `locale/*.json` | Title, description and detail document |
| `icon.svg` | Plugin icon |

![First DSH plugin](../../../../assets/media/diagrams/chapters-en/03-first-dsh-plugin.gif)

*Figure: Bundle files, install chain and key checks; engineering splits “capability works” into five gates. Install success does not mean the capability is available.*

### From files to capability: a minimal trace

| Stage | What happens | Evidence |
|---|---|---|
| 1. Prepare files | `package.json`, `cordis.patch.yml`, `index.js`; `files` includes entries | Packaged artifact contains them |
| 2. Install | Package enters the current Profile | Version and plugin row |
| 3. Patch | Plugin row is inserted and enabled | Row state, config parse |
| 4. Host load | Loader → Fiber → `apply(ctx, config)` | Fiber ACTIVE, Host diagnostics |
| 5. Capability smoke test | Call a tool/command once | A real result, not “no error” |

If the plugin has UI, add: client module load → slot registration → actual render.

### The five gates

| Gate | Check | Typical symptom | First look |
|---|---|---|---|
| 1. Installable | Files, version, `files`, dependencies | Install fails or files are missing | Package contents, install log |
| 2. Plugin row | Visible and enabled | Missing or disabled row | Profile config |
| 3. Host load | Entry loaded, Fiber ACTIVE | No tools/commands; diagnostics show errors | Host log, Fiber state |
| 4. Client load | `client.js` returns 200 and executes | UI missing; console errors | Network/Console |
| 5. Slot and capability | Name/kind/scope match; capability works | No render, or click does nothing | Slot source, smoke test |

**Install success only passes gate 1.** Failure at gates 2–5 can all look like “no effect.”

### Common failure modes

| Failure | Symptom | Fix |
|---|---|---|
| `files` omits a file | Works locally, breaks after packaging | Test the packaged artifact |
| Bad manifest/patch | Plugin row missing | Validate JSON/YAML, package name and id |
| Config validation fails | Fiber enters FAILED | Follow Standard Schema; start minimal |
| Slot name/kind/scope mismatch | Client silent, no render | Use current slot source |
| Cached/old version | Code change has no effect | New session, restart, verify version |
| Encoding | Chinese scripts fail on Windows | UTF-8, handle BOM when needed |

### Minimal release metrics

Track at least: install success rate, new-session activation rate, Host/Client diagnostic errors, smoke-test pass rate and latency, and plugin version vs DSH runtime version. Release process: Chapter 15.

## References

- DSH plugin development and host-plugin references.
- Official DSH decoration template.
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) (~3.2k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | ~3.2k | Full DSH plugin project structure |
| [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples) | ~10k | Capability-oriented extension samples |
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Extension configuration and examples |

## How this project does it

Jinbao has no plugin entry because it is not a DSH bundle. If its capabilities were pluginized, the boundary should be:

```text
Plugin provides: data/tools, commands, panels
Plugin does not own: game capture, release/upgrade, real-client operation
```

Key package fields:

```json
{
  "dsh": {
    "bundle": { "patch": "./cordis.patch.yml" },
    "client": {
      "platform": "web",
      "immediately": true,
      "inject": ["@deepseek-ai/dsh-client-ui-conversation"]
    }
  }
}
```

## Pitfalls

- A UTF-8 file without a BOM can fail to parse in Windows PowerShell 5 when it contains Chinese text.
- Omitting locale/icon leaves the plugin with unreadable metadata or default artwork.
- Adding `client.js` but forgetting it in `files` breaks UI installation.
- Installation success does not prove slot registration; verify in a new session.
- Slot names can change between DSH versions.

## Research Extension: ToolLLM and large-scale API learning

> Paper: **ToolLLM: Facilitating LLMs to Master 16000+ Real-world APIs** (ICLR 2024, [arXiv:2307.16789](https://arxiv.org/abs/2307.16789)).

**Key finding**: ToolBench collects 16,464 real REST APIs, uses DFSDT to search multi-step API paths, and trains a neural API retriever.

**Relation to this chapter**: a plugin/tool registry is the candidate set; the larger the tool set, the more retrieval, grouping, and path planning matter.

**Open question**: compare routing strategies for small vs large tool sets, and measure how tool-description quality changes selection accuracy.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: A plugin installs successfully but nothing appears. How do you debug it?

> Source: [Harness interview questions](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/), [DSH source audit](../../appendices/dsh-source-audit.md).

**Question**: The user says “installed, but no effect.” What is your debugging order?

**Answer skeleton**
1. **Conclusion**: split “install success” into five gates: bundle installable, plugin row enabled, Host entry loaded, Client module loaded, slot registered and rendered.
2. **Mechanism**: use the chapter figure. `dsh.bundle.patch` goes through Loader → Fiber → `apply`; `dsh.client` goes through `__DSH_BOOT__` → `ModuleLoader`.
3. **Project**: Jinbao is not a plugin, but the same chain exists: package files, startup, new session, capability. Missing files, overlay encoding errors, or a renamed slot all look like “no effect.”
4. **Trade-offs**: check the smallest observable evidence first (plugin row, diagnostics, new session), then slot name/kind/scope. Do not start by rewriting code.

**Follow-up**: Is `dsh.client.inject` service injection?  
**Answer**: No. The source comment says it is an informational client package dependency, not Cordis service injection.

**Follow-up 2: Can a minimal plugin skip the Client?**  
**Answer**: Yes. A host-only plugin registers tools/commands/services and does not need `client.js`. Pass gates 1–3 and a smoke test first; add UI only when it earns its complexity.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

A DSH plugin is an installable bundle boundary with clear host/client responsibilities and an explicit post-install verification.
