# 15 插件测试与发布

## 本章要回答什么

- 插件如何验证“打包后仍可用”？
- 发布物应该包含哪些文件、如何校验完整性？
- 版本、兼容性、升级与回滚如何管理？
- 发布包和开发目录为什么表现不同？

## 概念与问题

```mermaid
flowchart LR
  D[Dev dir] --> P[Pack]
  P --> V[Verify files]
  V --> I[Install]
  I --> R[Runtime verify]
  R --> T[Tag/release]
```

| 检查 | 目的 |
|---|---|
| `files` / packed list | 运行时文件是否齐全 |
| manifest/version | 版本与兼容性 |
| install | 安装流程是否通过 |
| new session | 代码是否真正加载 |
| uninstall/upgrade | 清理与替换 |

![插件发布：构建、安装、验证与回滚](../../assets/media/diagrams/chapters/15-plugin-testing-release.gif)

*图：发布链路从干净 worktree 到新会话验证和回滚；application/warnings 才决定变更是否 live。*

### 一条发布 trace

| 阶段 | 发生什么 | 检查 |
|---|---|---|
| 1. 干净构建 | 从干净 worktree/固定依赖构建 | 无未提交 WIP、可复现 |
| 2. 打包 | 生成完整包/应用层/补丁 | `files` 清单完整 |
| 3. 完整性 | checksum、签名、manifest | 与发布物一致 |
| 4. 安装 | 在干净 profile/环境安装 | 无残留、版本正确 |
| 5. 新会话验证 | 加载 Host/Client，跑 smoke test | 能力实际可用 |
| 6. restart 验证 | 替换包/重启场景 | 变更是否 live |
| 7. 回滚 | 失败退回上一版 | 数据/配置兼容 |

### 发布物矩阵

| 产物 | 包含什么 | 用途 |
|---|---|---|
| 完整包 | 运行时 + 应用 + 资源 | 首次安装/离线安装 |
| 应用层包 | 业务代码/资源 | 小版本升级 |
| 补丁包 | 差异文件 | 快速修复/灰度 |
| manifest/checksum | 文件清单/哈希/签名 | 完整性与防篡改 |
| release notes | 变更、兼容性、回滚说明 | 用户/运维 |

只传主包、漏 app/patch 附件，是常见发布事故。

### 可复现构建

- 固定 Node/pnpm/依赖版本（lockfile）；
- 干净 worktree，禁止把未提交改动打进包；
- 构建脚本记录 commit、版本、构建时间；
- 构建产物哈希可复算；
- 不在构建时动态拉取未固定版本。

### 版本与兼容性

- 语义化版本：breaking / feature / fix；
- 明确适配的 DSH runtime / Cordis 范围；
- breaking change 要写迁移说明；
- 版本号冲突先检查 tag/registry；
- 发布说明写清“是否需要 restart”。

### 升级与回滚

| 场景 | 检查 |
|---|---|
| 升级 | 旧配置能否迁移、旧数据是否兼容 |
| 降级 | 新数据/配置是否会被旧版读坏 |
| 回滚 | 上一版产物、签名、manifest 是否保留 |
| 失败恢复 | 安装中断/签名失败如何回到可用状态 |

回滚不是“再发一版”，而是**保留上一版可验证产物**。

### 发布失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| 缺文件 | 开发能跑，安装后坏 | 用打包产物验证 |
| 版本冲突 | 发布被拒/覆盖 | 先查 tag/registry |
| 签名/清单不一致 | 安装器拒绝/安全告警 | 重新签名/生成 manifest |
| 只跑子集测试 | 回归漏网 | 全量 regression + screens |
| 安装日志当验收 | 实际未 live | 新会话/restart 验证 |
| 无回滚包 | 事故无法恢复 | 保留上一版产物 |

### 发布指标

- 构建可复现率；
- 安装成功率；
- 新会话激活率；
- 升级/回滚成功率；
- 发布后 24h 错误率；
- 平均回滚耗时。

## 参考文献

