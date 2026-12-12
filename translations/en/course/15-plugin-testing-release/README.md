# 15 Plugin Testing and Release

## What this chapter answers

- How do we verify a plugin still works after packaging?
- Which assets should a release contain, and how is integrity checked?
- How are versions, compatibility, upgrades and rollback managed?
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

### A release trace

| Stage | What happens | Check |
|---|---|---|
| 1. Clean build | Build from clean worktree/fixed deps | No WIP; reproducible |
| 2. Pack | Full/app/patch assets | `files` complete |
| 3. Integrity | checksum, signature, manifest | Matches the release |
| 4. Install | Clean profile/environment | No residue; right version |
| 5. New session | Host/Client load; smoke test | Capability works |
| 6. Restart | Package replacement path | Change is live |
| 7. Rollback | Revert to previous version | Data/config compatible |

### Release asset matrix

Full package (runtime + app + assets), app-layer package (business code/assets), patch package (diff), manifest/checksum/signature, and release notes. Shipping only the main package and missing app/patch assets is a common incident.

### Reproducible build

Pin Node/pnpm/dependencies and lockfile; build from a clean worktree; record commit, version and build time; make artifact hashes recomputable; never fetch unpinned versions during build.

### Version and compatibility

Use semantic versioning; state the supported DSH runtime/Cordis range; document breaking changes and migration; check tag/registry conflicts before release; state whether a restart is required.

### Upgrade and rollback

Check old-config migration, old-data compatibility, downgrade safety, retained previous artifacts/signatures/manifests, and recovery from an interrupted install. Rollback means **a verified previous artifact**, not “publish another version.”

### Failure modes and metrics

Missing files, version conflicts, signature/manifest mismatch, subset-only tests, install logs treated as acceptance, and no rollback asset. Track reproducible-build rate, install success, new-session activation, upgrade/rollback success, 24h error rate and rollback time.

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

## Research Extension: SWE-bench and execution-based evaluation

> Paper: **SWE-bench: Can Language Models Resolve Real-World GitHub Issues?** (ICLR 2024, [arXiv:2310.06770](https://arxiv.org/abs/2310.06770)).

**Key finding**: 2,294 real GitHub issues across 12 repositories require code edits that pass tests; Claude 2 solved only 1.96% at release.

**Relation to this chapter**: “still works after packaging” and SWE-bench's execution-based evaluation share the same principle: verify behavior, not logs.

**Open question**: study contamination and leakage in release regression — build reliable holdouts and report failure cases.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you ensure a plugin still works after packaging and can be rolled back?

> Source: [Harness interview questions](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/), [DSH source audit](../../appendices/dsh-source-audit.md).

**Question**: It works in the dev directory but breaks after installation. How do you design release checks?

**Answer skeleton**
1. **Conclusion**: release is reproducible build + file/signature checks + post-install verification in a new session + rollback, not just a tag.
2. **Mechanism**: use the chapter figure: clean worktree → full regression → package/sign → install → new-session/restart verification → rollback.
3. **Project**: Jinbao has independent version tags, full/app/patch packages, signed installer and manifest checks, full regression and screenshot regression before release, and a previous version to roll back to.
4. **Trade-offs**: install logs are not acceptance. For DSH plugins, check `application/warnings`, whether a new session loads it, and whether replacing the package needs restart.

**Follow-up**: Why do dev and packaged behavior differ?  
**Answer**: File lists, dependencies, Client modules, asset paths, signing, and permissions can differ; test the packaged artifact, not only the source tree.

**Follow-up 2: What if the installer signature/manifest does not match?**  
**Answer**: Do not bypass the check. Regenerate the manifest/checksum, sign with the correct key, and re-verify install plus new session in a clean environment; keep the previous rollback artifact and determine whether the mismatch came from build, transport, or cache.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Release is reproducible build, full tests, file verification and rollback planning, not just a tag.
