# Research Frontier: A 22-Chapter Paper Map

> For students preparing for research or PhD study: each chapter has one recent paper, with the problem, key finding, relation to the chapter, and a possible follow-up.  
> Selection: top venues/arXiv 2023–2026, relevant to the chapter, preferably with code and reproducible experiments. Every card links to arXiv/DOI.

## 1. How to read an Agent paper

```mermaid
flowchart LR
  A["Problem and hypothesis"] --> B["Environment and action space"]
  B --> C["Method and baselines"]
  C --> D["Metrics and failure analysis"]
  D --> E["Limitations and reproducibility"]
```

Look for four things beyond the SOTA number:

1. **Task definition**: observations, action space, episode termination;
2. **Environment and data**: real, simulated, or synthetic; leakage;
3. **Metrics**: success, pass@k, pass^k, cost, latency — what each answers;
4. **Failure analysis**: what the authors admit, and what engineering can mitigate.

## 2. The 22-chapter map

| Ch. | Paper | Year / venue | Key conclusion |
|---|---|---|---|
| 00 | [A Survey on Large Language Model-Based Game Agents](https://arxiv.org/abs/2404.02039) | arXiv 2024 | Game agents still lack unified environments and benchmarks |
| 01 | [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) | ICLR 2023 | Interleaved reasoning and action is more stable |
| 02 | [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793) | NeurIPS 2024 | ACI design strongly affects agent performance |
| 03 | [ToolLLM: Facilitating LLMs to Master 16000+ Real-world APIs](https://arxiv.org/abs/2307.16789) | ICLR 2024 | Large API sets need retrieval, search, and orchestration |
| 04 | [Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761) | NeurIPS 2023 | Models can learn when to call and what arguments to pass |
| 05 | [Cradle: Empowering Foundation Agents Towards General Computer Control](https://arxiv.org/abs/2403.03186) | arXiv 2024 | Screenshot-to-keyboard/mouse is a unified interface |
| 06 | [A Survey of Context Engineering for Large Language Models](https://arxiv.org/abs/2507.13334) | arXiv 2025 | Context is a system of retrieval, memory, tools, and state |
| 07 | [A-MEM: Agentic Memory for LLM Agents](https://arxiv.org/abs/2502.12110) | NeurIPS 2025 | Memory should be dynamically organized and evolved |
| 08 | [An LLM Compiler for Parallel Function Calling](https://arxiv.org/abs/2312.04511) | ICML 2024 | Plan a DAG, then execute functions in parallel |
| 09 | [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) | NeurIPS 2025 D&B | Failures often come from system design, not model weakness |
| 10 | [Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](https://arxiv.org/abs/2310.11511) | ICLR 2024 | On-demand retrieval + reflection tokens improve factuality |
| 11 | [τ-bench: A Benchmark for Tool-Agent-User Interaction](https://arxiv.org/abs/2406.12045) | arXiv 2024 | pass^k measures reliability over repeated trials |
| 12 | [AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses](https://arxiv.org/abs/2406.13352) | NeurIPS 2024 | Untrusted tool outputs can hijack agents |
| 13 | [OSWorld: Benchmarking Multimodal Agents in Real Computer Environments](https://arxiv.org/abs/2404.07972) | NeurIPS 2024 | GUI grounding and operational knowledge are bottlenecks |
| 14 | [AgentOps: Enabling Observability of LLM Agents](https://arxiv.org/abs/2411.05285) | arXiv 2024 | The lifecycle needs traceable artifacts |
| 15 | [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770) | ICLR 2024 | Real repositories need execution-based evaluation |
| 16 | [GPT-4V(ision) is a Generalist Web Agent, if Grounded](https://arxiv.org/abs/2401.01614) | ICML 2024 | Planning is not the bottleneck; grounding is |
| 17 | [Voyager: An Open-Ended Embodied Agent with LLMs](https://arxiv.org/abs/2305.16291) | TMLR 2024 | Skill library + curriculum support long-horizon exploration |
| 18 | [LOLPlay: Benchmarking Real-Time Visual Agents in League of Legends](https://arxiv.org/abs/2611.03685) | arXiv 2026 | Real-time games need timing and subgoal evaluation |
| 19 | [Lumine 2: An Open Generalist Agent for Completing Full-Length AAA Games](https://arxiv.org/abs/2612.02332) | arXiv 2026 | Recent frames + multi-minute episodes support long-horizon play |
| 20 | [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) | NeurIPS 2023 | Language reflection and episodic memory replace weight updates |
| 21 | [MCPXKIT: The Unified Toolkit for Analyzing MCP Security](https://arxiv.org/abs/2508.12538) | TDSC 2026 | Tool descriptions and outputs are a new attack surface |

## 3. Six close reads

### 1. MAST: why multi-agent systems fail

![MAST failure taxonomy](../../../assets/papers/en/mast-taxonomy.svg)

> Redrawn from the conclusions of [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) (Figure 1); the paper analyzes 1,642 traces and proposes 14 modes in 3 categories.

- **System design**: roles, workflow, stopping conditions;
- **Inter-agent misalignment**: withheld information, ignored input, task derailment;
- **Task verification**: premature stop, incomplete/incorrect verification.
- Many failures cannot be fixed by a stronger model; adding a “verifier agent” is not automatically enough.

**Research idea**: turn the taxonomy into a runtime detector; compare “add a reviewer” with “change the communication protocol”; apply MAST to game agents.

### 2. AgentDojo: tool outputs are untrusted

![AgentDojo attack surface](../../../assets/papers/en/agentdojo-attack.svg)

> Redrawn from the task/attack setup of [AgentDojo](https://arxiv.org/abs/2406.13352); 97 tasks and 629 security cases.

- User task → Agent calls tools → web/email/file outputs may contain injected instructions;
- Attacks are not uniformly effective, and defenses are far from solved;
- Security properties must be evaluated separately.

**Research idea**: inject instructions into game OCR/web results; compare data/instruction separation, least privilege, and human approval.

### 3. τ-bench: pass^k for consistency

![τ-bench evaluation flow](../../../assets/papers/en/tau-bench-flow.svg)

> Redrawn from [τ-bench](https://arxiv.org/abs/2406.12045); GPT-4o is below 50% task success, and retail pass^8 is below 25%.

- LLM-simulated users interact with an agent and domain APIs; final database state is compared with the goal;
- Single success is not enough; `pass^k` measures reliability over repeated trials;
- Real tasks also require following domain rules.

**Research idea**: use pass^k for advice consistency in game agents; compare temperature/retry policies.

### 4. A-MEM: memory as an evolving network

![A-MEM memory network](../../../assets/papers/en/a-mem-network.svg)

> Redrawn from [A-MEM](https://arxiv.org/abs/2502.12110); experiments cover six foundation models.

- New memories become structured notes with keywords, tags, and context;
- Notes link to historical memories, and new memories can update old ones;
- Memory is not “store then top-k”; it is organized, linked, and traceable.

**Research idea**: add version/confidence/source to match memory; compare graph memory with snapshot memory; study contamination and correction.

### 5. Self-RAG: retrieve on demand and self-critique

![Self-RAG reflection loop](../../../assets/papers/en/self-rag-loop.svg)

> Redrawn from [Self-RAG](https://arxiv.org/abs/2310.11511).

- The model decides whether retrieval is needed;
- Reflection tokens evaluate evidence relevance, support, and usefulness;
- Inference can control retrieval frequency and citation behavior.

**Research idea**: learn when game knowledge or screenshots are worth fetching; include freshness in reflection; distill reflection tokens into small models.

### 6. Lumine 2: two-timescale memory

![Lumine 2 two-timescale memory](../../../assets/papers/en/lumine2-memory.svg)

> Redrawn from [Lumine 2](https://arxiv.org/abs/2612.02332).

- 24 seconds of recent frames preserve action continuity;
- Multi-minute reasoning episodes preserve long-horizon goals;
- Raw pixels to keyboard/mouse actions supports long AAA play.

**Research idea**: combine advice validity with two-timescale memory; compress and retrieve episodes; compare longer history with better retrieval under real-time constraints.

## 4. Research directions

1. **Failure taxonomy**: extend MAST to real-time game/desktop agents and detect failures at runtime.
2. **Reliability metrics**: move from pass@1 to pass^k, expiry rate, and effective-advice rate.
3. **Memory evolution**: apply A-MEM-style linking to match snapshots; study contamination and correction.
4. **Security evaluation**: migrate AgentDojo attacks to OCR, web, and tool outputs.
5. **Real-time reasoning**: study whether longer thinking helps; LOLPlay provides a counterexample.
6. **Reproducibility**: fix fixtures, release trajectories, and report failures, not only best numbers.

## 5. Citation and copyright

- Findings are taken from paper abstracts/main text; links point to arXiv or DOI.
- The figures on this page are **redrawn diagrams based on the papers' ideas**, not copies of the original figures. Copyright remains with the original authors.
- When citing an idea, cite the original paper as well as this course.
