# remotion-brand-kit

A [Claude Code](https://claude.com/claude-code) skill that gathers branding and content inputs for marketing videos and emits a typed brand kit that [Remotion](https://www.remotion.dev/) compositions can consume as props.

Stop hand-editing copy and re-tweaking colors in every composition. Define the brand once, drive the videos from data.

## What it captures

- **Brand** — name, tagline, tone (1–3 tags), audience, language/locale
- **Visual** — colors (primary/secondary/accent/background/foreground), typography (heading/body fonts, weights, source), logo (light/dark variants, safe zone)
- **Message** — headline, subheadline, CTA, full script, scene beats
- **Video specs** — platform preset (TikTok / Reels / Shorts / YouTube / LinkedIn / custom), aspect ratio, dimensions, fps, duration
- **Audio** — music source/mood/volume, SFX cues, voiceover provider/locale

## Install

Clone into your Claude skills directory:

```bash
git clone https://github.com/amschel99/remotion-brand-kit.git ~/.claude/skills/remotion-brand-kit
```

On Windows:

```powershell
git clone https://github.com/amschel99/remotion-brand-kit.git "$env:USERPROFILE\.claude\skills\remotion-brand-kit"
```

Claude Code picks it up automatically on the next session.

## Use

In Claude Code, just describe what you want:

- "Let's build a 15-second TikTok ad for my SaaS"
- "Scaffold the brand kit for our product launch video"
- "Set up a Remotion promo for [product]"

The skill walks you through five short batches of questions (brand → visual → message → structure → audio), applies sensible defaults, validates the result, and writes three files into your working directory:

```
brand-kit.json        ← the data
brand-kit.ts          ← typed default export
brand-kit.types.ts    ← BrandKit type (written if missing)
```

## Consuming in a Remotion composition

```tsx
import { brandKit, durationInFrames } from "./brand-kit";
import { AbsoluteFill, Sequence } from "remotion";

export const Promo = () => (
  <AbsoluteFill
    style={{
      backgroundColor: brandKit.colors.background,
      color: brandKit.colors.foreground,
      fontFamily: brandKit.typography.heading.family,
    }}
  >
    {brandKit.content.scenes.map((scene, i) => (
      <Sequence
        key={scene.id}
        from={/* sum prior scene frames */ 0}
        durationInFrames={Math.round(scene.durationInSeconds * brandKit.video.fps)}
      >
        <h1>{scene.text}</h1>
      </Sequence>
    ))}
  </AbsoluteFill>
);
```

Register the composition in `src/Root.tsx` using `brandKit.video.width`, `height`, `fps`, and `durationInFrames`.

## Validate manually

The skill validates automatically, but you can re-check any kit:

```bash
python ~/.claude/skills/remotion-brand-kit/scripts/validate_brand_kit.py ./brand-kit.json
```

Checks:

- Hex codes are valid (`#RGB` / `#RRGGBB`)
- `width`/`height` match `aspectRatio`
- Scene durations sum to `video.durationInSeconds` (±0.1s)
- All required fields populated
- `language` is plausible BCP-47

Exit code is `0` on success, `1` on any violation.

## Repo layout

```
remotion-brand-kit/
├── SKILL.md                       entry point: triggers + workflow
├── references/
│   ├── schema.md                  full BrandKit TS + field notes
│   ├── platform-presets.md        per-platform dims, fps, durations
│   └── tone-guide.md              tone tags + copy cues
├── assets/
│   ├── brand-kit.template.json    empty skeleton
│   ├── brand-kit.template.ts      typed default export
│   └── brand-kit.types.ts         BrandKit type
└── scripts/
    └── validate_brand_kit.py      schema + sanity validator
```

## License

MIT — see [LICENSE](LICENSE).
