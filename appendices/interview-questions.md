# 面试题索引：把每一章变成可回答的问题

> 面向大学生与转岗同学：读完一章，不只记住概念，还能在面试里**画出机制、落到项目、讲清权衡**。  
> 说明：题目来自 2025–2026 年公开面经与技术社区，不是任何公司的官方题库；回答为本课程原创，结合金宝项目与 DSH 源码审计。

## 一、题目来源

| 来源 | 内容 | 链接 |
|---|---|---|
| 字节 Agent 开发四面面经 | Prompt、幻觉、Function Calling、RAG、Agent、MCP、记忆、路由 | [原文](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md) |
| 字节番茄小说 Agent 一面 | 混合检索、三层记忆、Plan-and-Execute、Planner/Worker/Reviewer、Token 预算 | [原文](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md) |
| 阿里云 Agent 65 题 | Agent 架构、记忆、工具调用、MCP、死循环、上下文溢出 | [原文](https://developer.aliyun.com/article/1739618) |
| llm-interview 面经库 | 淘天/腾讯/阿里/美团 Agent、RAG、系统设计 | [GitHub](https://github.com/yuyouyu32/llm-interview) |
| AI Agent 面试指南 | Function Calling、工具路由、编排、MCP、安全 | [GitHub](https://github.com/bcefghj/ai-agent-interview-guide) |
| LeetCode Harness 面试真题 | Harness、状态、循环终止、上下文、可观测性 | [原文](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/) |
| LeetCode AI Coding 面试真题 | AI 工具、Agent/RAG 原理、系统设计 | [原文](https://leetcode.cn/discuss/post/4020677/da-han-aibian-cheng-ai-codingzhen-ti-by-wt56a/) |
| Anthropic: Building effective agents | Workflow 与 Agent 的边界、模式选型 | [原文](https://www.anthropic.com/research/building-effective-agents) |

## 二、答题框架

面试不是背定义。一个高分回答通常只有四步：

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"]
  B --> C["落到项目"]
  C --> D["讲权衡与失败"]
```

1. **先给结论**：一句话回答“是什么/为什么”，不要从盘古开天讲起。
2. **画机制**：用本章图或白板画出输入、状态、工具、反馈和终止条件。
3. **落到项目**：说清你实际怎么实现、指标是什么、失败案例是什么。
4. **讲权衡**：主动说代价、边界和不适用场景，比“保证正确”更像工程师。

项目深挖通常追三层：

```mermaid
flowchart TB
  W["为什么做"] --> H["怎么实现"]
  H --> P["怎么证明有效"]
  P --> F["失败时怎么降级/追溯"]
```

## 三、章节对照表

| 章节 | 本章面试题 | 主要来源 |
|---|---|---|
| [00 课程地图](chapters/00-course-map.html) | 3 分钟讲清一个 Agent 项目 | 字节番茄 |
| [01 Agent 是什么](chapters/01-what-is-agent.html) | Agent 与 Chatbot 的本质区别 | 字节、阿里云 |
| [02 DSH 与插件模型](chapters/02-dsh-and-plugins.html) | Agent = Model + Harness；Host/Client 如何体现 | Harness 真题 |
| [03 第一个 DSH 插件](chapters/03-first-dsh-plugin.html) | 安装成功但功能没出现怎么排查 | Harness、源码审计 |
| [04 工具调用与 ReAct](chapters/04-tool-use-and-react.html) | Function Calling 原理、选错工具/参数错误 | 字节、工具指南 |
| [05 游戏 Agent fixture](chapters/05-game-agent-fixture.html) | 如何测试一个不确定的 Agent | 字节、Harness |
| [06 上下文工程](chapters/06-context-engineering.html) | 上下文腐化与窗口预算 | 字节、阿里云 |
| [07 记忆](chapters/07-memory.html) | 三层记忆、冲突与过期 | 字节、阿里云 |
| [08 规划与任务分解](chapters/08-planning.html) | Plan-and-Execute vs ReAct、DAG | 字节番茄 |
| [09 多 Agent 协作](chapters/09-multi-agent.html) | 主从通信、异常、Token 预算 | 字节 |
| [10 RAG 与知识库](chapters/10-rag-and-knowledge.html) | RAG 评估、混合检索、Rerank | 淘天、阿里 |
| [11 评测与可观测性](chapters/11-evaluation-observability.html) | Agent 系统指标怎么定 | 淘天、字节 |
| [12 安全与人工审批](chapters/12-safety-and-human-approval.html) | 越权、泄密、Prompt Injection | 工具指南、字节 |
| [13 插件 UI](chapters/13-plugin-ui.html) | UI 插件五道门 | Harness、源码审计 |
| [14 配置与生命周期](chapters/14-plugin-config-lifecycle.html) | 配置、HMR、资源清理 | Harness、源码审计 |
| [15 测试与发布](chapters/15-plugin-testing-release.html) | 打包后仍可用、可回滚 | Harness、源码审计 |
| [16 游戏状态与 OCR](chapters/16-game-state-and-ocr.html) | 多源融合与 OCR 校验 | 美团、字节 |
| [17 技能库与 Action DSL](chapters/17-skill-library-action-dsl.html) | 为什么不让模型直接输出坐标 | 工具指南、阿里云 |
| [18 离线回放与评测](chapters/18-offline-replay-evaluation.html) | 回放能证明什么、不能证明什么 | 淘天、字节 |
| [19 Capstone](chapters/19-capstone-safe-operation.html) | 实时 Agent 的延迟、安全与降级 | 淘天、腾讯 |
| [20 Agent 设计模式](chapters/20-agent-design-patterns.html) | Workflow 还是 Agent | Anthropic、字节 |
| [21 MCP 与工具协议](chapters/21-mcp-and-tool-protocols.html) | MCP vs Function Calling、多工具治理 | 字节、工具指南 |

## 四、高频追问清单

- **死循环**：最大步数、状态哈希、动作重复检测、人工停止。
- **上下文溢出**：80% 摘要、90% 收束、95% 抛错；不要等 100%。
- **工具选错**：描述边界、工具路由、参数校验、白名单、重试/降级。
- **幻觉**：RAG、结构化输出、工具查证、事实校验、允许说“不知道”。
- **多 Agent**：最小任务包、全局 Token 预算、最大深度、结果 Schema、角色权限。
- **RAG**：Recall@K、Faithfulness、混合检索、Rerank、版本/新鲜度。
- **安全**：模型不持有密钥、最小权限、人工确认、审计、输出脱敏。
- **发布**：可复现构建、文件/签名校验、新会话验证、restart、回滚。

## 五、使用建议

1. 先读章节和图，再回答本章题；不要只看“标准答案”。
2. 用“结论 → 机制 → 项目 → 权衡”写成 200 字口述稿。
3. 准备一个失败案例：现象、定位、修复、如何防回归。
4. 遇到没做过的题，先说边界和假设，再给方案；不要硬编经历。

> 面试官真正想确认的是：你是否理解系统为什么这样设计，能否在失败时定位和降级，而不是能否背出名词。
