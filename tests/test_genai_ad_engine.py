"""Tests for 8K Nano Banana 3 Ad Prompt Builder, Reels WPM Validator & SRT Exporter."""

from __future__ import annotations

import pytest

from learnai_30.genai_ad_engine import (
    CommercialAdBrief,
    SubtitleCue,
    build_nano_banana_8k_prompt,
    build_subtitle_cues,
    export_srt_subtitles,
    format_srt_timestamp,
    validate_reels_pacing,
)


def test_build_nano_banana_8k_prompt_with_arabic_rtl_lock() -> None:
    brief = CommercialAdBrief(
        brand_name="Learn AI Studio",
        product_subject="matte obsidian espresso machine with brushed chrome portafilter",
        arabic_headline="قهوتك الذكية في ٣٠ ثانية",
        aspect_ratio="9:16",
        lighting_preset="luxury_dark",
        camera_preset="hero_macro",
    )
    spec = build_nano_banana_8k_prompt(brief)
    assert spec.target_resolution == "8K UHD"
    assert (spec.width_px, spec.height_px) == (4320, 7680)
    assert spec.rtl_arabic_locked is True
    assert "قهوتك الذكية في ٣٠ ثانية" in spec.positive_prompt
    assert "garbled Arabic letters" in spec.negative_prompt


def test_build_nano_banana_alpha_png_isolation_mode() -> None:
    brief = CommercialAdBrief(
        brand_name="Nova Gear",
        product_subject="wireless noise-canceling headphones",
        aspect_ratio="1:1",
        alpha_png_isolation=True,
    )
    spec = build_nano_banana_8k_prompt(brief)
    assert spec.alpha_png_isolation is True
    assert spec.rtl_arabic_locked is False
    assert "alpha PNG cutout" in spec.positive_prompt
    assert (spec.width_px, spec.height_px) == (6144, 6144)


def test_build_nano_banana_rejects_bad_aspect_or_empty_subject() -> None:
    with pytest.raises(ValueError):
        build_nano_banana_8k_prompt(CommercialAdBrief("Brand", ""))
    with pytest.raises(ValueError):
        build_nano_banana_8k_prompt(CommercialAdBrief("Brand", "bottle", aspect_ratio="21:9"))


def test_reels_pacing_validator_optimal_too_fast_and_too_slow() -> None:
    # 30 words in 15s = 120 WPM -> OPTIMAL for Arabic (115..155)
    ar_optimal = " ".join(["كلمة"] * 30)
    rep_opt = validate_reels_pacing(ar_optimal, target_duration_sec=15.0, language="ar")
    assert rep_opt.pacing_status == "OPTIMAL"
    assert rep_opt.measured_wpm == pytest.approx(120.0)
    assert rep_opt.word_delta_recommendation == 0

    # 60 words in 15s = 240 WPM -> TOO_FAST
    ar_fast = " ".join(["كلمة"] * 60)
    rep_fast = validate_reels_pacing(ar_fast, target_duration_sec=15.0, language="ar")
    assert rep_fast.pacing_status == "TOO_FAST"
    assert rep_fast.word_delta_recommendation < 0

    # 10 words in 15s = 40 WPM -> TOO_SLOW
    ar_slow = " ".join(["كلمة"] * 10)
    rep_slow = validate_reels_pacing(ar_slow, target_duration_sec=15.0, language="ar")
    assert rep_slow.pacing_status == "TOO_SLOW"
    assert rep_slow.word_delta_recommendation > 0


def test_format_srt_timestamp_and_export_rtl_arabic_srt() -> None:
    assert format_srt_timestamp(0.0) == "00:00:00,000"
    assert format_srt_timestamp(65.325) == "00:01:05,325"
    assert format_srt_timestamp(3661.5) == "01:01:01,500"

    script = "إزاي تبني ثلاثين تطبيق ذكاء اصطناعي حقيقي بالكود الكامل وتبدأ شغلك العملي فوراً"
    cues = build_subtitle_cues(script, total_duration_sec=9.0, max_words_per_cue=5)
    assert len(cues) >= 3
    srt = export_srt_subtitles(cues, rtl_wrap_arabic=True)
    assert "00:00:00,000 --> " in srt
    assert "--> 00:00:09,000" in srt
    assert "\u202b" in srt and "\u202c" in srt


def test_export_srt_rejects_overlapping_cues() -> None:
    bad_cues = [
        SubtitleCue(1, 0.0, 3.0, "First"),
        SubtitleCue(2, 2.5, 5.0, "Overlapping"),
    ]
    with pytest.raises(ValueError):
        export_srt_subtitles(bad_cues)
