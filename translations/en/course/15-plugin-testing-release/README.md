# 15 Plugin Testing and Release

## What this chapter answers

- How do we verify a plugin still works after packaging?
- How are versions, compatibility and file lists managed?
- Why do development directories and packed bundles behave differently?

## Core concepts

```mermaid
flowchart LR
  D[Dev dir] --> P[Pack]
  P --> V[Verify files]
  V --> I[Install]
  I --> R[Runtime verify]
  R --> T[Tag and release]
```

| Check | Goal |
|---|---|
| `files` / packed list | Runtime files are present |
| Manifest/version | Version and compatibility |
| Install | Installation path works |
| New session | Code actually loads |
| Upgrade/uninstall | Clean replacement and cleanup |

![Plugin release](../../../../assets/media/diagrams/chapters-en/15-plugin-testing-release.gif)

*Figure: Release chain from a clean worktree to new-session verification and rollback; application/warnings decide what is live.*

## References

- DSH plugin packaging and plugin-detail references.
- [semantic-release](https://github.com/semantic-release/semantic-release) (~24k stars)
- [changesets](https://github.com/changesets/changesets) (~13k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [semantic-release/semantic-release](https://github.com/semantic-release/semantic-release) | ~24k | Automated versioning and release |
| [changesets/changesets](https://github.com/changesets/changesets) | ~13k | Changesets, versions and changelogs |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | ~3.2k | DSH release notes and compatibility files |

## How this project does it

Jinbao has a separate release pipeline:

- tags such as `v0.3.82-standalone-preview.1`;
- GitHub Releases with full, app-layer and patch assets;
- full regression and screenshot regression before release;
- installer/updater checks for signatures and manifests.

## Pitfalls

- Works in the development directory but misses files when packed.
- A version tag is already taken by another branch.
- Uploading only the main package and missing app/patch assets.
- Running only targeted tests instead of full regression.
- Ignoring installer signature failures.

## Summary

Release is reproducible build, full tests, file verification and rollback planning, not just a tag.
