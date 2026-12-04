# 学习路径

## 路径 A：游戏玩家 / 非开发者

1. 00 环境与学习地图
2. 01 Agent 是什么
3. 05 游戏 Agent fixture（概念部分）
4. 运行 `examples/hello-agent`

验收：能解释 Agent 循环，并跑通示例。

## 路径 B：Agent 初学者 / 大学生

1. 00 → 01
2. 04 工具调用与 ReAct
3. 02 DSH 与插件模型
4. 03 第一个 DSH 插件

验收：能实现带 2 个工具的 Agent，并创建最小 DSH 插件骨架。

## 路径 C：DSH 插件开发者

1. 00 → 02
2. 03 第一个 DSH 插件
3. 后续：插件 UI、配置、生命周期、测试、发布

验收：能在 DSH 的 Plugins → Add plugin 中安装本地插件并验证。

## 路径 D：游戏 Agent 开发者

1. 00 → 01 → 04
2. 05 游戏 Agent fixture
3. 后续：真实录像回放、OCR、技能库、Action DSL、离线评测

安全边界：只使用 fixture + 假 LCU/Live，不接真实客户端。
