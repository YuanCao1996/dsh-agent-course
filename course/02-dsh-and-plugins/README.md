# 02 DSH 与插件模型

## 本章目标

- 知道 DSH 是什么、不是什么
- 理解 Profile / Bundle / Patch / Host / Client
- 知道一个 DSH 插件由哪些文件组成

## 前置要求

- 完成 00、01
- 本机安装过 DSH（不要求开发版）

## DSH 是什么

DSH（DeepSeek Harness）是 Agent 的宿主运行时：

- 管理模型、工具、会话、上下文
- 加载插件和 Agent preset
- 把 Host 能力暴露给 Client UI

它不是“某个具体 Agent”，而是 Agent 的运行环境。

## 关键概念

### Profile

一个用户配置 + 插件安装环境。不同 profile 的插件互不影响。

### Bundle

一个可安装的插件包，至少包含：

```text
package.json
cordis.patch.yml
index.js          # Host 入口，通常导出 apply(ctx, config)
```

如果需要 UI，还会有 `client.js`。

### Patch

`cordis.patch.yml` 声明如何把插件插入 DSH 的配置：

```yaml
- insert:
    - id: my-plugin
      name: '@local/my-plugin'
```

### Host / Client

- Host：在 DSH 主进程运行，注册工具、命令、服务。
- Client：在浏览器 UI 运行，注册页面、面板、组件。

一个只做后台能力的插件可以只有 Host；一个只做展示的插件可以主要是 Client。

## 学习建议

先读真实的 DSH 插件仓库：

- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)
  - 看 `package.json`
  - 看 `cordis.patch.yml`
  - 看 `src/`、`lib/`、`skills/`、`docs/`
  - 看 `README_ZH.md`

## 自测

- [ ] 我能解释 Profile 和 Bundle 的区别
- [ ] 我知道 Host 和 Client 各运行在哪里
- [ ] 我能说出一个最小插件需要哪三个文件

## 下一步

[03 第一个 DSH 插件](../03-first-dsh-plugin/README.md)
