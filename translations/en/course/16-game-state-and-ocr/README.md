# 16 Game State and OCR

## What this chapter answers

- Where does game-agent data come from, and which source is authoritative?
- What do LCU, Live Client API and screenshots/OCR each provide?
- What is the full OCR pipeline, and how is it validated?
- Which source wins when they conflict?
- Why must OCR output be validated before it is treated as fact?

## Core concepts

```mermaid
flowchart LR
  L[LCU] --> S[State]
  V[Live API] --> S
  W[Window capture] --> O[OCR]
  O --> S
  S --> A[Agent]
```

| Source | Strength | Limitation |
|---|---|---|
| LCU | Structured, authoritative | Limited in-match data |
| Live Client API | Real-time match data | Some fields missing in some modes |
| Screenshot/OCR | Sees panels and chat | Resolution, foreground and animation sensitive |

![Game state and OCR](../../../../assets/media/diagrams/chapters-en/16-game-state-and-ocr.gif)

*Figure: LCU, Live and OCR converge into candidates; only confirmation writes owned state, and unknown stays unknown.*

### A state-fusion trace

| Stage | What happens | Check |
|---|---|---|
| 1. Capture | LCU phase, Live `allgamedata`, screenshot | Same match and current frame? |
| 2. Structure | Parse fields, normalize names | Missing fields → explicit unknown |
| 3. OCR | Detect slots/text and recognize | Confidence available? |
| 4. Candidate | OCR writes `offered`, not `owned` | Multiple reads agree? |
| 5. Cross-check | LCU/Live/player confirmation | How is conflict resolved? |
| 6. State write | Source, time, confidence, matchId | Stale match rejected |
| 7. Agent | Trim into facts | Evidence chain traceable |

### State fields and sources

| Field | Source | Authority |
|---|---|---|
| Phase/session | LCU | High |
| Champion/items/health | Live API | High when present |
| Enemy roster | Live `allPlayers` | Medium (may omit enemies) |
| Augment offer/owned | Screenshot + OCR + confirmation | Medium → high with confirmation |
| Preferences | Memory/settings | Medium (hint only) |

Attach `source`, `updated_at` and `confidence`; never present a source-less field as fact.

### OCR pipeline

```text
find window → foreground/size check → capture/PrintWindow → preprocess
→ slot/text detection → recognize → normalize → vote
→ candidate/confirmation → write state
```

Any step can fail; degrade or mark unknown rather than returning a plausible wrong value.

### OCR validation matrix

Foreground/lost focus, resolution/DPI, animation/hover, lookalike/partial characters, confidence thresholds, and source conflicts. Use stable frames, slot constraints, dictionaries, multi-read agreement, `unknown` on conflict, and authority-based conflict resolution.

### Failure modes and metrics

Wrong window, resolution shift, `allPlayers` missing enemies, labels read as names, animation interference, stale frames. Track OCR accuracy/unknown rate, recognition latency, state freshness, capture fallback rate, conflict rate and wrong-write rate.

### When not to use OCR

Prefer structured APIs when available; use OCR to fill gaps (panels, offers, chat). Do not replace a stable API with OCR, and do not force recognition when foreground/resolution cannot be guaranteed.

## References

- [Riot Live Client Data API](https://developer.riotgames.com/docs/lol#game-client-api)
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (~78k stars)
- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) (~94k stars)
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685) (2026-11)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract) | ~78k | OCR baseline |
| [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | ~94k | Chinese OCR and detection |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | ~15 | LoL real-time vision tasks and scoring |

## How this project does it

`collector.mjs` polls LCU phase/session data, requests Live `allgamedata`, and invokes capture scripts. `capture-augments.ps1` finds the game window, captures with PrintWindow or screen fallback, runs OCR and emits `augment_offer`.

Game state should be cross-validated across sources. OCR is an observation, not the fact itself.

## Pitfalls

- The game window is not foreground, so the capture shows the desktop.
- Resolution is not 1920x1080, shifting OCR and click coordinates.
- `allPlayers` contains only the active player, leaving replay without enemy data.
- OCR treats labels or partial characters as card names.
- Panel animation or original-frame hover interferes with card selection.

## Research Extension: SeeAct and the grounding bottleneck

> Paper: **GPT-4V(ision) is a Generalist Web Agent, if Grounded** (ICML 2024, [arXiv:2401.01614](https://arxiv.org/abs/2401.01614)).

**Key finding**: with oracle grounding, GPT-4V completes 51.1% of live web tasks; automatic grounding remains the bottleneck, and combining HTML structure with visuals works best.

**Relation to this chapter**: OCR, slot constraints, and dictionary normalization are game-specific grounding; a wrong name corrupts every downstream step.

**Open question**: stable grounding of HUD elements under animations, icon changes, and OCR noise.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you fuse and validate OCR and multimodal evidence?

> Source: [Meituan multimodal Agent interview](https://github.com/yuyouyu32/llm-interview), [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md).

**Question**: OCR extracts three card names. Can you treat them as owned by the player?

**Answer skeleton**
1. **Conclusion**: OCR is an observation, not a fact. Keep structured LCU/Live data, screenshot candidates, and player confirmation separate, and cross-check sources.
2. **Mechanism**: use the chapter figure: LCU/Live/screenshot → merged state → OCR + dictionary normalization → candidate offer → confirmation/unknown. Missing terms or lookalike names are marked unknown, not guessed.
3. **Project**: `collector` reads LCU phase, Live `allgamedata`, and screenshots; `capture-augments` finds the window, falls back from PrintWindow to screen capture, and OCRs titles. Only a round change or player confirmation writes `ownedAugments`.
4. **Trade-offs**: full-screen VLMs generalize but are slow, expensive, and unstable; fixed slots plus a dictionary are fast and explainable but need maintenance when layouts change. The window must be foreground.

**Follow-up**: How do you reduce OCR errors?  
**Answer**: slot constraints, dictionary/lookalike normalization, agreement within a slot, null on conflict, and player confirmation; keep the evidence chain for replay.

**Follow-up 2: Which source wins when they conflict?**  
**Answer**: Structured, authoritative LCU/Live data wins; OCR is observation/candidate; player confirmation can raise confidence. If unresolved, mark `unknown` and record the conflict evidence instead of guessing.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Game state requires multi-source validation; OCR is observation, not ground truth.
