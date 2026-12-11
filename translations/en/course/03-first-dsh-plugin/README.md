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

## Summary

A DSH plugin is an installable bundle boundary with clear host/client responsibilities and an explicit post-install verification.
