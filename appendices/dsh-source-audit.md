# 附录 C：DSH 源码对照审计

> 审计对象：本机 DSH Desktop Runtime **0.2.2-rc.5**  
> 依赖版本：Cordis **4.1.0**，Cordis Loader **1.1.0**  
> 源码位置：`D:\work\DSH_Desktop\resources\app.asar\dsh\node_modules\@deepseek-ai\...`  
> 说明：这是对已安装包内 `src/` 的静态对照，不是对线上最新 DSH 的承诺。

## 一、审计方法

本次对照了三类材料：

1. 本机 DSH 的 `dsh-doc` 文档：
   - `references/plugin-development.md`
   - `references/host-plugin.md`
2. 官方插件模板：
   - `templates/decoration/package.json`
   - `templates/decoration/cordis.patch.yml`
   - `templates/decoration/index.js`
   - `templates/decoration/client.js`
3. 已安装包内的源码：
   - `@deepseek-ai/cordis/src/registry.ts`
   - `@deepseek-ai/cordis/src/fiber.ts`
   - `@deepseek-ai/dsh-package-manifest/src/types.ts`
   - `@deepseek-ai/dsh-client-modules/src/client/manifest.ts`
   - `@deepseek-ai/dsh-client-modules/src/index.ts`
   - `@deepseek-ai/dsh-plugin-manager/src/index.ts`

## 二、源码链路

```mermaid
flowchart LR
  P["package.json<br/>dsh.bundle.patch"] --> L["cordis Loader<br/>Entry / patch"]
  L --> F["Cordis Fiber<br/>配置校验 / 生命周期"]
  F --> A["Plugin.apply(ctx, config)"]
  C["package.json<br/>dsh.client"] --> S["client-modules<br/>扫描 client 声明"]
  S --> B["window.__DSH_BOOT__<br/>entry graph"]
  B --> M["__ModuleLoader__.load<br/>{id, factory}"]
  M --> U["slot 注册 / Client UI"]
```

这条链路是“源码级”的结构图，不包含 slot 的具体注册约束。

![DSH 插件生命周期：同一 package.json，两条装配路径](assets/media/diagrams/dsh-plugin-lifecycle.gif)

*图 C-1：手绘风装配路径。上面是 Host 路径：`dsh.bundle.patch` 经 Loader、Cordis Fiber 到 `apply`；下面是可选的 Client 路径：`dsh.client` 经 client scan、`__DSH_BOOT__` 到 `ModuleLoader` 与 slot。两条路径共用同一份 `package.json`，Host-only 插件可以没有 client 声明。*

## 三、结论对照表

| 课程结论 | 文档依据 | 源码依据 | 级别 |
|---|---|---|---|
| Bundle 通过 `package.json.dsh.bundle.patch` 声明 | `host-plugin.md` | `dsh-package-manifest/src/types.ts` `DshBundleManifest` | 源码级 |
| `patch` 可以是单个路径或路径数组 | `host-plugin.md` 未强调 | `DshBundleManifest.patch: string \| string[]` | 源码级 |
| `dsh.bundle` 还有 `platforms` / `listedByDefault` | 文档未展开 | `DshBundleManifest` 字段 | 源码级 |
| Client 声明包含 `platform` / `inject` / `immediately` / `external` | `host-plugin.md` 提到部分 | `DshClientManifest` + `parseDshClient()` | 源码级 |
| `dsh.client.inject` 是 **package-name dependency**，不是 Cordis 服务注入 | 文档容易误读 | `DshClientManifest.inject` 注释 + `parseDshClient` | 源码级，需纠正 |
| Host 入口支持函数 / 类 / `{apply}` 对象 | `host-plugin.md` | `cordis/src/registry.ts` `Plugin` 联合类型 | 源码级 |
| `apply(ctx, config)` 是对象插件入口 | `host-plugin.md` | `registry.ts` `Plugin.Object` | 源码级 |
| `Config` 是 Standard Schema，启动前校验 | `host-plugin.md` | `fiber.ts` `resolveConfig()` | 源码级 |
| 异步配置校验不支持 | 文档未说明 | `resolveConfig()` 明确抛 `TypeError` | 源码级 |
| `ctx.effect` 的 disposer 按注册逆序执行 | 文档说返回清理 | `fiber.ts` `Disposable` / `Fiber` 清理 | 源码级 |
| Fiber 状态有 PENDING / LOADING / ACTIVE / FAILED / UNLOADING / DISPOSED | 文档未列全 | `fiber.ts` `FiberState` | 源码级 |
| Client bundle 通过 `window.__ModuleLoader__.load({id, factory})` 注册 | 模板 `client.js` | `dsh-client-modules` 的 lazy-CJS 模块表 | 源码级 |
| 插件安装由 Plugin Manager 执行 | `plugin-development.md` | `dsh-plugin-manager/src/index.ts` | 源码级（流程仍需实测） |
| `conversation.composer.dock` slot | 官方 decoration 模板 | `dsh-client-ui-conversation/src/client/apply.ts` L465-478：`conversation.composer.bar` 的子 slot，kind=list，scope=session | 源码级（slot 定义）；注册 API 未审计 |

