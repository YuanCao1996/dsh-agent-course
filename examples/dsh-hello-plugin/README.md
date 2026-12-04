# dsh-hello-plugin

第 03 章的完整示例：一个最小的 DSH Client 插件。

它在输入框下方显示一个 `Hello DSH` 徽章，用来验证：

- `package.json` 的 bundle/client 声明
- `cordis.patch.yml` 插入插件行
- `index.js` Host 入口
- `client.js` Client 渲染
- locale 元数据与图标

## 文件

```text
package.json
cordis.patch.yml
index.js
client.js
locale/en.json
locale/zh.json
docs/DETAIL.md
icon.svg
```

## 安装

1. 打开 DSH 的 Plugins 页面
2. 选择 Add plugin
3. 选择这个目录
4. 启用 Hello DSH badge
5. 新建会话，查看输入框下方

## 说明

- 基于 DSH 官方 decoration 模板适配，最小化到只显示一个徽章。
- 不同 DSH 版本的 slot 可能变化；如果安装成功但看不到徽章，先看插件诊断。
- 这里没有真实客户端操作，也没有游戏自动化。
