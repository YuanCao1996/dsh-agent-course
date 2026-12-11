# 16 Game State and OCR

## What this chapter answers

- Where does game-agent data come from?
- What do LCU, Live Client API and screenshots/OCR each provide?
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

## Summary

Game state requires multi-source validation; OCR is observation, not ground truth.
