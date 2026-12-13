"""8K Nano Banana 3 Commercial Ad Prompt Builder, Reels Pacing Validator & SRT Exporter.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Features:
- Production 8K Nano Banana 3 commercial photography & Arabic RTL ad prompt
  builder (object isolation alpha PNG mode, lighting/camera presets, exact
  Arabic typography spelling lock, negative-prompt guardrails).
- Short-form Reels/TikTok WPM pacing validator with 3-second hook analysis.
- SubRip (`.srt`) bilingual/RTL Arabic subtitle exporter for Premiere Pro &
  CapCut with exact `HH:MM:SS,mmm` timecodes.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Sequence

_ASPECT_DIMENSIONS: dict[str, tuple[int, int]] = {
    "9:16": (4320, 7680),
    "1:1": (6144, 6144),
    "4:5": (4800, 6000),
    "16:9": (7680, 4320),
}

_LIGHTING_PRESETS: dict[str, str] = {
    "studio_rim": "controlled studio softbox key light with crisp cyan-gold rim lighting and clean specular highlights",
    "luxury_dark": "dramatic low-key obsidian studio lighting, volumetric rim glow, refined metallic reflections",
    "golden_hour": "warm natural golden-hour rim sunlight with gentle cinematic lens flare and soft shadow falloff",
    "clean_daylight": "bright editorial daylight softbox bounce, crisp natural shadows, high-key commercial clarity",
}

_CAMERA_PRESETS: dict[str, str] = {
    "hero_macro": "85mm macro prime lens, f/2.8 shallow depth of field, razor-sharp product texture focus",
    "low_angle_hero": "35mm low-angle hero perspective, monumental commercial framing, subtle anamorphic bokeh",
    "flat_lay": "50mm overhead flat-lay studio rig, geometric editorial alignment, even tonal balance",
    "three_quarter": "50mm three-quarter commercial product angle, balanced negative space for copy",
}

_WPM_BANDS: dict[str, tuple[float, float]] = {
    "ar": (115.0, 155.0),
    "en": (135.0, 175.0),
}

_RLE = "\u202b"
_PDF = "\u202c"
_ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF]")


@dataclass(frozen=True)
class CommercialAdBrief:
    """Creative input brief for an 8K Nano Banana 3 commercial ad asset."""

    brand_name: str
    product_subject: str
    arabic_headline: str = ""
    accent_color: str = "emerald green #1BD979"
    aspect_ratio: str = "9:16"
    lighting_preset: str = "studio_rim"
    camera_preset: str = "hero_macro"
    alpha_png_isolation: bool = False
    environment_scene: str = "sleek dark architectural studio pedestal"


@dataclass(frozen=True)
class NanoBananaPromptSpec:
    """Generated 8K Nano Banana 3 prompt specification ready for Google Flow."""

    positive_prompt: str
    negative_prompt: str
    aspect_ratio: str
    target_resolution: str
    width_px: int
    height_px: int
    alpha_png_isolation: bool
    rtl_arabic_locked: bool


@dataclass(frozen=True)
class ReelsPacingReport:
    """Short-form Reels/TikTok script pacing and hook audit."""

    language: str
    word_count: int
    target_duration_sec: float
    measured_wpm: float
    optimal_wpm_min: float
    optimal_wpm_max: float
    estimated_duration_sec: float
    hook_first_3s_words: int
    pacing_status: str  # OPTIMAL | TOO_SLOW | TOO_FAST
    word_delta_recommendation: int  # negative => trim words, positive => add words, 0 => optimal


@dataclass(frozen=True)
class SubtitleCue:
    """Single timed caption cue."""

    index: int
    start_sec: float
    end_sec: float
    text: str


def build_nano_banana_8k_prompt(brief: CommercialAdBrief) -> NanoBananaPromptSpec:
    """Construct a deterministic 8K Nano Banana 3 commercial ad prompt."""
    if not brief.product_subject.strip():
        raise ValueError("product_subject cannot be empty")
    if brief.aspect_ratio not in _ASPECT_DIMENSIONS:
        raise ValueError(
            f"Unsupported aspect_ratio '{brief.aspect_ratio}'. Choose from {sorted(_ASPECT_DIMENSIONS)}."
        )

    width_px, height_px = _ASPECT_DIMENSIONS[brief.aspect_ratio]
    lighting = _LIGHTING_PRESETS.get(brief.lighting_preset, _LIGHTING_PRESETS["studio_rim"])
    camera = _CAMERA_PRESETS.get(brief.camera_preset, _CAMERA_PRESETS["hero_macro"])

    parts: list[str] = [
        f"Ultra-detailed 8K commercial advertising photograph for {brief.brand_name.strip() or 'flagship brand'}",
        f"hero subject: {brief.product_subject.strip()}",
    ]

    if brief.alpha_png_isolation:
        parts.append(
            "clean object isolation on a 100% pure solid transparent-ready neutral background with zero cast clutter for alpha PNG cutout"
        )
    else:
        parts.append(f"environment: {brief.environment_scene.strip()}")

    parts.append(f"camera & optics: {camera}")
    parts.append(f"lighting: {lighting}")
    parts.append(f"brand color accent: {brief.accent_color.strip()}")

    rtl_locked = False
    if brief.arabic_headline.strip():
        rtl_locked = True
        parts.append(
            f'render exact crisp Arabic RTL headline typography reading verbatim "{brief.arabic_headline.strip()}" '
            "in modern bold geometric Cairo Arabic sans-serif font, cleanly aligned right-to-left in upper safe zone with high contrast"
        )

    parts.append("photorealistic 8K UHD commercial finish, color-graded for Premiere Pro & social campaign delivery")

    negative_parts = [
        "blurry",
        "low resolution",
        "watermarks",
        "duplicate logos",
        "distorted product geometry",
        "extra fingers",
        "cheap stock photo glare",
    ]
    if rtl_locked:
        negative_parts.extend(
            ["garbled Arabic letters", "disconnected Arabic glyphs", "reversed LTR Arabic text", "misspelled headline"]
        )

    return NanoBananaPromptSpec(
        positive_prompt=", ".join(parts) + ".",
        negative_prompt=", ".join(negative_parts),
        aspect_ratio=brief.aspect_ratio,
        target_resolution="8K UHD",
        width_px=width_px,
        height_px=height_px,
        alpha_png_isolation=brief.alpha_png_isolation,
        rtl_arabic_locked=rtl_locked,
    )


def validate_reels_pacing(
    script_text: str,
    target_duration_sec: float,
    language: str = "ar",
) -> ReelsPacingReport:
    """Validate short-form Reels/TikTok script WPM pacing & 3-second hook density."""
    if target_duration_sec <= 0:
        raise ValueError("target_duration_sec must be > 0")

    lang = language.lower().strip()
    if lang not in _WPM_BANDS:
        lang = "ar" if _ARABIC_CHAR_RE.search(script_text) else "en"

    wpm_min, wpm_max = _WPM_BANDS[lang]
    wpm_mid = (wpm_min + wpm_max) / 2.0

    words = [w for w in re.findall(r"[\u0600-\u06FF0-9a-zA-Z]+", script_text) if w]
    word_count = len(words)
    measured_wpm = (word_count / target_duration_sec) * 60.0
    estimated_duration = (word_count / wpm_mid) * 60.0 if word_count > 0 else 0.0
    hook_words = int(round((measured_wpm / 60.0) * 3.0))

    if measured_wpm < wpm_min:
        status = "TOO_SLOW"
        ideal_min_words = int(round((wpm_min / 60.0) * target_duration_sec))
        delta = max(ideal_min_words - word_count, 1)
    elif measured_wpm > wpm_max:
        status = "TOO_FAST"
        ideal_max_words = int(round((wpm_max / 60.0) * target_duration_sec))
        delta = min(ideal_max_words - word_count, -1)
    else:
        status = "OPTIMAL"
        delta = 0

    return ReelsPacingReport(
        language=lang,
        word_count=word_count,
        target_duration_sec=round(target_duration_sec, 2),
        measured_wpm=round(measured_wpm, 1),
        optimal_wpm_min=wpm_min,
        optimal_wpm_max=wpm_max,
        estimated_duration_sec=round(estimated_duration, 2),
        hook_first_3s_words=hook_words,
        pacing_status=status,
        word_delta_recommendation=delta,
    )


def format_srt_timestamp(seconds: float) -> str:
    """Format seconds into exact SubRip timestamp `HH:MM:SS,mmm`."""
    if seconds < 0:
        raise ValueError("Timestamp seconds must be >= 0")
    total_ms = int(round(seconds * 1000.0))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1_000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def build_subtitle_cues(
    script_text: str,
    total_duration_sec: float,
    max_words_per_cue: int = 7,
) -> list[SubtitleCue]:
    """Split a script into evenly paced, non-overlapping subtitle cues."""
    if total_duration_sec <= 0:
        raise ValueError("total_duration_sec must be > 0")
    if max_words_per_cue <= 0:
        raise ValueError("max_words_per_cue must be > 0")

    words = script_text.strip().split()
    if not words:
        return []

    chunks: list[str] = [
        " ".join(words[i : i + max_words_per_cue])
        for i in range(0, len(words), max_words_per_cue)
    ]
    total_chars = sum(len(c) for c in chunks)
    cursor = 0.0
    cues: list[SubtitleCue] = []

    for idx, chunk in enumerate(chunks, start=1):
        share = (len(chunk) / total_chars) if total_chars > 0 else (1.0 / len(chunks))
        duration = max(total_duration_sec * share, 0.4)
        end = total_duration_sec if idx == len(chunks) else min(cursor + duration, total_duration_sec)
        if end <= cursor:
            end = round(cursor + 0.25, 3)
        cues.append(SubtitleCue(index=idx, start_sec=round(cursor, 3), end_sec=round(end, 3), text=chunk))
        cursor = end

    return cues


def export_srt_subtitles(
    cues: Sequence[SubtitleCue],
    rtl_wrap_arabic: bool = True,
) -> str:
    """Render subtitle cues into a valid SubRip (`.srt`) string."""
    blocks: list[str] = []
    prev_end = 0.0
    for idx, cue in enumerate(cues, start=1):
        if cue.end_sec <= cue.start_sec:
            raise ValueError(f"Cue #{idx} end_sec ({cue.end_sec}) must be > start_sec ({cue.start_sec})")
        if cue.start_sec < prev_end - 1e-6:
            raise ValueError(f"Cue #{idx} overlaps previous cue ({cue.start_sec} < {prev_end})")
        prev_end = cue.end_sec

        text = cue.text.strip()
        if rtl_wrap_arabic and _ARABIC_CHAR_RE.search(text):
            text = f"{_RLE}{text}{_PDF}"

        start_tc = format_srt_timestamp(cue.start_sec)
        end_tc = format_srt_timestamp(cue.end_sec)
        blocks.append(f"{idx}\n{start_tc} --> {end_tc}\n{text}")

    return "\n\n".join(blocks) + ("\n" if blocks else "")