- DSH 官方插件文档：`references/plugin-development.md`、`references/plugin-details.md`
- [semantic-release](https://github.com/semantic-release/semantic-release)（约 24k star）
- [changesets](https://github.com/changesets/changesets)（约 13k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [semantic-release/semantic-release](https://github.com/semantic-release/semantic-release) | 约 24k | 自动版本与发布流程 |
| [changesets/changesets](https://github.com/changesets/changesets) | 约 13k | 变更集、版本与 changelog |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | 约 3.2k | DSH 插件 release-notes/兼容性文件 |

## 本项目怎么做

金宝有独立发布流程：

- 版本 tag 形如 `v0.3.82-standalone-preview.1`
- GitHub Release 附完整包、应用层包、补丁包
- 发布前跑全量回归 + 截图回归
- 安装器/更新器做签名与清单校验

### 发布检查表

| 项 | 检查 |
|---|---|
| 代码干净 | 干净 worktree |
| 测试 | regression + screens |
| 版本 | 不与已有 tag 冲突 |
| 文件 | 安装包/附件齐全 |
| 回滚 | 失败可退回上一版 |

## 源码对照

> 审计版本：DSH Desktop Runtime `0.2.2-rc.5`。

- Bundle 的 `patch` 可以是一个文件，也可以是按顺序应用的多个文件；
- Plugin Manager 的安装流程会改写 profile 的 package 文件并调用 pnpm（`dsh-plugin-manager/src/index.ts`）；
- 安装新 bundle 可能通过 HMR 生效；替换已安装包通常需要 restart；
- `application` / `warnings` 才决定变更是否 live，不是安装日志；
- 因此发布检查必须包含“新会话验证”和“restart 场景”。

## 踩过的坑

- 开发目录能跑，打包后缺文件。
- 版本号被其他分支占用。
- 只传主包，漏了 app/patch 附件。
- 发布前只跑相关测试，不跑全量回归。
- 安装包签名失败，但日志被忽略。

## 科研延伸：SWE-bench：真实仓库任务的执行评测

> 论文：**SWE-bench: Can Language Models Resolve Real-World GitHub Issues?（ICLR 2024）**，[原文](https://arxiv.org/abs/2310.06770)。
>
> **核心发现**：2,294 个真实 GitHub issue/PR，要求模型修改代码并通过测试；发布时最强模型 Claude 2 仅解决 1.96%。
>
> **与本章的关系**：本章的“打包后仍可用”与 SWE-bench 的“执行式验收”同源：不是看日志，而是看最终行为。
>
> **可继续研究**：研究发布回归的污染与泄漏：测试集是否被训练数据见过，如何构造 holdout。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：Agent/插件发布如何保证“打包后仍可用”并可回滚？

> 来源：[Harness 工程面试真题](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/)、[DSH 源码审计](../appendices/dsh-source-audit.md)。

**题目**：开发目录能跑，装到用户环境就坏；你怎么设计发布检查？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：发布是可复现构建 + 文件/签名校验 + 安装后新会话验证 + 可回滚，不是打一个 tag。
2. **画机制**：对照本章图，干净 worktree → 全量回归 → 打包签名 → 安装 → 新会话/restart 验证 → 回滚。
3. **落到本项目**：金宝有独立版本 tag、完整包/应用层包/补丁包、安装器签名与清单校验；发布前跑全量回归和截图回归，失败能退回上一版。
4. **讲权衡**：安装日志不是验收标准；DSH 插件还要看 `application/warnings` 是否 live、新会话是否加载、替换包是否需要 restart。

**面试官追问**：为什么开发目录和打包后表现不同？  
**答**：文件清单、依赖、Client 模块、资源路径、签名/权限都可能不同；必须用打包产物做安装验证，不能只测源码目录。

**追问 2：安装包签名/清单不一致怎么办？**  
**答**：不要绕过校验。重新生成 manifest/checksum、用正确密钥签名、在干净环境复验安装和新会话；同时保留上一版可回滚产物，查清是构建、传输还是缓存导致的不一致。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

发布不是“打个 tag”，而是**可复现构建 + 全量测试 + 文件校验 + 回滚方案**。
