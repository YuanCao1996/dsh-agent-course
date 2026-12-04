# dsh-hello-plugin（skeleton）

这是第 03 章的插件骨架目录，下一版会补齐为可安装模板。

当前只放说明，避免给出与当前 DSH API 不一致的“看似能跑”的代码。

## 需要的文件

```text
package.json
cordis.patch.yml
index.js
```

## 参考

- 第 03 章：`course/03-first-dsh-plugin/README.md`
- 真实 DSH 插件：[NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)
- DSH 插件文档：本机 DSH 的插件开发文档 / 模板

## 安全

不要为了测试插件操作真实 LoL 客户端；插件课程与游戏 Agent 章节是分开的。
