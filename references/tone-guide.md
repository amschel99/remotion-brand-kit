# Tone guide

Each `brand.tone` tag is a directive for how the copy and motion should feel. Use this when the user is unsure which tags to pick, or when you need to translate a tone into concrete copy choices for scene text.

| Tag             | Feel                                                | Good for                              | Copy cues                                          |
|-----------------|-----------------------------------------------------|---------------------------------------|----------------------------------------------------|
| `confident`     | Direct, no hedging. Short sentences.                | B2B SaaS, devtools, fintech           | Imperative verbs, claims without "maybe" or "try". |
| `playful`       | Light, surprising, willing to be silly.             | Consumer apps, food, lifestyle        | Wordplay, exclamation, unexpected imagery.         |
| `authoritative` | Expert voice. Cites evidence. Calm pace.            | Healthcare, finance, enterprise       | Numbers, specifics, third-person framing.          |
| `warm`          | Human, kind, person-to-person.                      | Health, community, family, education  | "You", first names, sensory detail.                |
| `edgy`          | Provocative, willing to disagree with the category. | Challenger brands, agencies, fashion  | Contrasts, "everyone else does X — we don't".      |
| `professional` | Neutral, polished, low-quirk.                       | Default fallback when nothing else fits | Plain language, no slang, no jokes.              |
| `quirky`        | Specific personality, opinions, in-jokes.           | Indie products with strong founders   | Specific references, a recognizable voice.         |

## How to combine

Pick 1–3 tags. The first is dominant; later tags modify it. Example pairings:

- `["confident", "warm"]` — modern SaaS for non-technical buyers.
- `["playful", "edgy"]` — challenger brand to a stuffy incumbent.
- `["authoritative", "warm"]` — healthcare or financial advice that needs to feel human.
- `["professional"]` — when in doubt, or for compliance-heavy industries.

Avoid combining `playful` with `authoritative` — they fight each other and produce copy that reads as either smug or silly.

## Translating tone into copy

When you draft `content.headline`, `content.cta.text`, or `content.scenes[].text`, run the draft through the tone tags:

- **confident** — strip "really", "very", "just", "maybe", "I think". Cut sentences in half.
- **playful** — replace one noun with something concrete and unexpected. Use a verb that wouldn't normally go with that subject.
- **authoritative** — add one specific number or named source.
- **warm** — switch from third person to "you". Add one sensory detail.
- **edgy** — name the thing the category usually does, then negate it.
- **professional** — remove anything that would feel out of place in a quarterly report.
- **quirky** — replace one generic word with a specific reference the audience would recognize.
