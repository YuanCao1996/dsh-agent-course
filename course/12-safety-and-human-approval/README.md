# 12 安全与人工审批

## 本章要回答什么

- 为什么“能操作”不等于“应该自动操作”？
- 哪些动作必须人工确认？
- 本地仿真为什么仍然需要安全边界？

## 概念与问题

```mermaid
flowchart LR
  P[Proposal] --> C{Policy check}
  C -->|allow| A[Action]
  C -->|block| H[Human review]
  H --> A
  A --> L[Audit log]
```

风险分类：

| 风险 | 例子 | 策略 |
|---|---|---|
| 账号/合规 | 真实客户端自动操作 | 禁止 |
| 误操作 | 点错目标、买错装备 | 白名单/确认 |
| 数据 | 凭据、聊天、玩家名 | 最小化/脱敏 |
| 成本 | 无限循环调用模型 | 预算/步数 |
| 可解释性 | 无法说明为什么执行 | 记录依据 |

## 参考文献

- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents)（约 28k star）
- [AutoGen human-in-the-loop](https://github.com/microsoft/autogen)（约 62k star）
- [Shielded Reinforcement Learning survey](https://www.sciencedirect.com/science/article/pii/S2667305326001031)（2026）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | 约 28k | 人类审批、工具边界、可恢复执行 |
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | Human-in-the-loop 模式 |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | 约 38k | 动作与决策审计 |

## 本项目怎么做

金宝目前坚持“建议而非真实操作”：

- 模型输出只进入播报/悬浮窗；
- 没有真实客户端键鼠自动化；
- 仿真操作只对 fixture；
- 设置中提供播报/语音/展示开关；
- 发布包不包含仿真/自动操作工具。

### 安全闸门

```text
真实客户端检测
  → 存在则拒绝启动仿真
  → 不存在才允许 fixture + 假 API
```

![工具边界：模型不能直接变成命令](../../assets/media/diagrams/tool-boundary.gif)

*图：手绘风工具调用链。模型只能生成结构化的工具名和参数，经过 schema 校验、权限/审批后才由宿主执行；自由坐标、shell、任意 URL 和无审批写操作都不在模型的动作空间里。*

## 相关工作：Lumine 2 的安全警告

Lumine 2 明确警告：OS 级键鼠事件不局限于游戏窗口，Server 默认无认证且监听 `0.0.0.0`，建议隔离环境、受限账号和持续人工监督。

这正好说明：能力越强，越需要执行边界。本项目选择“只出建议 + fixture 仿真”，不是技术做不到，而是风险选择。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)

## 踩过的坑

- “本地”被误解为“无风险”：自定义局仍在服务器上。
- 为了测试方便，把真实凭据复制到隔离目录。
- 没有急停/关闭开关，模型循环时无法立即停止。
- 只记录成功动作，事故后无法还原。

## 科研延伸：AgentDojo：工具返回数据也是攻击面

> 论文：**AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents（NeurIPS 2024）**，[原文](https://arxiv.org/abs/2406.13352)。
>
> **核心发现**：提供 97 个真实任务和 629 个安全测试用例，研究工具返回的不可信数据如何劫持 Agent；现有攻击与防御都未完全解决。
>
> **与本章的关系**：本章的“工具边界+人工审批”是防御的一层；AgentDojo 提醒：数据与指令必须分离，工具返回值也要按不可信输入处理。
>
> **可继续研究**：把注入用例迁移到 OCR、网页检索和本地文件读取，做游戏 Agent 的安全基准。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：如何防止工具调用越权、泄密和提示注入？

> 来源：[工具调用面试指南](https://github.com/bcefghj/ai-agent-interview-guide)、[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)。

**题目**：模型被用户诱导去读别人的数据，或者调用高风险工具，系统怎么兜底？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：模型不持有身份和密钥；权限由服务端按会话用户/租户校验，工具最小权限，敏感操作人工确认，所有调用可审计。
2. **画机制**：对照本章图，模型只能提出结构化 Tool call，经过 schema、权限/审批、宿主执行；自由坐标、shell、任意 URL、无审批写操作不在动作空间。
3. **落到本项目**：金宝坚持“建议而非真实操作”，没有真实客户端键鼠自动化；仿真操作只对 fixture；发布包不含仿真/自动操作工具；设置里可关闭播报/语音/展示。
4. **讲权衡**：安全会增加摩擦和延迟，但高风险动作不能靠“模型很聪明”兜底；提示注入要按不可信输入处理，工具返回值也要清洗。

**面试官追问**：本地运行就没有风险吗？  
**答**：不是。自定义局仍在服务器上，凭据、聊天、玩家名都可能泄漏；本地只降低了操作风险，不消除数据和合规风险。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

安全的核心是**最小权限、人工确认、可审计、可停止**；不是“模型很聪明”就可以放开。
