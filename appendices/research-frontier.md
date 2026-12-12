# 科研前沿：22 章论文地图

> 面向准备读研/读博、做 Agent 科研的同学：每章配一篇近年论文，说明它解决什么问题、核心发现是什么、和本章工程有什么关系，以及还能往哪里做。  
> 选文标准：顶会/顶刊或高影响力 arXiv，2023–2026 为主，优先有开源代码、可复现实验、与本章直接相关的工作。引用均给 arXiv/DOI 链接。

## 一、怎么读一篇 Agent 论文

```mermaid
flowchart LR
  A["问题与假设"] --> B["环境与动作空间"]
  B --> C["方法与基线"]
  C --> D["指标与失败分析"]
  D --> E["局限与可复现性"]
```

读论文时不要只看 SOTA 数字，重点看四件事：

1. **任务定义**：观察是什么，动作空间是什么，episode 如何结束；
2. **环境与数据**：真实、仿真还是合成；是否有数据泄漏；
3. **指标**：成功率、pass@k、pass^k、成本、延迟，分别回答什么问题；
4. **失败分析**：作者自己承认哪些失败模式，哪些能被工程规避。

## 二、22 章论文地图

| 章 | 论文 | 年份/ venue | 核心结论 |
|---|---|---|---|
| 00 | [A Survey on Large Language Model-Based Game Agents](https://arxiv.org/abs/2404.02039) | arXiv 2024 | 游戏 Agent 的环境、能力与评测仍缺统一基准 |
| 01 | [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) | ICLR 2023 | 推理与行动交替，比只推理或只行动更稳 |
| 02 | [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793) | NeurIPS 2024 | ACI 接口设计本身能显著改变 Agent 表现 |
| 03 | [ToolLLM: Facilitating LLMs to Master 16000+ Real-world APIs](https://arxiv.org/abs/2307.16789) | ICLR 2024 | 大规模 API 需要检索、决策树搜索和多工具编排 |
| 04 | [Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761) | NeurIPS 2023 | 模型可自学“何时调用、传什么参数” |
| 05 | [Cradle: Empowering Foundation Agents Towards General Computer Control](https://arxiv.org/abs/2403.03186) | arXiv 2024 | 截图→键鼠的统一接口可跨游戏/软件 |
| 06 | [A Survey of Context Engineering for Large Language Models](https://arxiv.org/abs/2507.13334) | arXiv 2025 | 上下文是检索、记忆、工具、状态的系统组合 |
| 07 | [A-MEM: Agentic Memory for LLM Agents](https://arxiv.org/abs/2502.12110) | NeurIPS 2025 | 记忆应动态组织、链接和演化，而非静态向量库 |
| 08 | [An LLM Compiler for Parallel Function Calling](https://arxiv.org/abs/2312.04511) | ICML 2024 | 先规划 DAG 再并行执行，可降延迟和成本 |
| 09 | [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) | NeurIPS 2025 D&B | 多 Agent 失败多来自系统设计，不是模型不够强 |
| 10 | [Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](https://arxiv.org/abs/2310.11511) | ICLR 2024 | 按需检索 + 反思 token，提升事实性 |
| 11 | [τ-bench: A Benchmark for Tool-Agent-User Interaction](https://arxiv.org/abs/2406.12045) | arXiv 2024 | 真实任务要测多次一致性，pass^k 比单次成功率更严格 |
| 12 | [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses](https://arxiv.org/abs/2406.13352) | NeurIPS 2024 | 工具返回的不可信数据可劫持 Agent |
| 13 | [OSWorld: Benchmarking Multimodal Agents in Real Computer Environments](https://arxiv.org/abs/2404.07972) | NeurIPS 2024 | GUI grounding 与操作知识是桌面 Agent 的主要瓶颈 |
| 14 | [AgentOps: Enabling Observability of LLM Agents](https://arxiv.org/abs/2411.05285) | arXiv 2024 | 生命周期各阶段都需要可追踪的 artifact |
| 15 | [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770) | ICLR 2024 | 真实仓库任务需要执行环境与跨文件修改 |
| 16 | [GPT-4V(ision) is a Generalist Web Agent, if Grounded](https://arxiv.org/abs/2401.01614) | ICML 2024 | 视觉规划不是瓶颈，grounding 才是 |
| 17 | [Voyager: An Open-Ended Embodied Agent with LLMs](https://arxiv.org/abs/2305.16291) | TMLR 2024 | 技能库 + 自动课程支持开放世界长期探索 |
| 18 | [LOLPlay: Benchmarking Real-Time Visual Agents in League of Legends](https://arxiv.org/abs/2611.03685) | arXiv 2026 | 实时游戏要测子目标、时序和“场景已变” |
| 19 | [Lumine 2: An Open Generalist Agent for Completing Full-Length AAA Games](https://arxiv.org/abs/2612.02332) | arXiv 2026 | 近期帧 + 多分钟情节记忆，支撑长程 AAA 游戏 |
| 20 | [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) | NeurIPS 2023 | 用语言反思和情景记忆替代权重更新 |
| 21 | [MCPXKIT: The Unified Toolkit for Analyzing MCP Security](https://arxiv.org/abs/2508.12538) | TDSC 2026 | MCP 工具描述与返回数据是新攻击面 |

## 三、六篇精读

### 1. MAST：多 Agent 为什么失败

![MAST 失败分类重绘](../assets/papers/mast-taxonomy.svg)

> 据 [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) Figure 1 的结论重绘；原论文统计 1642 条执行轨迹，提出 14 种失败模式、3 个类别。

- **系统设计**：角色/流程/终止条件没设计好；
- **智能体间错位**：信息隐藏、忽略输入、任务偏离；
- **任务验证**：过早结束、验证不足、错误验证。
- 论文指出：很多失败不能靠换更强模型解决，需要结构性的系统重设计；简单加入“验证 Agent”也可能不够。

**可做的研究**：把失败分类做成运行时检测器；比较“加一个 Reviewer”与“改通信协议”的收益；把 MAST 用到游戏 Agent 的失败归因。

### 2. AgentDojo：工具返回的数据不可信

![AgentDojo 攻击面重绘](../assets/papers/agentdojo-attack.svg)

> 据 [AgentDojo](https://arxiv.org/abs/2406.13352) 的任务/攻击设置重绘；论文包含 97 个任务、629 个安全测试用例。

- 用户任务 → Agent 调用工具 → 工具返回网页/邮件等不可信内容；
- 注入指令可以藏在返回数据里，诱导 Agent 执行恶意动作；
- 论文发现现有攻击并非全能，防御也远未解决；安全属性要分项评估。

**可做的研究**：在游戏 Agent 的 OCR/网页检索结果里注入指令；比较“数据/指令分离”“能力最小化”“人工确认”三类防御。

### 3. τ-bench：用 pass^k 测一致性

![τ-bench 评估流程重绘](../assets/papers/tau-bench-flow.svg)

> 据 [τ-bench](https://arxiv.org/abs/2406.12045) 的评估协议重绘；论文报告 GPT-4o 任务成功率不足 50%，retail 的 pass^8 不足 25%。

- 用户由 LLM 模拟，Agent 调领域 API，最后比较数据库终态与目标态；
- 单次成功不够，`pass^k` 衡量同一任务重复 k 次都成功的概率；
- 真实任务还要遵守领域规则，不能只看“答对”。

**可做的研究**：把游戏 Agent 的“建议一致性”做成 pass^k；比较不同温度/重试策略对可靠性的影响。

### 4. A-MEM：记忆要会组织、链接和演化

![A-MEM 记忆网络重绘](../assets/papers/a-mem-network.svg)

> 据 [A-MEM](https://arxiv.org/abs/2502.12110) 的 Zettelkasten 式记忆设计重绘；论文在六个基础模型上报告了相对现有记忆系统的提升。

- 新记忆写成结构化 note，提取关键词/标签/上下文；
- 与历史记忆建立链接，新记忆可触发旧记忆的属性更新；
- 记忆不是“存进去再 top-k”，而是持续组织、演化和可追溯。

**可做的研究**：给对局记忆加“版本/置信度/来源”；比较图记忆与快照记忆在长局中的召回；研究记忆污染与纠错。

### 5. Self-RAG：按需检索 + 自我反思

![Self-RAG 反思 token 重绘](../assets/papers/self-rag-loop.svg)

> 据 [Self-RAG](https://arxiv.org/abs/2310.11511) 的 reflection token 流程重绘；论文报告在开放域 QA、推理和事实核查上优于 ChatGPT 与 RAG-Llama2-chat。

- 不是每次都检索；模型先判断“要不要检索”；
- 生成中用 reflection token 评估证据相关性、支持度和有用性；
- 推理时可控制检索频率与引用行为。

**可做的研究**：把“是否值得查资料/查图”做成可学习策略；把游戏证据的时效性纳入 reflection；研究小模型上的反思 token 蒸馏。

### 6. Lumine 2：长程游戏 Agent 的双时间尺度记忆

![Lumine 2 双时间尺度重绘](../assets/papers/lumine2-memory.svg)

> 据 [Lumine 2](https://arxiv.org/abs/2612.02332) 的近期帧 + 情节记忆设计重绘；论文报告在 30+ 款游戏和完整 AAA 游戏上的长程进展。

- 最近 24 秒帧保证动作连续性；
- 多分钟 reasoning episode 保证长程目标不丢；
- 原始像素输入 → 键盘/鼠标动作，端到端长程执行。

**可做的研究**：把“建议有效期”和双时间尺度结合；研究情节记忆的压缩/检索；在实时约束下比较“更长历史”与“更准检索”。

## 四、研究选题建议

1. **失败分类学**：把 MAST 扩展到实时游戏/桌面 Agent，做运行时失败检测。
2. **可靠性指标**：从 pass@1 转向 pass^k、过期率、建议有效率。
3. **记忆演化**：把 A-MEM 的链接/演化用于对局快照，研究污染与纠错。
4. **安全评测**：把 AgentDojo 的注入用例迁移到 OCR/网页/工具返回。
5. **实时性**：研究“思考更久是否真的更好”，LOLPlay 已给出反例。
6. **可复现性**：固定 fixture、公开 trajectory、报告失败案例，而不只报最好数字。

## 五、引用与版权

- 论文结论均来自原文摘要/正文，链接为 arXiv 或 DOI；
- 本页图片为**据论文思想重绘的示意图**，不是原图复制；原论文版权归作者所有；
- 如果引用论文观点，请同时引用原文，不要只引用本课程。
