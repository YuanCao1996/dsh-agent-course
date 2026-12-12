# 03 Your First DSH Plugin

## What this chapter answers

- What files make up a minimal DSH plugin?
- What do `package.json`, `cordis.patch.yml` and `index.js` do?
- Why is "installed" different from "capability actually works"?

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

*Figure: Bundle files, install chain and four checks; install success does not mean the capability is available.*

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

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

A DSH plugin is an installable bundle boundary with clear host/client responsibilities and an explicit post-install verification.
