# DSH 版本兼容矩阵

> 这不是 DSH 官方文档，而是课程使用记录。安装前以当前 DSH 文档和实际版本为准。

## 已确认信息

| 项 | 记录 |
|---|---|
| 本机 DSH Desktop Runtime | `0.2.2-rc.5`（`dsh/package.json`，2026-12 审计） |
| 本机 Cordis / Loader | `4.1.0` / `1.1.0` |
| 金宝依赖的 DSH 包版本 | `0.1.5-rc.2`（项目 `package.json`，与运行时不同） |
| 插件入口 | Host `apply(ctx, config)` / Client module loader |
| Bundle 声明 | `dsh.bundle.patch` + `cordis.patch.yml` |
| Client 声明 | `dsh.client.platform` / `inject` / `immediately` / `external`；`inject` 是客户端包名依赖，不是服务注入 |
| 课程示例 slot | `conversation.composer.dock`（源码确认：`dsh-client-ui-conversation/src/client/apply.ts`，kind=list，scope=session） |
| 已验证环境 | 课程 Pages 静态页面；DSH 插件安装**尚未**在隔离 profile 实测 |

## 兼容性检查清单

| 检查项 | 为什么重要 |
|---|---|
| DSH 版本 | API/slot 可能随版本变化 |
| Profile 隔离 | 测试插件不污染用户环境 |
| locale/icon | 插件列表与详情页需要元数据 |
| Client 模块加载 | 安装成功不代表 UI 注册成功 |
| 新会话验证 | HMR/缓存可能掩盖问题 |
| 卸载/升级 | 清理旧资源，避免重复注册 |

## 待验证矩阵

| DSH 版本 | Host API | Client slot | 状态 |
|---|---|---|---|
| 0.2.2-rc.5 | `apply` / `ctx.effect` / `Config` | 模板级，待实测 | 源码审计 |
| 0.1.5-rc.2 | 金宝项目依赖版本 | 未核对 | 项目记录 |
| 后续版本 | 待测 | 待测 | 安装前复核 |

## 升级插件时的检查顺序

```text
读当前 DSH 文档
  -> 对照 package.json / patch
  -> 在隔离 profile 安装
  -> 新会话验证能力
  -> 检查诊断与日志
  -> 记录版本/兼容性
```


完整对照：[DSH 源码对照审计](dsh-source-audit.md)
