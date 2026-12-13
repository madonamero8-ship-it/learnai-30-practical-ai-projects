"""Multi-Dialect Arabic Customer Experience (CX) Sentiment & Aspect Engine.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Features:
- Dialect detection across Egyptian, Gulf, Levantine, and Modern Standard Arabic.
- Lexicon + negation-window + intensifier sentiment analyzer.
- Multi-aspect classification & per-aspect polarity across 5 e-commerce/CX
  dimensions: Delivery, Quality, Price, Support, Packaging.
- Batch executive CX summary aggregator.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Sequence

from .private_rag_rbac import normalize_arabic

_WORD_RE = re.compile(r"[\u0621-\u064A0-9a-zA-Z]+")

# Dialect markers (normalized forms: أ/إ/آ->ا, ة->ه, ى->ي)
DIALECT_MARKERS: dict[str, dict[str, float]] = {
    "EGYPTIAN": {
        "اوي": 2.0,
        "قوي": 1.6,
        "كويس": 2.0,
        "كويسه": 2.0,
        "تحفه": 1.8,
        "مش": 1.4,
        "بتاع": 2.0,
        "بتاعه": 2.0,
        "عشان": 1.6,
        "كده": 2.0,
        "ايه": 1.8,
        "عايز": 1.8,
        "عايزه": 1.8,
        "زباله": 1.8,
        "بايظ": 2.0,
        "بايظه": 2.0,
        "الاوردر": 1.7,
        "اوردر": 1.5,
        "بجد": 1.4,
        "خالص": 1.8,
        "وحش": 2.0,
        "وحشه": 2.0,
        "مافيش": 2.0,
        "مفيش": 2.0,
        "جامد": 1.7,
        "بسرعه": 0.6,
    },
    "GULF": {
        "وايد": 2.5,
        "مره": 1.8,
        "زين": 2.0,
        "زينه": 2.0,
        "خوش": 2.2,
        "حيل": 2.2,
        "مب": 2.2,
        "شنو": 2.2,
        "ماكو": 2.2,
        "يعطيكم": 1.6,
        "توصيلكم": 1.8,
        "صج": 2.2,
        "يبيله": 2.2,
        "خربان": 1.8,
        "خربانه": 1.8,
        "ممتازه حيل": 2.0,
        "شغلهم": 1.5,
        "فخم": 1.4,
        "تجنن": 1.3,
        "غالي وايد": 2.5,
        "ماقصرتوا": 2.2,
        "ما قصرتوا": 2.2,
    },
    "LEVANTINE": {
        "كتير": 2.3,
        "منيح": 2.3,
        "منيحه": 2.3,
        "هيك": 2.3,
        "شو": 2.2,
        "بدي": 2.2,
        "عنجد": 2.3,
        "بجنن": 2.0,
        "مرتب": 1.8,
        "مرتبه": 1.8,
        "مو": 1.8,
        "فش": 2.0,
        "ماشي": 1.0,
        "غالي كتير": 2.5,
        "زابط": 2.0,
        "ممتاز كتير": 2.2,
        "تأخر كتير": 2.2,
    },
}

_NEGATORS: frozenset[str] = frozenset(
    {
        "مش",
        "مو",
        "مب",
        "غير",
        "لا",
        "لم",
        "لن",
        "ليس",
        "ليست",
        "ما",
        "بدون",
        "ولا",
        "مافيش",
        "مفيش",
        "ماكو",
        "فش",
        "not",
        "never",
        "no",
    }
)

_INTENSIFIERS: frozenset[str] = frozenset(
    {"جدا", "اوي", "قوي", "كتير", "وايد", "مره", "حيل", "خالص", "للغايه", "بجد", "عنجد", "very", "extremely"}
)

_POSITIVE_LEXICON: dict[str, float] = {
    "ممتاز": 1.0,
    "ممتازه": 1.0,
    "رائع": 1.0,
    "رائعه": 1.0,
    "تحفه": 1.0,
    "كويس": 0.75,
    "كويسه": 0.75,
    "منيح": 0.75,
    "منيحه": 0.75,
    "زين": 0.8,
    "زينه": 0.8,
    "خوش": 0.85,
    "سريع": 0.8,
    "سريعه": 0.8,
    "محترم": 0.8,
    "محترمين": 0.8,
    "اصلي": 0.85,
    "اصليه": 0.85,
    "مرتب": 0.8,
    "مرتبه": 0.8,
    "سليم": 0.75,
    "سليمه": 0.75,
    "فخم": 0.9,
    "فخمه": 0.9,
    "بجنن": 0.95,
    "تجنن": 0.95,
    "جامد": 0.85,
    "مناسب": 0.7,
    "مناسبه": 0.7,
    "معقول": 0.65,
    "انصح": 0.85,
    "شكرا": 0.6,
    "مشكورين": 0.75,
    "ماقصرتوا": 0.9,
    "متعاون": 0.8,
    "متعاونين": 0.8,
    "احترافي": 0.85,
    "مغلف": 0.55,
    "جيد": 0.65,
    "جيده": 0.65,
    "great": 0.9,
    "excellent": 1.0,
    "fast": 0.75,
    "good": 0.7,
}

_NEGATIVE_LEXICON: dict[str, float] = {
    "سيء": -1.0,
    "سيئه": -1.0,
    "سئ": -1.0,
    "وحش": -0.9,
    "وحشه": -0.9,
    "زباله": -1.0,
    "بايظ": -1.0,
    "بايظه": -1.0,
    "خربان": -1.0,
    "خربانه": -1.0,
    "مكسور": -1.0,
    "مكسوره": -1.0,
    "تالف": -1.0,
    "تالفه": -1.0,
    "متاخر": -0.85,
    "متاخره": -0.85,
    "تاخر": -0.85,
    "تاخير": -0.85,
    "بطيء": -0.8,
    "بطيئه": -0.8,
    "غالي": -0.75,
    "غاليه": -0.75,
    "مبالغ": -0.75,
    "نصب": -1.0,
    "تقليد": -0.95,
    "رديء": -0.95,
    "رديئه": -0.95,
    "مفتوح": -0.75,
    "مفتوحه": -0.75,
    "مهمل": -0.85,
    "وقح": -1.0,
    "فاشل": -1.0,
    "فاشله": -1.0,
    "اسوا": -1.0,
    "عطل": -0.9,
    "مشكله": -0.6,
    "مقطوع": -0.85,
    "مقطع": -0.85,
    "مهترئ": -0.9,
    "bad": -0.85,
    "broken": -1.0,
    "late": -0.8,
    "expensive": -0.75,
    "terrible": -1.0,
}

# Aspect keyword map (normalized Arabic & English stems/words)
ASPECT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Delivery": (
        "توصيل",
        "توصيلكم",
        "شحن",
        "شحنه",
        "مندوب",
        "تاخير",
        "تاخر",
        "متاخر",
        "وصل",
        "وصلت",
        "وصلني",
        "ميعاد",
        "موعد",
        "سريع",
        "بطيء",
        "delivery",
        "shipping",
        "courier",
    ),
    "Quality": (
        "جوده",
        "خامه",
        "خامته",
        "اصلي",
        "تقليد",
        "مكسور",
        "بايظ",
        "خربان",
        "عطل",
        "تالف",
        "منتج",
        "المنتج",
        "رديء",
        "فخم",
        "quality",
        "material",
        "defect",
    ),
    "Price": (
        "سعر",
        "سعره",
        "الاسعار",
        "غالي",
        "رخيص",
        "خصم",
        "فلوس",
        "تكلفه",
        "قيمه",
        "مبالغ",
        "price",
        "cost",
        "expensive",
        "value",
    ),
    "Support": (
        "دعم",
        "خدمه",
        "عملاء",
        "رد",
        "بيرد",
        "موظف",
        "تعامل",
        "تواصل",
        "واتساب",
        "استرجاع",
        "استبدال",
        "شكوي",
        "support",
        "service",
        "refund",
    ),
    "Packaging": (
        "تغليف",
        "التغليف",
        "كرتونه",
        "علبه",
        "مغلف",
        "مفتوح",
        "مقطع",
        "بكينج",
        "باكينج",
        "كيس",
        "غلاف",
        "packaging",
        "box",
        "sealed",
    ),
}


@dataclass(frozen=True)
class CxAnalysisResult:
    """Structured Arabic CX dialect, sentiment, and aspect analysis."""

    raw_text: str
    normalized_text: str
    dialect: str  # EGYPTIAN | GULF | LEVANTINE | MSA
    dialect_confidence: float
    sentiment: str  # POSITIVE | NEGATIVE | NEUTRAL | MIXED
    sentiment_score: float  # -1.0 .. +1.0
    aspects_detected: tuple[str, ...]
    aspect_sentiments: dict[str, str]
    negation_triggered: bool


@dataclass(frozen=True)
class CxBatchSummary:
    """Executive rollup over a batch of Arabic customer reviews."""

    total_reviews: int
    sentiment_distribution: dict[str, int]
    dialect_distribution: dict[str, int]
    aspect_issue_counts: dict[str, int]
    average_sentiment_score: float


def detect_arabic_dialect(text: str) -> tuple[str, float]:
    """Identify Egyptian, Gulf, Levantine, or MSA dialect from Arabic text."""
    norm = normalize_arabic(text)
    tokens = _WORD_RE.findall(norm)
    token_set = set(tokens)

    scores: dict[str, float] = {"EGYPTIAN": 0.0, "GULF": 0.0, "LEVANTINE": 0.0}
    for dialect, markers in DIALECT_MARKERS.items():
        for phrase, weight in markers.items():
            if " " in phrase:
                if phrase in norm:
                    scores[dialect] += weight
            elif phrase in token_set:
                scores[dialect] += weight

    best_dialect, best_score = max(scores.items(), key=lambda kv: kv[1])
    total_score = sum(scores.values())
    if best_score < 1.2:
        return "MSA", 0.65
    confidence = min(0.55 + (best_score / (total_score + 1.5)) * 0.43, 0.98)
    return best_dialect, round(confidence, 3)


def _is_negator(token: str) -> bool:
    """Match Arabic/English negators including clitic conjunction prefixes (و/ف)."""
    if token in _NEGATORS:
        return True
    if len(token) >= 3 and token[0] in ("و", "ف") and token[1:] in _NEGATORS:
        return True
    return False


def _lookup_lexicon(token: str) -> float | None:
    """Look up a token in sentiment lexicons, stripping common Arabic prefixes (و/ف/ال)."""
    candidates = [token]
    if len(token) > 3 and token[0] in ("و", "ف"):
        candidates.append(token[1:])
    expanded: list[str] = []
    for cand in candidates:
        expanded.append(cand)
        if len(cand) > 4 and cand.startswith("ال"):
            expanded.append(cand[2:])

    for cand in expanded:
        if cand in _POSITIVE_LEXICON:
            return _POSITIVE_LEXICON[cand]
        if cand in _NEGATIVE_LEXICON:
            return _NEGATIVE_LEXICON[cand]
    return None


def _score_clause(clause_norm: str) -> tuple[float, bool]:
    """Score a single clause with 2-token negation window and intensifiers."""
    tokens = _WORD_RE.findall(clause_norm)
    if not tokens:
        return 0.0, False

    total = 0.0
    hits = 0
    negation_used = False

    for idx, tok in enumerate(tokens):
        base = _lookup_lexicon(tok)
        if base is None:
            continue

        # Check preceding 1-2 tokens for negators (handling clitic و/ف e.g. ومش/وغير)
        window_prev = tokens[max(0, idx - 2) : idx]
        negated = any(_is_negator(w) for w in window_prev)
        # Special Gulf positive idiom "ما قصرتوا" -> positive even with "ما"
        if tok == "قصرتوا" and "ما" in window_prev:
            base = 0.9
            negated = False

        val = base
        if negated:
            val = -base * 0.9
            negation_used = True

        # Check adjacent tokens for intensifiers
        neighbors = tokens[max(0, idx - 1) : min(len(tokens), idx + 3)]
        if any(w in _INTENSIFIERS for w in neighbors):
            val *= 1.25

        total += val
        hits += 1

    if hits == 0:
        return 0.0, negation_used
    clamped = max(min(total / max(hits, 1), 1.0), -1.0)
    return round(clamped, 3), negation_used


def _extract_aspects(clause_norm: str) -> list[str]:
    tokens = set(_WORD_RE.findall(clause_norm))
    found: list[str] = []
    for aspect, keywords in ASPECT_KEYWORDS.items():
        if any(kw in tokens or kw in clause_norm for kw in keywords):
            found.append(aspect)
    return found


def analyze_cx_feedback(text: str) -> CxAnalysisResult:
    """Run dialect detection, negation-aware sentiment, and aspect classification."""
    norm = normalize_arabic(text)
    dialect, dialect_conf = detect_arabic_dialect(text)

    # Split on Arabic/English contrastive conjunctions & punctuation for aspect accuracy
    clauses = [
        c.strip()
        for c in re.split(r"(?:[,،.!؟\n]|\bلكن\b|\bولكن\b|\bبس\b|\bغير ان\b|\bbut\b)", norm)
        if c.strip()
    ]
    if not clauses:
        clauses = [norm]

    clause_scores: list[float] = []
    aspect_scores: dict[str, list[float]] = {}
    negation_any = False

    for clause in clauses:
        c_score, neg_used = _score_clause(clause)
        if neg_used:
            negation_any = True
        if c_score != 0.0:
            clause_scores.append(c_score)
        for aspect in _extract_aspects(clause):
            aspect_scores.setdefault(aspect, []).append(c_score)

    if not clause_scores:
        overall_score = 0.0
    else:
        overall_score = round(sum(clause_scores) / len(clause_scores), 3)

    has_pos_clause = any(s >= 0.25 for s in clause_scores)
    has_neg_clause = any(s <= -0.25 for s in clause_scores)

    if has_pos_clause and has_neg_clause and abs(overall_score) < 0.35:
        sentiment = "MIXED"
    elif overall_score >= 0.15:
        sentiment = "POSITIVE"
    elif overall_score <= -0.15:
        sentiment = "NEGATIVE"
    else:
        sentiment = "NEUTRAL"

    aspect_sentiments: dict[str, str] = {}
    for aspect, scores_list in aspect_scores.items():
        non_zero = [s for s in scores_list if s != 0.0]
        avg = sum(non_zero) / len(non_zero) if non_zero else overall_score
        if avg >= 0.15:
            aspect_sentiments[aspect] = "POSITIVE"
        elif avg <= -0.15:
            aspect_sentiments[aspect] = "NEGATIVE"
        else:
            aspect_sentiments[aspect] = "NEUTRAL"

    return CxAnalysisResult(
        raw_text=text,
        normalized_text=norm,
        dialect=dialect,
        dialect_confidence=dialect_conf,
        sentiment=sentiment,
        sentiment_score=overall_score,
        aspects_detected=tuple(sorted(aspect_sentiments.keys())),
        aspect_sentiments=aspect_sentiments,
        negation_triggered=negation_any,
    )


def summarize_cx_batch(reviews: Sequence[str]) -> CxBatchSummary:
    """Analyze a batch of Arabic reviews and aggregate executive CX KPIs."""
    results = [analyze_cx_feedback(r) for r in reviews]
    sentiment_counts = Counter(r.sentiment for r in results)
    dialect_counts = Counter(r.dialect for r in results)
    aspect_issues: Counter[str] = Counter()
    for res in results:
        for aspect, pol in res.aspect_sentiments.items():
            if pol == "NEGATIVE":
                aspect_issues[aspect] += 1

    avg_score = (
        round(sum(r.sentiment_score for r in results) / len(results), 3)
        if results
        else 0.0
    )
    return CxBatchSummary(
        total_reviews=len(results),
        sentiment_distribution=dict(sentiment_counts),
        dialect_distribution=dict(dialect_counts),
        aspect_issue_counts=dict(aspect_issues),
        average_sentiment_score=avg_score,
    )
