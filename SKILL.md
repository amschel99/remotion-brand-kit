---
name: remotion-brand-kit
description: Gather all branding and content inputs (colors, fonts, logo, tone, audience, language, headline/CTA/script, scene beats, video specs, music) and emit a structured brand-kit.json + brand-kit.ts that a Remotion project can import as composition props. Use this skill whenever the user wants to create, plan, or scaffold a marketing video with Remotion; set up brand assets for video generation; define video specs for a social platform (TikTok, Reels, Shorts, YouTube, LinkedIn); or organize headline/CTA/script/scenes for a short-form ad. Trigger even when the user does not explicitly say "brand kit" — phrases like "I am building a marketing video", "ad for our SaaS", "30-second TikTok for product launch", "scaffold a Remotion promo" all qualify.
---

# Remotion Brand Kit

## What this skill does

Marketing videos built with [Remotion](https://www.remotion.dev/) are React components that take props. Before writing a single composition, you need a clear, structured definition of the brand and the message. This skill walks the user through gathering that definition and emits files the Remotion project can consume directly:

- `brand-kit.json` — the data
- `brand-kit.ts` — typed default export, ready to `import { brandKit } from "./brand-kit"`
- `brand-kit.types.ts` — the `BrandKit` TypeScript type (written only if it does not already exist)

The goal is to make the upstream "what are we even making" step explicit and reusable, so the downstream Remotion components can be small, dumb, and prop-driven.

## When to use

Trigger on any of these intents:
- "Let's build a marketing video / ad / promo with Remotion"
- "Set up the brand for our [product] video"
- "Create a 30-second TikTok / Reel / Short for [product]"
- "Generate the video specs and assets for [campaign]"
- The user mentions Remotion and a product/campaign without an existing brand definition in scope
- The user asks to update an existing `brand-kit.json`

If the user is asking about Remotion topics that are downstream of branding (animations, transitions, rendering, deploying) and a `brand-kit.json` already exists in the working directory, this skill is not the right entry point — point them at their compositions instead.

## Output schema (at a glance)

Full definition is in `references/schema.md`. The shape is:

```ts
type BrandKit = {
  brand:      { name; tagline?; tone[]; audience; language };
  colors:     { primary; secondary; accent; background; foreground; muted?; extra? };
  typography: { heading; body; mono? };
  logo:       { light; dark; mark?; safeZone; minHeight } | null;
  video:      { platform; aspectRatio; width; height; fps; durationInSeconds };
  content:    { headline; subheadline?; cta; script?; scenes[] };
  audio:      { music?; sfx?; voiceover? };
  meta:       { createdAt; version };
};
```

## Workflow

### 1. Inventory what is already known

Read the conversation (and any existing `brand-kit.json` in the working directory) for things the user already gave you — a tagline, a hex code, a logo path, a script snippet. Do not re-ask for what you already have. Briefly list what you found before asking for new info, so the user can correct mistakes early.

### 2. Pick the platform first, then derive specs

The platform determines aspect ratio, dimensions, default duration, and safe-zone advice. Apply the preset from `references/platform-presets.md` and ask the user only to confirm or override. Picking platform first prevents a common failure mode where the user has written a 60-second script for a 15-second TikTok slot.

### 3. Gather missing info in batches

Group questions by topic so the user can answer a whole topic at once. Prefer the `AskUserQuestion` tool when it is available — it gives a clean UI and supports multi-select. Otherwise, ask in numbered lists in plain text. Each batch should be ≤4 questions.

Run the batches in this order, skipping any whose answers are already known:

1. **Brand identity** — name, tagline (optional), tone (1–3 of: confident, playful, authoritative, warm, edgy, professional, quirky — see `references/tone-guide.md`), primary audience, language/locale (BCP-47 like `en-US`, `pt-BR`)
2. **Visual identity** — colors (minimum: primary + background; secondary/accent are nice-to-have), heading font, body font, logo path or URL (light + dark variants if available)
3. **Message** — headline (the one line a viewer must remember), subheadline (optional), CTA text + URL
4. **Structure** — duration, number of scenes, scene beats. For ≤30s short-form the default arc is `hook → solution → CTA`; for 30–60s use `hook → problem → solution → proof → CTA`. Let the user pick the arc, then ask them to fill text for each beat.
5. **Audio** — music mood/source (optional), voiceover provider and language (optional)

### 4. Defaults — fill conservatively, surface explicitly

If the user doesn't specify, default to:

- Tone: `["confident", "professional"]`
- Language: `"en-US"`
- Heading + body font: `"Inter"`, weights `[400, 600, 800]`, source `"google"` (broadly available, free, and bundled in many Remotion examples)
- fps: `30`
- Logo `safeZone`: `0.1` (10% of logo's own height as padding)
- Logo `minHeight`: `64` px on a 1080-px-tall frame
- Scene split when user gives total duration and beats but no per-scene timing: distribute evenly, then reserve 3s for the hook and 3s for the CTA if applicable

**Do not default brand colors.** If the user has not given any, ask. Inventing hex codes for someone's brand is exactly the kind of "looks plausible, wildly wrong" mistake that wastes everyone's time.

Always echo the defaults you are about to apply before writing, so the user has a chance to override them.

### 5. Validate and emit

Run the validator:

```bash
python "C:/Users/ADMIN/.claude/skills/remotion-brand-kit/scripts/validate_brand_kit.py" ./brand-kit.json
```

It checks:
- Hex codes are valid (`#RRGGBB` or `#RGB`)
- Width/height are consistent with `aspectRatio`
- Scene durations sum to `video.durationInSeconds` (±0.1s tolerance)
- All required fields are populated
- `language` is a plausible BCP-47 tag

If validation fails, fix the issues and re-run. Do not hand a broken kit back to the user.

Write the files into the working directory (or a location the user specifies):

- `./brand-kit.json` — from `assets/brand-kit.template.json`, populated
- `./brand-kit.ts` — from `assets/brand-kit.template.ts`, populated
- `./brand-kit.types.ts` — copied from `assets/brand-kit.types.ts` only if missing

### 6. Show the consumption pattern

After writing, show a 5–10 line snippet demonstrating how a Remotion composition imports the kit. Do **not** write a full composition — this skill stops at the data layer. Example:

```tsx
import { brandKit } from "./brand-kit";
import { AbsoluteFill } from "remotion";

export const Hook = () => (
  <AbsoluteFill
    style={{
      backgroundColor: brandKit.colors.background,
      color: brandKit.colors.foreground,
      fontFamily: brandKit.typography.heading.family,
    }}
  >
    {brandKit.content.scenes[0].text}
  </AbsoluteFill>
);
```

Then point the user toward their next step: register the composition in `src/Root.tsx` with `width`, `height`, `fps`, and `durationInFrames` pulled from `brandKit.video`.

## Editing an existing brand kit

If `brand-kit.json` exists already, read it first. Treat the user's request as a diff against the current state — change only what they ask, preserve everything else. Re-run the validator after the edit. Re-emit both `.json` and `.ts` files so they stay in sync.

## Anti-patterns — things to avoid

- **Don't invent hex codes.** Colors are the one field where guessing is worse than asking.
- **Don't write Remotion compositions in this skill.** Output is data + types. Compositions are a separate step.
- **Don't generate a logo.** If the user has no logo, set `logo: null` and note it in the summary you show the user.
- **Don't ask all 30 fields at once.** Walk the batches in order and skip what is already known.
- **Don't drop the user's existing structure on a re-run.** When editing, default to merge, not replace.

## Reference files

Read these when the situation calls for them — they are not loaded into context up front.

- `references/schema.md` — full TypeScript + JSON Schema definition of `BrandKit`, with field-by-field notes on units and conventions
- `references/platform-presets.md` — per-platform dimensions, fps, duration ranges, and safe-zone notes
- `references/tone-guide.md` — short descriptions of each tone tag so the user can pick
- `assets/brand-kit.template.json` — empty JSON skeleton with placeholders
- `assets/brand-kit.template.ts` — typed TS skeleton
- `assets/brand-kit.types.ts` — the `BrandKit` type definition
- `scripts/validate_brand_kit.py` — schema validator
