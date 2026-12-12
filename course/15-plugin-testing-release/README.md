# 15 插件测试与发布

## 本章要回答什么

- 插件如何验证“打包后仍可用”？
- 版本、兼容性、文件清单如何管理？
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

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

发布不是“打个 tag”，而是**可复现构建 + 全量测试 + 文件校验 + 回滚方案**。
