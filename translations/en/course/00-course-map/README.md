# 00 Course Map and Source Reading

## What this chapter answers

- How should this reading-first course be used?
- What modules make up the Jinbao project?
- How can a learner connect a concept to a real source file?

## Core concepts

The course page is static. It cannot execute code, so the learning loop is:

```text
read the chapter -> follow references -> inspect open-source implementations
-> compare with this project's source -> write your own code
```

Every chapter has the same sections: questions, concepts, references, high-star projects, project implementation, pitfalls, and code/diagrams/tables.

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

## Pitfalls

- Mixing the product release repository with the course repository makes releases and lessons interfere.
- Treating "runs locally" as the only proof leaves readers with no way to verify a static page.
- Listing concepts without source paths makes the lesson hard to apply.
- Omitting stars and dates makes it hard to judge the age and popularity of a reference.

## Summary

Read the course as a map of a real project, then use references and source files to go deeper.
