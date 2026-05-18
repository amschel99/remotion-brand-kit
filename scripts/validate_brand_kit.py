#!/usr/bin/env python3
"""
Validate a brand-kit.json against the BrandKit schema.

Usage:
    python validate_brand_kit.py path/to/brand-kit.json

Exits 0 on success, 1 on any validation error. Prints a list of issues to stderr.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
BCP47_RE = re.compile(r"^[a-z]{2,3}(-[A-Z]{2})?(-[a-zA-Z0-9]+)?$")

VALID_TONES = {
    "confident", "playful", "authoritative", "warm",
    "edgy", "professional", "quirky",
}
VALID_PLATFORMS = {
    "tiktok", "instagram-reels", "instagram-feed",
    "youtube-shorts", "youtube", "linkedin", "twitter", "custom",
}
VALID_ASPECT_RATIOS = {"9:16", "16:9", "1:1", "4:5", "4:3"}
VALID_SCENE_ROLES = {"hook", "problem", "solution", "proof", "cta", "custom"}
VALID_FONT_SOURCES = {"google", "local", "url", "system"}


def fail(issues: list[str], msg: str) -> None:
    issues.append(msg)


def require(obj: Any, key: str, path: str, issues: list[str]) -> bool:
    if not isinstance(obj, dict) or key not in obj:
        fail(issues, f"{path}.{key} is required")
        return False
    return True


def validate_color(value: Any, path: str, issues: list[str]) -> None:
    if not isinstance(value, str) or not HEX_RE.match(value):
        fail(issues, f"{path} must be a hex color like #RRGGBB (got {value!r})")


def aspect_ratio_matches(width: int, height: int, ratio: str) -> bool:
    if ":" not in ratio:
        return False
    w_str, h_str = ratio.split(":", 1)
    try:
        rw, rh = int(w_str), int(h_str)
    except ValueError:
        return False
    if rw == 0 or rh == 0:
        return False
    return abs((width / height) - (rw / rh)) < 0.02


def validate_font(font: Any, path: str, issues: list[str]) -> None:
    if not isinstance(font, dict):
        fail(issues, f"{path} must be an object")
        return
    for key in ("family", "weights", "fallback", "source"):
        require(font, key, path, issues)
    if isinstance(font.get("weights"), list):
        for i, w in enumerate(font["weights"]):
            if not isinstance(w, int):
                fail(issues, f"{path}.weights[{i}] must be an integer")
    if font.get("source") not in VALID_FONT_SOURCES:
        fail(issues, f"{path}.source must be one of {sorted(VALID_FONT_SOURCES)}")
    if font.get("source") in ("url", "local") and not font.get("url"):
        fail(issues, f"{path}.url is required when source is 'url' or 'local'")


def validate(kit: dict) -> list[str]:
    issues: list[str] = []

    # brand
    if require(kit, "brand", "$", issues):
        brand = kit["brand"]
        require(brand, "name", "$.brand", issues)
        if not brand.get("name"):
            fail(issues, "$.brand.name must be non-empty")
        tone = brand.get("tone")
        if not isinstance(tone, list) or not (1 <= len(tone) <= 3):
            fail(issues, "$.brand.tone must be a list of 1–3 tags")
        else:
            for i, t in enumerate(tone):
                if t not in VALID_TONES:
                    fail(issues, f"$.brand.tone[{i}] = {t!r} is not a valid tone")
        if require(brand, "audience", "$.brand", issues):
            require(brand["audience"], "primary", "$.brand.audience", issues)
            if not brand["audience"].get("primary"):
                fail(issues, "$.brand.audience.primary must be non-empty")
        lang = brand.get("language")
        if not isinstance(lang, str) or not BCP47_RE.match(lang):
            fail(issues, f"$.brand.language must be BCP-47 (got {lang!r})")

    # colors
    if require(kit, "colors", "$", issues):
        colors = kit["colors"]
        for k in ("primary", "secondary", "accent", "background", "foreground"):
            if k not in colors:
                fail(issues, f"$.colors.{k} is required")
            else:
                validate_color(colors[k], f"$.colors.{k}", issues)
        if "muted" in colors and colors["muted"]:
            validate_color(colors["muted"], "$.colors.muted", issues)

    # typography
    if require(kit, "typography", "$", issues):
        typ = kit["typography"]
        if "heading" in typ:
            validate_font(typ["heading"], "$.typography.heading", issues)
        else:
            fail(issues, "$.typography.heading is required")
        if "body" in typ:
            validate_font(typ["body"], "$.typography.body", issues)
        else:
            fail(issues, "$.typography.body is required")
        if "mono" in typ and typ["mono"]:
            validate_font(typ["mono"], "$.typography.mono", issues)

    # logo
    if "logo" not in kit:
        fail(issues, "$.logo is required (use null if no logo)")
    elif kit["logo"] is not None:
        logo = kit["logo"]
        for k in ("light", "dark", "safeZone", "minHeight"):
            require(logo, k, "$.logo", issues)
        if isinstance(logo.get("safeZone"), (int, float)) and not (0 <= logo["safeZone"] <= 0.5):
            fail(issues, "$.logo.safeZone should be in [0, 0.5]")

    # video
    if require(kit, "video", "$", issues):
        video = kit["video"]
        for k in ("platform", "aspectRatio", "width", "height", "fps", "durationInSeconds"):
            require(video, k, "$.video", issues)
        if video.get("platform") not in VALID_PLATFORMS:
            fail(issues, f"$.video.platform must be one of {sorted(VALID_PLATFORMS)}")
        if video.get("aspectRatio") not in VALID_ASPECT_RATIOS:
            fail(issues, f"$.video.aspectRatio must be one of {sorted(VALID_ASPECT_RATIOS)}")
        w, h = video.get("width"), video.get("height")
        ar = video.get("aspectRatio")
        if isinstance(w, int) and isinstance(h, int) and isinstance(ar, str):
            if not aspect_ratio_matches(w, h, ar):
                fail(issues, f"$.video width/height ({w}x{h}) does not match aspectRatio {ar}")
        if not isinstance(video.get("fps"), int) or video["fps"] <= 0:
            fail(issues, "$.video.fps must be a positive integer")
        if not isinstance(video.get("durationInSeconds"), (int, float)) or video["durationInSeconds"] <= 0:
            fail(issues, "$.video.durationInSeconds must be > 0")

    # content
    if require(kit, "content", "$", issues):
        content = kit["content"]
        if not content.get("headline"):
            fail(issues, "$.content.headline must be non-empty")
        if require(content, "cta", "$.content", issues):
            if not content["cta"].get("text"):
                fail(issues, "$.content.cta.text must be non-empty")
        scenes = content.get("scenes")
        if not isinstance(scenes, list) or len(scenes) == 0:
            fail(issues, "$.content.scenes must be a non-empty list")
        else:
            total = 0.0
            seen_ids = set()
            for i, s in enumerate(scenes):
                p = f"$.content.scenes[{i}]"
                if not isinstance(s, dict):
                    fail(issues, f"{p} must be an object")
                    continue
                for k in ("id", "role", "durationInSeconds", "text"):
                    require(s, k, p, issues)
                if s.get("id") in seen_ids:
                    fail(issues, f"{p}.id {s['id']!r} is duplicated")
                seen_ids.add(s.get("id"))
                if s.get("role") not in VALID_SCENE_ROLES:
                    fail(issues, f"{p}.role must be one of {sorted(VALID_SCENE_ROLES)}")
                dur = s.get("durationInSeconds")
                if isinstance(dur, (int, float)):
                    total += dur
            video_dur = kit.get("video", {}).get("durationInSeconds")
            if isinstance(video_dur, (int, float)):
                if abs(total - video_dur) > 0.1:
                    fail(issues, f"$.content.scenes durations sum to {total}s, expected {video_dur}s (±0.1)")

    # audio (optional but if present must be valid)
    audio = kit.get("audio")
    if isinstance(audio, dict):
        music = audio.get("music")
        if isinstance(music, dict):
            src = music.get("source")
            if src not in {"url", "local", "none"}:
                fail(issues, "$.audio.music.source must be 'url', 'local', or 'none'")
            if src in {"url", "local"} and not music.get("path"):
                fail(issues, "$.audio.music.path is required when source is 'url' or 'local'")
            vol = music.get("volume")
            if vol is not None and not (0 <= vol <= 1):
                fail(issues, "$.audio.music.volume must be in [0, 1]")

    # meta
    if require(kit, "meta", "$", issues):
        meta = kit["meta"]
        require(meta, "createdAt", "$.meta", issues)
        require(meta, "version", "$.meta", issues)

    return issues


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_brand_kit.py path/to/brand-kit.json", file=sys.stderr)
        return 2
    p = Path(sys.argv[1])
    if not p.exists():
        print(f"file not found: {p}", file=sys.stderr)
        return 2
    try:
        kit = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"invalid JSON: {e}", file=sys.stderr)
        return 1
    issues = validate(kit)
    if issues:
        print(f"brand-kit.json failed validation ({len(issues)} issue(s)):", file=sys.stderr)
        for i in issues:
            print(f"  - {i}", file=sys.stderr)
        return 1
    print("brand-kit.json OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
