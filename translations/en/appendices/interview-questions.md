# Interview Questions: Turn Every Chapter into an Answer

> For students and career switchers: after each chapter, you should be able to state the conclusion, draw the mechanism, connect it to a project, and explain the trade-offs.  
> The questions are collected from public 2025–2026 interview reports and technical communities. They are not an official question bank; the answers are original and combine Jinbao with the DSH source audit.

## 1. Sources

| Source | Topics | Link |
|---|---|---|
| ByteDance Agent interview (4 rounds) | Prompt, hallucination, function calling, RAG, Agent, MCP, memory, routing | [Article](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md) |
| ByteDance Fanqie Agent interview | Hybrid retrieval, 3-layer memory, Plan-and-Execute, Planner/Worker/Reviewer, token budget | [Article](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md) |
| Alibaba Cloud Agent 65 questions | Agent architecture, memory, tools, MCP, loops, context overflow | [Article](https://developer.aliyun.com/article/1739618) |
| llm-interview repository | Taotian/Tencent/Alibaba/Meituan Agent, RAG, system design | [GitHub](https://github.com/yuyouyu32/llm-interview) |
| AI Agent interview guide | Function calling, routing, orchestration, MCP, security | [GitHub](https://github.com/bcefghj/ai-agent-interview-guide) |
| LeetCode Harness interview | Harness, state, loop termination, context, observability | [Article](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/) |
| Anthropic: Building effective agents | Workflow vs Agent, patterns | [Article](https://www.anthropic.com/research/building-effective-agents) |

## 2. Answer framework

```mermaid
flowchart LR
  A["Conclusion"] --> B["Mechanism"] --> C["Project evidence"] --> D["Trade-offs"]
```

1. **Conclusion**: answer “what/why” in one sentence.
2. **Mechanism**: draw inputs, state, tools, feedback, and stopping conditions.
3. **Project**: explain what you implemented, the metrics, and a failure case.
4. **Trade-offs**: state costs and limits; “guaranteed correct” is not an engineering answer.

Project deep-dives usually follow three layers:

```mermaid
flowchart TB
  W["Why build it"] --> H["How it works"] --> P["How you prove it"]
  P --> F["How it degrades and traces failures"]
```

## 3. Chapter map

| Chapter | Question | Main source |
|---|---|---|
| [00 Course map](00-course-map.html) | Explain an Agent project in 3 minutes | ByteDance Fanqie |
| [01 What is an Agent](01-what-is-agent.html) | Agent vs chatbot | ByteDance, Alibaba |
| [02 DSH and plugins](02-dsh-and-plugins.html) | Agent = Model + Harness; Host/Client | Harness |
| [03 First DSH plugin](03-first-dsh-plugin.html) | Installed but no effect | Harness, source audit |
| [04 Tool use and ReAct](04-tool-use-and-react.html) | Function calling, wrong tool/args | ByteDance, tool guide |
| [05 Game agent fixture](05-game-agent-fixture.html) | Test a nondeterministic Agent | ByteDance, Harness |
| [06 Context engineering](06-context-engineering.html) | Context corruption and budget | ByteDance, Alibaba |
| [07 Memory](07-memory.html) | Memory layers, conflicts, expiry | ByteDance, Alibaba |
| [08 Planning](08-planning.html) | Plan-and-Execute vs ReAct, DAG | ByteDance Fanqie |
| [09 Multi-agent](09-multi-agent.html) | Communication, failures, token budget | ByteDance |
| [10 RAG](10-rag-and-knowledge.html) | RAG evaluation, hybrid retrieval, rerank | Taotian, Alibaba |
| [11 Evaluation](11-evaluation-observability.html) | Agent metrics | Taotian, ByteDance |
| [12 Safety](12-safety-and-human-approval.html) | Abuse, leaks, prompt injection | Tool guide, ByteDance |
| [13 Plugin UI](13-plugin-ui.html) | UI plugin five gates | Harness, source audit |
| [14 Config lifecycle](14-plugin-config-lifecycle.html) | Config, HMR, cleanup | Harness, source audit |
| [15 Testing and release](15-plugin-testing-release.html) | Packaged behavior and rollback | Harness, source audit |
| [16 Game state and OCR](16-game-state-and-ocr.html) | Multisource fusion and OCR validation | Meituan, ByteDance |
| [17 Action DSL](17-skill-library-action-dsl.html) | Why not raw coordinates | Tool guide, Alibaba |
| [18 Offline replay](18-offline-replay-evaluation.html) | What replay proves | Taotian, ByteDance |
| [19 Capstone](19-capstone-safe-operation.html) | Real-time latency, safety, degradation | Taotian, Tencent |
| [20 Design patterns](20-agent-design-patterns.html) | Workflow vs Agent | Anthropic, ByteDance |
| [21 MCP](21-mcp-and-tool-protocols.html) | MCP vs function calling, tool governance | ByteDance, tool guide |

## 4. High-frequency follow-ups

- **Infinite loops**: step cap, state hash, repeated-action detection, human stop.
- **Context overflow**: summarize at 80%, converge at 90%, fail at 95%; do not wait for 100%.
- **Wrong tool**: clearer descriptions, routing, schema validation, allowlists, retry/degrade.
- **Hallucination**: RAG, structured output, tool verification, fact checks, allow “unknown.”
- **Multi-agent**: minimal task packet, global token budget, max depth, result schema, role permissions.
- **RAG**: Recall@K, faithfulness, hybrid retrieval, rerank, version/freshness.
- **Safety**: model never holds secrets; least privilege; human approval; audit; output redaction.
- **Release**: reproducible build, file/signature checks, new-session verification, restart, rollback.

## 5. How to use this page

1. Read the chapter and its figure first; then answer the question.
2. Write a 200-word spoken answer using conclusion → mechanism → project → trade-off.
3. Prepare one failure case: symptom, diagnosis, fix, regression guard.
4. If you have not built it, state assumptions and boundaries instead of inventing experience.

> Interviewers want to know whether you understand why the system is designed this way and how it fails, not whether you memorized definitions.
