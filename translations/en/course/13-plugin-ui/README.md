# 13 Plugin UI

## What this chapter answers

- How does a DSH client plugin register UI?
- How do slots, components and lifecycle relate?
- Why is installation success not UI success?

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

## Summary

Verify five things: installation, enablement, client loading, slot registration and actual rendering.
