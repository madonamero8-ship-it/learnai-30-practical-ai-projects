"""Private Arabic/English RAG Engine with RBAC Clearance & MENA PII Guard.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Features:
- Arabic orthographic normalization (Alef variants, Ta-Marbuta, Alef-Maqsura,
  diacritics/tashkeel, tatweel, Arabic-Indic numerals).
- Pre-retrieval Role-Based Access Control (RBAC) clearance & department filters.
- Pure-stdlib TF-IDF cosine similarity retrieval.
- MENA PII redactor (Egyptian 14-digit National ID, Saudi 10-digit Iqama/NID,
  GCC/Egypt IBAN, MENA phone numbers, email addresses).
- Grounded refusal policy that refuses to answer without authorized evidence.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Iterable, Sequence

# Arabic diacritics (harakat/tashkeel) and tatweel
_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_ALEF_RE = re.compile(r"[أإآٱ]")
_TOKEN_RE = re.compile(r"[\u0621-\u064A0-9a-zA-Z]+")

_ARABIC_INDIC_MAP = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

_STOPWORDS: frozenset[str] = frozenset(
    {
        # Arabic common stopwords (normalized forms)
        "في",
        "من",
        "الي",
        "علي",
        "عن",
        "مع",
        "هذا",
        "هذه",
        "ذلك",
        "تلك",
        "التي",
        "الذي",
        "هو",
        "هي",
        "هم",
        "ان",
        "او",
        "ثم",
        "لا",
        "ما",
        "لم",
        "لن",
        "قد",
        "كان",
        "كانت",
        "يكون",
        "كل",
        "بين",
        "حتي",
        "عند",
        "بعد",
        "قبل",
        "و",
        # English common stopwords
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "are",
        "was",
        "were",
        "have",
        "has",
        "had",
        "not",
        "but",
        "you",
        "your",
        "can",
        "will",
        "into",
        "about",
        "what",
        "when",
        "where",
        "how",
        "is",
        "in",
        "of",
        "to",
        "a",
        "an",
        "on",
        "at",
        "by",
        "or",
        "as",
        "be",
    }
)


class ClearanceLevel(IntEnum):
    """Hierarchical document & user clearance levels."""

    PUBLIC = 1
    INTERNAL = 2
    CONFIDENTIAL = 3
    EXECUTIVE = 4


@dataclass(frozen=True)
class PiiMatch:
    """Single detected and redacted PII span."""

    entity_type: str
    masked_preview: str
    replacement: str


@dataclass(frozen=True)
class UserContext:
    """Authenticated caller identity and RBAC permissions."""

    user_id: str
    role: str
    clearance: ClearanceLevel
    allowed_departments: tuple[str, ...] = ("*",)

    def can_access(self, doc: "Document") -> bool:
        """Return True iff user meets clearance AND department scope."""
        if int(self.clearance) < int(doc.clearance):
            return False
        if "*" in self.allowed_departments:
            return True
        return doc.department.lower() in {d.lower() for d in self.allowed_departments}


@dataclass(frozen=True)
class Document:
    """Knowledge-base document governed by RBAC clearance."""

    doc_id: str
    title: str
    content: str
    department: str
    clearance: ClearanceLevel = ClearanceLevel.INTERNAL
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RetrievedChunk:
    """Authorized document hit with cosine relevance score and redacted excerpt."""

    doc_id: str
    title: str
    department: str
    clearance: ClearanceLevel
    score: float
    excerpt: str
    pii_redacted_count: int


@dataclass(frozen=True)
class RagResponse:
    """Grounded RAG answer (or explicit refusal) with RBAC audit fields."""

    query: str
    grounded: bool
    answer: str
    citations: tuple[str, ...]
    hits: tuple[RetrievedChunk, ...]
    refusal_reason: str | None = None
    blocked_by_rbac_count: int = 0
    total_pii_redacted: int = 0


def normalize_arabic(text: str) -> str:
    """Normalize Arabic and bilingual text for consistent search & matching.

    Operations:
    1. Convert Arabic-Indic and Eastern Arabic numerals to ASCII digits.
    2. Strip diacritics (tashkeel) and tatweel elongation characters.
    3. Unify Alef variants (أ/إ/آ/ٱ -> ا).
    4. Unify Ta-Marbuta (ة -> ه) and Alef-Maqsura (ى -> ي).
    5. Normalize hamza carriers (ؤ -> و, ئ -> ي) and lowercase Latin.
    """
    if not text:
        return ""
    out = text.translate(_ARABIC_INDIC_MAP)
    out = _DIACRITICS_RE.sub("", out)
    out = _ALEF_RE.sub("ا", out)
    out = out.replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    out = out.lower()
    out = re.sub(r"\s+", " ", out).strip()
    return out


def tokenize_bilingual(text: str, remove_stopwords: bool = True) -> list[str]:
    """Tokenize normalized Arabic/English text into searchable terms."""
    norm = normalize_arabic(text)
    raw_tokens = _TOKEN_RE.findall(norm)
    tokens: list[str] = []
    for tok in raw_tokens:
        # Strip leading Arabic definite article "ال" on longer words for better recall
        if len(tok) > 4 and tok.startswith("ال") and "\u0621" <= tok[2] <= "\u064A":
            tok = tok[2:]
        if remove_stopwords and tok in _STOPWORDS:
            continue
        if len(tok) >= 2 or tok.isdigit():
            tokens.append(tok)
    return tokens


# Ordered longest/most-specific patterns first to prevent partial overlap collisions.
_IBAN_RE = re.compile(
    r"\b(?:SA\d{2}(?:\s?\d{4}){5}|EG\d{2}(?:\s?\d{4}){6}\s?\d{1}|AE\d{2}(?:\s?\d{4}){4}\s?\d{3}|QA\d{2}(?:\s?[A-Z0-9]{4}){6}\s?[A-Z0-9]{1}|[A-Z]{2}\d{2}[A-Z0-9]{11,26})\b"
)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_EGYPT_NID_RE = re.compile(r"(?<!\d)([23]\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{7})(?!\d)")
_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+(?:20|966|971|974|965|973|968|962)[\s\-]?\d[\d\s\-]{7,11}\d|00(?:20|966|971|974)\d{8,10}|01[0125]\d{8}|05\d{8})(?!\d)"
)
_SAUDI_IQAMA_RE = re.compile(r"(?<!\d)([12]\d{9})(?!\d)")


def _mask_preview(raw: str) -> str:
    cleaned = raw.strip()
    if len(cleaned) <= 4:
        return "****"
    return f"{cleaned[:2]}***{cleaned[-2:]}"


def redact_mena_pii(text: str) -> tuple[str, list[PiiMatch]]:
    """Redact MENA & enterprise PII from text prior to LLM/user display.

    Covers:
    - GCC / Egyptian / International IBANs
    - Email addresses
    - Egyptian 14-digit National IDs
    - MENA international and local phone numbers (EG/SA/AE/QA/KW/BH/OM/JO)
    - Saudi 10-digit National ID (1xxxxxxxxx) & Iqama (2xxxxxxxxx)
    """
    if not text:
        return "", []

    working = text.translate(_ARABIC_INDIC_MAP)
    matches: list[PiiMatch] = []

    rules: tuple[tuple[str, re.Pattern[str], str], ...] = (
        ("IBAN", _IBAN_RE, "[REDACTED_IBAN]"),
        ("EMAIL", _EMAIL_RE, "[REDACTED_EMAIL]"),
        ("EGYPT_NATIONAL_ID", _EGYPT_NID_RE, "[REDACTED_EG_NID]"),
        ("PHONE", _PHONE_RE, "[REDACTED_PHONE]"),
        ("SAUDI_IQAMA_OR_NID", _SAUDI_IQAMA_RE, "[REDACTED_SA_ID]"),
    )

    for entity_type, pattern, placeholder in rules:
        def _replace(match: re.Match[str], et: str = entity_type, ph: str = placeholder) -> str:
            matches.append(
                PiiMatch(
                    entity_type=et,
                    masked_preview=_mask_preview(match.group(0)),
                    replacement=ph,
                )
            )
            return ph

        working = pattern.sub(_replace, working)

    return working, matches


class PrivateRbacRagEngine:
    """Zero-dependency Arabic/English TF-IDF RAG engine with strict RBAC & grounding."""

    def __init__(self, documents: Sequence[Document] | None = None, min_score: float = 0.12) -> None:
        self._documents: list[Document] = []
        self._doc_tokens: list[list[str]] = []
        self._idf: dict[str, float] = {}
        self._doc_vectors: list[dict[str, float]] = []
        self.min_score = min_score
        if documents:
            self.add_documents(documents)

    @property
    def document_count(self) -> int:
        return len(self._documents)

    def add_documents(self, documents: Iterable[Document]) -> None:
        """Index documents and recompute smooth TF-IDF vectors."""
        self._documents.extend(documents)
        self._rebuild_index()

    def _rebuild_index(self) -> None:
        self._doc_tokens = [
            tokenize_bilingual(f"{doc.title} {doc.title} {doc.content}")
            for doc in self._documents
        ]
        n_docs = len(self._documents)
        df: Counter[str] = Counter()
        for tokens in self._doc_tokens:
            df.update(set(tokens))

        self._idf = {
            term: math.log((n_docs + 1.0) / (freq + 1.0)) + 1.0
            for term, freq in df.items()
        }
        self._doc_vectors = [self._vectorize(tokens) for tokens in self._doc_tokens]

    def _vectorize(self, tokens: Sequence[str]) -> dict[str, float]:
        if not tokens:
            return {}
        counts = Counter(tokens)
        total = float(len(tokens))
        vec: dict[str, float] = {}
        norm_sq = 0.0
        for term, cnt in counts.items():
            idf = self._idf.get(term)
            if idf is None:
                continue
            weight = (cnt / total) * idf
            vec[term] = weight
            norm_sq += weight * weight
        norm = math.sqrt(norm_sq)
        if norm == 0.0:
            return {}
        return {term: weight / norm for term, weight in vec.items()}

    @staticmethod
    def _cosine(vec_a: dict[str, float], vec_b: dict[str, float]) -> float:
        if not vec_a or not vec_b:
            return 0.0
        if len(vec_a) > len(vec_b):
            vec_a, vec_b = vec_b, vec_a
        return sum(val * vec_b.get(term, 0.0) for term, val in vec_a.items())

    def query(
        self,
        question: str,
        user: UserContext,
        top_k: int = 3,
        redact_pii: bool = True,
    ) -> RagResponse:
        """Retrieve authorized evidence and build a strictly grounded response."""
        q_tokens = tokenize_bilingual(question)
        q_vec = self._vectorize(q_tokens)

        authorized_scored: list[tuple[float, Document]] = []
        blocked_matches = 0

        for doc, doc_vec in zip(self._documents, self._doc_vectors):
            score = self._cosine(q_vec, doc_vec)
            if score < self.min_score:
                continue
            if user.can_access(doc):
                authorized_scored.append((score, doc))
            else:
                blocked_matches += 1

        authorized_scored.sort(key=lambda pair: pair[0], reverse=True)
        top_matches = authorized_scored[:top_k]

        if not top_matches:
            if blocked_matches > 0:
                return RagResponse(
                    query=question,
                    grounded=False,
                    answer=(
                        "Refused (RBAC): Relevant records require higher clearance or "
                        "department authorization. / تم رفض الطلب: المستندات المرتبطة تتطلب صلاحية أعلى."
                    ),
                    citations=(),
                    hits=(),
                    refusal_reason="RBAC_ACCESS_DENIED",
                    blocked_by_rbac_count=blocked_matches,
                    total_pii_redacted=0,
                )
            return RagResponse(
                query=question,
                grounded=False,
                answer=(
                    "Refused (Grounded Policy): No verified knowledge-base evidence meets "
                    "the confidence threshold. / لا توجد مستندات موثّقة كافية للإجابة بدون تخمين."
                ),
                citations=(),
                hits=(),
                refusal_reason="INSUFFICIENT_AUTHORIZED_EVIDENCE",
                blocked_by_rbac_count=0,
                total_pii_redacted=0,
            )

        hits: list[RetrievedChunk] = []
        total_pii = 0
        answer_lines: list[str] = []

        for score, doc in top_matches:
            excerpt_text = doc.content.strip()
            pii_count = 0
            if redact_pii:
                excerpt_text, pii_matches = redact_mena_pii(excerpt_text)
                pii_count = len(pii_matches)
                total_pii += pii_count

            hits.append(
                RetrievedChunk(
                    doc_id=doc.doc_id,
                    title=doc.title,
                    department=doc.department,
                    clearance=doc.clearance,
                    score=round(score, 4),
                    excerpt=excerpt_text,
                    pii_redacted_count=pii_count,
                )
            )
            answer_lines.append(f"[{doc.doc_id}] {doc.title}: {excerpt_text}")

        return RagResponse(
            query=question,
            grounded=True,
            answer=" | ".join(answer_lines),
            citations=tuple(hit.doc_id for hit in hits),
            hits=tuple(hits),
            refusal_reason=None,
            blocked_by_rbac_count=blocked_matches,
            total_pii_redacted=total_pii,
        )
