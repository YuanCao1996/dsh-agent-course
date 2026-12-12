# 00 Course Map and Source Reading

## What this chapter answers

- How should this reading-first course be used?
- Which reading path fits job hunting, research, or engineering?
- What modules make up the Jinbao project?
- How can a learner connect a concept to a real source file, and know when they understand it?

## Core concepts

The course page is static. It cannot execute code, so the learning loop is:

```text
read the chapter -> follow references -> inspect open-source implementations
-> compare with this project's source -> write your own code
```

Every chapter has the same sections: questions, concepts, references, high-star projects, project implementation, pitfalls, research extension, interview question and summary.

The research extension and interview question are not decoration: one trains paper reading and finding open problems, the other trains turning engineering decisions into a defensible answer.

### Three reading paths

| Path | For | Focus chapters | Output |
|---|---|---|---|
| Job/interview | Interview prep or portfolio | 01–15, 20–21 | A 3-minute project pitch plus one answer per chapter |
| Research | Finding a topic/reading papers | 00, 06–11, 18–21 + research frontier | Paper map and one researchable question |
| Engineering | Shipping an agent/plugin | 02–05, 12–17 | Architecture, test/release/safety checklists |

You do not need to read all 22 chapters in order. Pick a path and fill gaps; chapters are readable independently.

### Suggested pace

30–45 minutes for a careful chapter, 60 minutes with a paper abstract, 60–90 minutes with source comparison, or 2–3 weeks for a full pass at 1–2 chapters per day. These are references, not promises.

![Course map](../../../../assets/media/diagrams/chapters-en/00-course-map.gif)

*Figure: Course path from concepts and evidence to simulation and acceptance; every chapter follows the same structure.*

## References

- [Agent AI: Surveying the Horizons of Multimodal Interaction](https://arxiv.org/abs/2401.03568) (2024-01)
- [A Survey on LLM-based Autonomous Agents](https://arxiv.org/abs/2308.11432) (2023-08)
- [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) (~82k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners) | ~125k | Numbered lessons and a repeatable chapter template |
| [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | ~82k | Tooling, planning, multi-agent and production topics |
| [NirDiamant/GenAI_Agents](https://github.com/NirDiamant/GenAI_Agents) | ~25k | A searchable tutorial index |
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | ~28k | Engineering principles as a separate track |

## How this project does it

Jinbao is a standalone desktop application, not a DSH plugin bundle. Its main modules are:

| Path | Responsibility |
|---|---|
| `tools/cloud-desktop/main.mjs` | Desktop process entry: collector, coach, overlay and server |
| `tools/cloud-desktop/auto-coach.mjs` | Triggering and publishing automatic coaching |
| `tools/cloud-desktop/cloud-agent.mjs` | Building cloud-agent context |
| `tools/lol-companion/collector.mjs` | LCU / Live data collection |
| `tools/dsh-coach-server/lib/game-memory.js` | Match memory snapshots |
| `tools/dsh-coach-server/lib/lol-coaching-plan.js` | Stage tasks and prompts |
| `tools/dsh-onboarding/overlay-state.mjs` | View projection for the overlay |

A useful reading order is `main.mjs -> collector.mjs -> game-memory.js -> lol-coaching-plan.js -> cloud-agent.mjs -> auto-coach.mjs -> overlay-state.mjs`.

### Four-step source reading

1. **Assembly**: which modules `main.mjs` creates and in what order;
2. **Contracts**: what structures cross module boundaries (facts/state/action), and who validates them;
3. **Failure paths**: timeout, empty data, stale state, duplicate triggers;
4. **Tests/replay**: what is asserted, and what still needs human judgment.

Do not start with the largest file. Read entry → data flow → failure paths, then dive into implementation.

### What “understood” means

If you can answer four questions, you understood the chapter: what problem does it solve, what is the key mechanism/boundary, where is it implemented in this project, and how does it fail/degrade? Repeating terms without drawing the data flow or naming a failure path is not understanding.

## Pitfalls

- Mixing the product release repository with the course repository makes releases and lessons interfere.
- Treating "runs locally" as the only proof leaves readers with no way to verify a static page.
- Listing concepts without source paths makes the lesson hard to apply.
- Omitting stars and dates makes it hard to judge the age and popularity of a reference.

### Course boundaries

Reading only: no runnable examples, exercises or self-tests. Game-agent chapters use fixture/fake APIs, never a real client. Interview questions come from public reports, not an official bank; research links point to original papers. Code snippets illustrate boundaries, not a runnable setup.

## Research Extension: A map of game-agent research

> Paper: **A Survey on Large Language Model-Based Game Agents** ([arXiv:2404.02039](https://arxiv.org/abs/2404.02039)).

**Key finding**: the survey organizes game agents by environment, observation/action, memory, planning, and evaluation, and highlights the lack of unified, reproducible benchmarks.

**Relation to this chapter**: the course map follows the same layers: concept → host → evidence → simulation → acceptance. A research project can start from the missing evaluation protocol.

**Open question**: design a cross-game protocol that records success, subgoals, latency, and failure types together.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you explain an Agent project in three minutes?

> Source: [ByteDance Fanqie Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md); interviewers keep asking why → how → how do you prove it.

**Question**: Describe an Agent project: the problem, the design, and the evidence that it works.

**Answer skeleton**
1. **Conclusion**: one sentence on who has what constraint and what the system does for them.
2. **Mechanism**: draw only the main path. Use the chapter map: concept → host → evidence → simulation → acceptance.
3. **Project**: Jinbao is a local-first game coach: collector reads LCU/Live/screens → game-memory stores match facts → stage planner builds context → Agent writes advice → overlay renders it. The real client is read-only; actions are limited to a fixture.
4. **Trade-offs and failures**: real-time windows conflict with model latency, so a scheduler chooses fast/deep/drop; advice expires; the system must say which claims it cannot prove.

**Follow-up**: What was the hardest part?  
**Answer**: Not generating a sentence, but keeping evidence fresh, making advice invalidatable, and reproducing failures. Separate the data path from the acceptance path.

**Follow-up 2: How do you read an unfamiliar Agent repository?**  
**Answer**: Read the entry assembly, then module contracts, then failure paths, then tests/replay. Do not start by reading the largest file line by line.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Read the course as a map of a real project, then use references and source files to go deeper.
