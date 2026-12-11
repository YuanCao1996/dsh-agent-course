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

## Summary

DSH is a host/plugin runtime; Jinbao is a desktop agent application. Keep the two architectures separate.