## 四、必须纠正的点

### 1. `dsh.client.inject` 不是 Cordis 服务注入

`DshClientManifest.inject` 在源码里的注释是：

> Informational package-name dependencies, not Cordis service injection.

它描述的是 **客户端包之间的加载依赖**，不是 Host 侧 `ctx.inject()` 那种服务依赖。课程第 13 章和第 02 章的旧表述需要改。

### 2. `dsh.bundle.patch` 不一定是单个文件

源码类型是：

```ts
patch: string | string[]
```

一个 bundle 可以按顺序应用多个 patch 文件。

### 3. `Config` 不支持异步校验

`resolveConfig()` 明确：

```ts
if ('then' in result) {
  throw new TypeError('Async config validation is not supported')
}
```

所以插件配置 schema 必须是同步 Standard Schema。

### 4. `ctx.effect` 的清理顺序

Disposer 按注册逆序执行；异步 disposer 会被 await。课程里应避免只写“返回清理函数”，要补“逆序 + 可异步”。

### 5. 安装成功不等于能力可用

`plugin-development.md` 和 `host-plugin.md` 都强调：
- `application` / `warnings` 才决定是否 live；
- 安装新 bundle 可能通过 HMR 生效，替换已安装包通常需要 restart；
- 需要在新会话里验证能力。

## 五、版本矩阵

| 项 | 本机审计值 | 说明 |
|---|---|---|
| DSH Desktop Runtime | `0.2.2-rc.5` | `dsh/package.json` |
| Cordis | `4.1.0` | runtime dependency |
| Cordis Loader | `1.1.0` | runtime dependency |
| 金宝项目依赖的 DSH 包 | `0.1.5-rc.2` | 项目 `package.json`，与运行时不同 |
| 课程插件示例 | 模板级 | 尚未在本机执行安装验证 |

## 六、还没验证的

- `ctx.slots.register` 的完整 API 约束（slot 名和 kind/scope 已从源码确认）；
- 实际 `install_bundle` 在隔离 profile 中的完整行为；
- HMR / restart / remove 的真实状态；
- 不同 DSH 版本之间的字段差异。

这些应在后续用隔离 profile 实测，不能只凭源码和文档下结论。

## 七、对课程的影响

- 第 02 章：补 `dsh.bundle` / `dsh.client` 的源码级字段；
- 第 03 章：补 `apply` 的三种入口、`Config` 同步校验；
- 第 13 章：纠正 `dsh.client.inject` 语义；
- 第 14 章：补 `ctx.effect` 逆序清理和 Fiber 状态；
- 第 15 章：补安装 live 状态和 restart 条件；
- 兼容矩阵：区分“运行时版本”和“金宝依赖版本”。

## 八、来源

- DSH 运行时 `dsh/package.json`
- `@deepseek-ai/dsh-package-manifest/src/types.ts`
- `@deepseek-ai/dsh-client-modules/src/client/manifest.ts`
- `@deepseek-ai/dsh-client-modules/src/index.ts`
- `@deepseek-ai/cordis/src/registry.ts`
- `@deepseek-ai/cordis/src/fiber.ts`
- `@deepseek-ai/dsh-plugin-manager/src/index.ts`
- `dsh-doc/references/plugin-development.md`
- `dsh-doc/references/host-plugin.md`
""")
