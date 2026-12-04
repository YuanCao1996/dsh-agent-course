# 03 第一个 DSH 插件

> 本章目标是**看懂并做出一个最小插件骨架**，不是做一个复杂产品。

## 本章目标

- 创建一个最小 Bundle
- 理解 `package.json`、`cordis.patch.yml`、`index.js` 的职责
- 知道如何安装和验证

## 前置要求

- 完成 02
- 本机 DSH 可以打开 Plugins 页面

## 最小结构

```text
dsh-hello-plugin/
├── package.json
├── cordis.patch.yml
└── index.js
```

### package.json

```json
{
  "name": "@local/dsh-hello-plugin",
  "version": "0.0.1",
  "private": true,
  "type": "module",
  "exports": {
    ".": "./index.js"
  },
  "files": ["index.js", "cordis.patch.yml"],
  "dsh": {
    "bundle": {
      "patch": "./cordis.patch.yml"
    }
  }
}
```

### cordis.patch.yml

```yaml
- insert:
    - id: dsh-hello-plugin
      name: '@local/dsh-hello-plugin'
```

### index.js

```js
export const name = 'dsh-hello-plugin'

export function apply(ctx, config) {
  // Host 侧的扩展点写在这里
  // 例如注册工具、命令或服务
}
```

> 不同 DSH 版本的可选字段可能不同。安装前请以当前 DSH 的插件文档和真实插件仓库为准。

## 安装

在 DSH 中：

1. 打开 Plugins
2. 选择 Add plugin
3. 选择这个目录
4. 启用插件
5. 在**新会话**中验证

## 真正要验证什么

不要只看“安装成功”，要确认：

- 插件行是否出现并被启用
- 新会话是否加载
- Host/Client 是否没有报错
- 你期望的能力是否真的可用

## 练习

1. 把插件 id 改成 `dsh-hello-<你的名字>`
2. 在 `apply` 里加一行日志
3. 重新安装，观察 DSH 日志
4. 在 Issues 里记录你遇到的第一个问题

## 自测

- [ ] 我能独立创建一个 Bundle
- [ ] 我知道 patch 是做什么的
- [ ] 我知道安装成功不等于能力可用

## 下一步

[04 工具调用与 ReAct](../04-tool-use-and-react/README.md)


## 完整可安装示例

本仓库已经提供：

```text
examples/dsh-hello-plugin/
├── package.json
├── cordis.patch.yml
├── index.js
├── client.js
├── locale/en.json
├── locale/zh.json
├── docs/DETAIL.md
└── icon.svg
```

它会在输入框下方显示一个 `Hello DSH` 徽章。

安装：

1. 打开 DSH 的 **Plugins**；
2. **Add plugin**；
3. 选择 `examples/dsh-hello-plugin`；
4. 启用 **Hello DSH badge**；
5. 新建会话，查看输入框下方。

如果安装成功但看不到徽章，先看插件诊断；不同 DSH 版本的 slot 可能变化。
