# Platform presets

Canonical dimensions, fps, and duration ranges for the platforms most marketing videos target. Use these as defaults when the user picks a platform; let them override if they have a reason.

## Vertical short-form (9:16)

| Platform           | Width × Height | fps | Typical duration | Notes |
|--------------------|----------------|-----|-------------------|-------|
| TikTok             | 1080 × 1920    | 30  | 9–60s, sweet spot 15–30s | Subtitle safe zone: keep critical text in the middle 60% vertically (top/bottom get covered by UI). |
| Instagram Reels    | 1080 × 1920    | 30  | 15–90s            | Same UI safe-zone caveat as TikTok. |
| YouTube Shorts     | 1080 × 1920    | 30  | up to 60s         | Subscribe button overlays lower-right — avoid putting CTAs there. |

Safe-zone rule of thumb for 9:16: keep headlines/CTAs within the central 1080 × 1350 region; treat the top 220px and bottom 350px as "may be covered by platform UI."

## Square (1:1)

| Platform           | Width × Height | fps | Typical duration |
|--------------------|----------------|-----|-------------------|
| Instagram Feed     | 1080 × 1080    | 30  | 3–60s |
| LinkedIn (square)  | 1080 × 1080    | 30  | 30s–2min |
| Twitter / X        | 1080 × 1080    | 30  | up to 2:20 |

## Portrait 4:5

| Platform           | Width × Height | fps | Typical duration |
|--------------------|----------------|-----|-------------------|
| Instagram Feed     | 1080 × 1350    | 30  | 3–60s |
| Facebook Feed      | 1080 × 1350    | 30  | 3–60s |

4:5 wins more vertical real estate than 1:1 in mobile feeds — prefer it over 1:1 for IG/FB feed ads unless the user specifies square.

## Landscape (16:9)

| Platform           | Width × Height | fps | Typical duration |
|--------------------|----------------|-----|-------------------|
| YouTube (long)     | 1920 × 1080    | 30 or 60 | User-defined |
| LinkedIn (landscape) | 1920 × 1080  | 30  | 30s–10min |
| Embedded web hero  | 1920 × 1080    | 30  | 10–30s loop |

For 4K-quality renders, scale to 3840 × 2160 and keep fps at 30 or 60.

## Picking fps

- **30 fps** — default for all platforms. Smaller files, faster renders.
- **60 fps** — only when motion is the main subject (gameplay, product motion shots, sports). Doubles render time and file size.
- **24 fps** — cinematic look. Use only when explicitly requested; some platforms re-encode and introduce judder.

## Picking duration

Defaults when the user names a platform but not a duration:

- TikTok / Reels / Shorts → 15s
- Instagram Feed → 15s
- LinkedIn → 30s
- YouTube long-form → ask, do not guess
- Web hero / loop → 10s

## Custom platforms

If the user names a platform not on this list (e.g. "we need a video for our trade-show kiosk"), set `platform: "custom"` and ask for width, height, fps, and duration explicitly.
