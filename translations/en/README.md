# DSH Agent Course (English edition)

> A reading-first course for **agent development** and **DeepSeek Harness (DSH) plugins**.  
> For beginners, university students, game players and plugin developers.

[中文版](../../README.md) · [GitHub](https://github.com/YuanCao1996/dsh-agent-course) · [Online course](https://yuancao1996.github.io/dsh-agent-course/)

[![Course overview](../assets/media/course-intro.gif)](https://yuancao1996.github.io/dsh-agent-course/en/media.html)

> 24-second video/GIF overview: [Watch the overview](https://yuancao1996.github.io/dsh-agent-course/en/media.html)

## About this edition

This is the English edition of the Chinese course. It is a **reading course**:

- the GitHub Pages site explains concepts; it does not run code;
- there are no runnable examples, exercises or self-tests;
- every chapter includes references, high-star open-source projects, project implementation notes, pitfalls, and code/diagrams/tables;
- every chapter ends with an **interview question** and a **research extension** paper, connecting theory, project evidence, and open problems.

## Evaluation archive: how well does Jinbao actually see the game?

The “evaluation” chapters are not just theory: Jinbao publishes the **game-understanding benchmark** — datasets, labels, prompts, raw model outputs and scripts. You can inspect *where* models fail on real game frames instead of reading a single aggregate score.

- **Round 9 (latest)**: decision-judge calibration — 20 author-reviewed answers / 100 labels; 3 LLM judges baseline vs calibrated (majority accuracy 90→92%, but majority unsafe accuracy is still only 65% and inter-judge unsafe agreement drops 70→40%); plus a 20-frame LoL Summoner's Rift state addendum.
- **Latest valid by capability**: state 148 frames (R7 corrected; the duplicated frame from R6's 149 first version was removed) · augment 118 · HUD 20 · heroes 7 / 49 titles · equipment 5 · decision 10 scenarios + R9 calibration · LoL SR 20 frames.
- **328 case studies**: image, ground truth, 10 models × 2 passes, judge votes; filter by task, sort by difficulty, open any case. The [R7 corrected 148-frame state explorer](https://yuancao1996.github.io/dsh-game-jinbao/case-study/#state) has been rebuilt.
- **Boundaries**: not a single leaderboard; R8 decision is uncalibrated; R9 author labels are from one AI annotator, in-sample, 4 scenarios — **not independent human gold**; pure LoL SR jungle is 0.

[All-rounds overview](https://yuancao1996.github.io/dsh-game-jinbao/) · [Case Study hub (328 cases)](https://yuancao1996.github.io/dsh-game-jinbao/case-study/) · [R9 dashboard](https://yuancao1996.github.io/dsh-game-jinbao/benchmarks/round9-decision-calibration-2026-12-26/site/index.html) · [R9 report](https://github.com/YuanCao1996/dsh-game-jinbao/blob/main/docs/benchmarks/round9-decision-calibration-2026-12-26/REPORT.md)

## Chapters

| Chapter | Topic |
|---|---|
| [00](course/00-course-map/README.md) | Course map and source reading |
| [01](course/01-what-is-agent/README.md) | What is an agent |
| [02](course/02-dsh-and-plugins/README.md) | DSH and the plugin model |
| [03](course/03-first-dsh-plugin/README.md) | Your first DSH plugin |
| [04](course/04-tool-use-and-react/README.md) | Tool use and ReAct |
| [05](course/05-game-agent-fixture/README.md) | Game agent fixture |
| [06](course/06-context-engineering/README.md) | Context engineering |
| [07](course/07-memory/README.md) | Memory |
| [08](course/08-planning/README.md) | Planning and decomposition |
| [09](course/09-multi-agent/README.md) | Multi-agent collaboration |
| [10](course/10-rag-and-knowledge/README.md) | RAG and knowledge |
| [11](course/11-evaluation-observability/README.md) | Evaluation and observability |
| [12](course/12-safety-and-human-approval/README.md) | Safety and human approval |
| [13](course/13-plugin-ui/README.md) | Plugin UI |
| [14](course/14-plugin-config-lifecycle/README.md) | Plugin config and lifecycle |
| [15](course/15-plugin-testing-release/README.md) | Plugin testing and release |
| [16](course/16-game-state-and-ocr/README.md) | Game state and OCR |
| [17](course/17-skill-library-action-dsl/README.md) | Skill library and Action DSL |
| [18](course/18-offline-replay-evaluation/README.md) | Offline replay and evaluation |
| [19](course/19-capstone-safe-operation/README.md) | Capstone: safe operation |
| [20](course/20-agent-design-patterns/README.md) | Agent design patterns |
| [21](course/21-mcp-and-tool-protocols/README.md) | MCP and tool protocols |

## Appendices

- [Prompt injection and data security](appendices/prompt-injection-security.md)
- [Lumine 2 case study](appendices/lumine2-case-study.md)
- [DSH source audit](appendices/dsh-source-audit.md)
- [Interview questions](appendices/interview-questions.md)
- [Research frontier](appendices/research-frontier.md)

## Indexing and citation

- [Sitemap](https://yuancao1996.github.io/dsh-agent-course/sitemap.xml)
- [robots.txt](https://yuancao1996.github.io/dsh-agent-course/robots.txt)
- [llms.txt](https://yuancao1996.github.io/dsh-agent-course/llms.txt): course index for AI agents
- [llms-full.txt](https://yuancao1996.github.io/dsh-agent-course/llms-full.txt): machine-readable chapter list
- [CITATION.cff](https://github.com/YuanCao1996/dsh-agent-course/blob/main/CITATION.cff)

## If this course helps you

If it saves you one pitfall, please consider starring the repository. Issues with chapter requests are welcome.

- [GitHub repository](https://github.com/YuanCao1996/dsh-agent-course)
- [v1.0.0 release](https://github.com/YuanCao1996/dsh-agent-course/releases/tag/v1.0.0)
- [Online course](https://yuancao1996.github.io/dsh-agent-course/en/)

## Project

The "project" in this course is Jinbao, an open-source game agent:

https://github.com/YuanCao1996/dsh-game-jinbao

It is a standalone desktop application, not a DSH plugin bundle. The course keeps the DSH plugin mechanism and Jinbao's application architecture separate.

## License

MIT
