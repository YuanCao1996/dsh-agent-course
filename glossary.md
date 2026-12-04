# 术语表

| 术语 | 解释 |
|---|---|
| Agent | 能观察环境、决策、执行动作、根据反馈继续行动的智能体 |
| Observation | Agent 看到的状态：文本、结构化数据、截图、工具结果 |
| Action | Agent 执行的动作：回答、调用工具、点击按钮 |
| Tool | Agent 可调用的外部能力，通常有 JSON Schema 参数 |
| ReAct | Reasoning + Acting：想、做、看结果、继续 |
| Context | 本轮送给模型的全部信息 |
| Memory | 跨轮或跨任务保存的信息 |
| Harness | 承载 Agent 的宿主运行时，DSH 是其中一种 |
| Profile | DSH 的用户配置与插件安装环境 |
| Bundle | 插件文件 + `cordis.patch.yml` + `package.json` 的安装单元 |
| Host | 插件在 DSH 进程侧运行的部分 |
| Client | 插件在浏览器 UI 侧运行的部分 |
| Patch | `cordis.patch.yml`，声明插件如何插入 DSH 配置 |
| Fixture | 可控仿真环境，例如假游戏窗口 + 假 API |
| Action DSL | 受限、可校验的动作描述，避免模型直接输出任意操作 |
| LCU | League Client Update API，英雄联盟客户端本地接口 |
| Live Client API | 对局中本地数据接口，默认端口 2999 |
