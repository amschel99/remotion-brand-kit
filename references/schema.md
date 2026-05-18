# BrandKit schema

The full shape of the object emitted by the `remotion-brand-kit` skill. This is the contract the Remotion composition consumes — keep field names stable; downstream code depends on them.

## TypeScript definition

```ts
export type ToneTag =
  | "confident"
  | "playful"
  | "authoritative"
  | "warm"
  | "edgy"
  | "professional"
  | "quirky";

export type Platform =
  | "tiktok"
  | "instagram-reels"
  | "instagram-feed"
  | "youtube-shorts"
  | "youtube"
  | "linkedin"
  | "twitter"
  | "custom";

export type AspectRatio = "9:16" | "16:9" | "1:1" | "4:5" | "4:3";

export type FontSource = "google" | "local" | "url" | "system";

export type FontDef = {
  family: string;               // e.g. "Inter"
  weights: number[];            // e.g. [400, 600, 800]
  fallback: string;             // CSS fallback stack, e.g. "system-ui, sans-serif"
  source: FontSource;           // where the font comes from
  url?: string;                 // required when source is "url" or "local"
};

export type SceneRole =
  | "hook"
  | "problem"
  | "solution"
  | "proof"
  | "cta"
  | "custom";

export type Scene = {
  id: string;                   // stable identifier, e.g. "hook" or "scene-1"
  role: SceneRole;
  durationInSeconds: number;    // must sum with siblings to video.durationInSeconds
  text: string;                 // on-screen text
  voiceover?: string;           // VO line for this scene (optional)
  bRoll?: string[];             // asset references (path or URL)
  notes?: string;               // creative notes — not rendered
};

export type BrandKit = {
  brand: {
    name: string;
    tagline?: string;
    tone: ToneTag[];            // 1–3 tags
    audience: {
      primary: string;          // free text, e.g. "indie hackers shipping their first SaaS"
      segments?: string[];      // optional sub-segments
    };
    language: string;           // BCP-47, e.g. "en-US"
  };

  colors: {
    primary: string;            // #RRGGBB or #RGB
    secondary: string;
    accent: string;
    background: string;
    foreground: string;         // text color on background
    muted?: string;             // secondary text / dividers
    extra?: Record<string, string>;
  };

  typography: {
    heading: FontDef;
    body: FontDef;
    mono?: FontDef;
  };

  logo: {
    light: string;              // path or URL — used on dark backgrounds
    dark: string;               // used on light backgrounds
    mark?: string;              // icon-only variant (for small placements)
    safeZone: number;           // ratio of logo height, e.g. 0.1 = 10% padding
    minHeight: number;          // minimum render height in px
  } | null;                     // null is valid if the brand has no logo yet

  video: {
    platform: Platform;
    aspectRatio: AspectRatio;
    width: number;              // px
    height: number;             // px
    fps: number;                // typically 30 or 60
    durationInSeconds: number;
  };

  content: {
    headline: string;
    subheadline?: string;
    cta: {
      text: string;
      url?: string;
    };
    script?: string;            // full voiceover script, if produced as one block
    scenes: Scene[];
  };

  audio: {
    music?: {
      source: "url" | "local" | "none";
      path?: string;            // required unless source is "none"
      mood?: string;            // free text, e.g. "upbeat lo-fi"
      bpm?: number;
      volume?: number;          // 0..1, default 0.6
    };
    sfx?: Array<{
      event: string;            // e.g. "scene-transition", "cta-pop"
      path: string;
    }>;
    voiceover?: {
      provider?: "elevenlabs" | "openai" | "manual";
      voiceId?: string;
      locale?: string;          // BCP-47, often same as brand.language
    };
  };

  meta: {
    createdAt: string;          // ISO 8601
    version: string;            // semver of this brand-kit document
  };
};
```

## Field-by-field notes

- **`brand.tone`** — keep to 1–3 tags. More than that produces incoherent copy choices downstream.
- **`brand.audience.primary`** — free-text, but write it as a *person*, not a demographic ("indie hackers shipping their first SaaS" beats "25–34, technical").
- **`colors.foreground`** — should have AA contrast against `colors.background`. Validator warns but does not fail.
- **`typography.*.weights`** — list every weight any composition might use, so the loader can request them all up front.
- **`logo.safeZone`** — fraction of the logo's own height to reserve as padding around it. `0.1` means "keep 10% of the logo height clear on every side."
- **`video.width` / `video.height`** — must match `aspectRatio`. Use `references/platform-presets.md` for canonical values.
- **`content.scenes[].durationInSeconds`** — must sum to `video.durationInSeconds` within ±0.1s. The validator enforces this.
- **`content.scenes[].id`** — stable, lowercase, kebab-case. Compositions key off this.
- **`audio.music.volume`** — `0..1`, applied as a multiplier in Remotion's `<Audio volume>` prop.
- **`meta.version`** — semver. Bump minor when adding scenes, patch when tweaking copy, major when changing video specs.

## JSON Schema (compact)

A machine-readable JSON Schema is not bundled — the Python validator in `scripts/validate_brand_kit.py` implements the same constraints. If a project needs a `.schema.json` for tooling (e.g. VS Code IntelliSense on the JSON file), generate one from the TS types using a tool like `ts-json-schema-generator`; this skill does not maintain a separate copy to avoid drift.
