"""Tests for Multi-Dialect Arabic CX Sentiment & Aspect Engine."""

from __future__ import annotations

from learnai_30.arabic_cx_sentiment import (
    analyze_cx_feedback,
    detect_arabic_dialect,
    summarize_cx_batch,
)


def test_detects_egyptian_gulf_levantine_and_msa_dialects() -> None:
    eg, _ = detect_arabic_dialect("المنتج تحفة اوي والمندوب كويس خالص عشان وصل بدري")
    gulf, _ = detect_arabic_dialect("توصيلكم زين وايد والشغل فخم حيل ما قصرتوا")
    lev, _ = detect_arabic_dialect("المنتج مرتب كتير وبجنن عنجد بس السعر غالي كتير")
    msa, _ = detect_arabic_dialect("نشكركم على الالتزام بموعد التسليم وجودة التصنيع.")
    assert eg == "EGYPTIAN"
    assert gulf == "GULF"
    assert lev == "LEVANTINE"
    assert msa == "MSA"


def test_positive_review_with_aspects() -> None:
    res = analyze_cx_feedback("الخامة ممتازة أوي والتوصيل سريع والتغليف سليم ومرتب")
    assert res.sentiment == "POSITIVE"
    assert res.sentiment_score > 0.5
    assert {"Quality", "Delivery", "Packaging"}.issubset(set(res.aspects_detected))
    assert res.aspect_sentiments["Quality"] == "POSITIVE"
    assert res.aspect_sentiments["Delivery"] == "POSITIVE"


def test_negation_flips_positive_sentiment_to_negative() -> None:
    res = analyze_cx_feedback("بصراحة الجودة مش كويسة خالص وخدمة العملاء غير متعاونين")
    assert res.negation_triggered is True
    assert res.sentiment == "NEGATIVE"
    assert res.sentiment_score < -0.3
    assert res.aspect_sentiments["Quality"] == "NEGATIVE"
    assert res.aspect_sentiments["Support"] == "NEGATIVE"


def test_gulf_negation_and_price_aspect() -> None:
    res = analyze_cx_feedback("المنتج مب زين والسعر غالي وايد")
    assert res.dialect == "GULF"
    assert res.negation_triggered is True
    assert res.sentiment == "NEGATIVE"
    assert "Price" in res.aspects_detected
    assert res.aspect_sentiments["Price"] == "NEGATIVE"


def test_mixed_contrastive_review_splits_per_aspect_polarity() -> None:
    res = analyze_cx_feedback("الخامة أصلية وممتازة، لكن التوصيل متأخر والكرتونة مفتوحة")
    assert res.aspect_sentiments["Quality"] == "POSITIVE"
    assert res.aspect_sentiments["Delivery"] == "NEGATIVE"
    assert res.aspect_sentiments["Packaging"] == "NEGATIVE"
    assert res.sentiment in {"MIXED", "NEGATIVE"}


def test_batch_summary_aggregates_distributions_and_issues() -> None:
    reviews = [
        "الجودة ممتازة أوي والتغليف سليم",
        "التوصيل متأخر والخدمة سيئة",
        "السعر غالي كتير ومش مناسب",
    ]
    summary = summarize_cx_batch(reviews)
    assert summary.total_reviews == 3
    assert summary.sentiment_distribution.get("POSITIVE", 0) == 1
    assert summary.sentiment_distribution.get("NEGATIVE", 0) == 2
    assert summary.aspect_issue_counts.get("Delivery", 0) == 1
    assert summary.aspect_issue_counts.get("Price", 0) == 1
