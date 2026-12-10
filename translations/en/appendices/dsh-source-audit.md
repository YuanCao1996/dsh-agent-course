# Appendix C: DSH Source Audit

> Audited runtime: DSH Desktop Runtime **0.2.2-rc.5**  
> Cordis **4.1.0**, Cordis Loader **1.1.0**  
> Source: installed `app.asar/dsh/node_modules/@deepseek-ai/...`

This appendix records a static source audit of the installed DSH runtime. It is not a promise about the latest upstream release.

## Source map

```mermaid
flowchart LR
  P["package.json dsh.bundle.patch"] --> L["cordis Loader entry / patch"]
  L --> F["Cordis Fiber lifecycle"]
  F --> A["Plugin.apply(ctx, config)"]
  C["package.json dsh.client"] --> S["client-modules scan"]
  S --> B["window.__DSH_BOOT__ graph"]
  B --> M["__ModuleLoader__.load({id, factory})"]
  M --> U["slot registration / UI"]
```

## Verified findings

| Finding | Source |
|---|---|
| Bundle patch may be a string or an array of strings | `dsh-package-manifest/src/types.ts` `DshBundleManifest` |
| Bundle also supports `platforms` and `listedByDefault` | same |
| Client declaration fields: `platform`, `inject`, `immediately`, `external` | `DshClientManifest` / `parseDshClient()` |
| `dsh.client.inject` is a client package-name dependency, not Cordis service injection | `DshClientManifest.inject` comment |
| Plugin entry may be a function, class or `{apply}` object | `cordis/src/registry.ts` `Plugin` |
| `Config` is a standard schema validated before startup | `cordis/src/fiber.ts` `resolveConfig()` |
| Async config validation is rejected | same |
| Effect disposers run in reverse registration order and may be async | `cordis/src/fiber.ts` |
| Fiber states include PENDING, LOADING, ACTIVE, FAILED, UNLOADING, DISPOSED | `cordis/src/fiber.ts` |
| Client modules use `window.__ModuleLoader__.load({id, factory})` | `dsh-client-modules` lazy-CJS module table |
| `conversation.composer.dock` is a list/session child of `conversation.composer.bar` | `dsh-client-ui-conversation/src/client/apply.ts` L465-478 |

## Correction

Earlier chapters described `dsh.client.inject` as "client services the module needs". In this runtime it is an **informational package-name dependency between client bundles**, not Cordis service injection.

## Version matrix

| Item | Value |
|---|---|
| DSH Desktop Runtime | `0.2.2-rc.5` |
| Cordis / Loader | `4.1.0` / `1.1.0` |
| DSH packages used by Jinbao | `0.1.5-rc.2` (project dependency, different from runtime) |
| Plugin install test | not yet tested in an isolated profile |

## Not verified

- The full `ctx.slots.register` API constraints (slot name/kind/scope are now confirmed);
- Full `install_bundle` behavior in an isolated profile;
- HMR/restart/remove behavior;
- Version differences across DSH releases.

## Links

- [Chinese full audit](../../appendices/dsh-source-audit.md)
- [DSH compatibility matrix](../../appendices/dsh-compatibility.md)
