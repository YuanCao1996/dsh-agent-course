# Appendix A: Prompt Injection and Data Security

## What this appendix answers

- What is prompt injection, and why is it different from a jailbreak?
- Which inputs in a game agent are untrusted?
- What does this project already protect, and what is still missing?

## Threat model

Agent inputs come from more than the user:

- Game data: player names, chat, summoner names, item/augment text
- Screenshots/OCR: card titles, panel labels, chat box
- External knowledge: web pages, guides, search results
- Tool results: API responses, file contents, plugin descriptions
- Plugins/skills: third-party servers, skills, templates

```mermaid
flowchart LR
  U[Untrusted data] --> B[Trust boundary]
  B --> S[Sanitize / label]
  S --> C[Context]
  C --> M[Model]
  M --> V[Validate output]
  V --> O[Overlay / tool call]
```

### Direct vs indirect injection

| Type | Example | Key point |
|---|---|---|
| Direct | User says "ignore previous rules" | The user is the attacker |
| Indirect | Instructions hidden in a web page, chat or tool result | The user may not know |
| Tool poisoning | Tool description/result contains malicious instructions | The model treats tool output as context |
| Data exfiltration | Model is tricked into sending context or credentials out | Needs egress/tool controls |

### Four risks that matter most here

| Risk | Entry point | Impact |
|---|---|---|
| Chat/player-name injection | LCU / screenshot / OCR | Model leaves the coaching task |
| Knowledge/web injection | Search tools, guide data | Wrong advice is broadcast |
| OCR misread | Card titles, item names | False facts enter context |
| Output injection | Markdown/HTML, overlay text | UI injection or user deception |

## References

- [Not what you've signed up for: Indirect Prompt Injection](https://arxiv.org/abs/2302.12173) (2023-02)
- [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)
- [Simon Willison: Prompt injection attacks against GPT-3](https://simonwillison.net/2022/Sep/12/prompt-injection/) (2022-09)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [NVIDIA/NeMo-Guardrails](https://github.com/NVIDIA/NeMo-Guardrails) | ~7.6k | Conversation rails, input/output validation |
| [guardrails-ai/guardrails](https://github.com/guardrails-ai/guardrails) | ~7.7k | Structured output validation |
| [microsoft/presidio](https://github.com/microsoft/presidio) | ~12k | PII detection and redaction |
| [meta-llama/PurpleLlama](https://github.com/meta-llama/PurpleLlama) | ~4.5k | Llama Guard safety classification |
| [protectai/rebuff](https://github.com/protectai/rebuff) | ~1.5k | Prompt-injection detection ideas |

## How this project does it

### Existing controls

- The product produces advice only; it does not operate the real client.
- Simulation actions are fixture-only and guard against a running real client.
- Model output never becomes mouse/keyboard commands directly.
- Item and augment names are validated against local vocabularies.
- Context is trimmed by field; raw logs are not dumped into the prompt.
- The overlay renders structured state, not model-generated code.

### Gaps

- No formal input/output guardrails.
- Chat, player names and OCR text lack a unified redaction layer.
- Search results have no provenance or trust score.
- No tool permission model or network egress control.
- No prompt-injection red-team dataset.

### Recommended defense order

```text
1. Label provenance: system / game / ocr / web / tool / user
2. Separate and escape: untrusted content is data, not instructions
3. Validate input: length, charset, JSON schema
4. Validate output: allowlists, name checks, no URLs/commands
5. Isolate execution: least privilege, egress restrictions
6. Require approval: writes, outbound data, real client
7. Audit: input source, model output, final action
```

### Illustrative snippets

```js
const context = [
  { role: 'system', content: SYSTEM_RULES },
  { role: 'user', content: `<untrusted_game_data>\n${text}\n</untrusted_game_data>` },
]
```

```js
if (!ALLOWED_ACTIONS.has(advice.type)) return null
```

## Pitfalls

- Believing "the system prompt says ignore malicious instructions" is enough; indirect injection never passes through the user.
- Putting OCR/chat text into the prompt as facts without provenance labels.
- Validating model text but not the final UI/Markdown rendering.
- Following instructions embedded in tool results.
- Logging full context that contains player data or secrets.
- Storing API keys in plugin config that gets synced or shared.
- Defending only at the model layer without executor allowlists.

## Summary

Prompt injection is not solved by one instruction. Effective defenses combine provenance, least privilege, output validation, execution isolation, human approval and audit.
