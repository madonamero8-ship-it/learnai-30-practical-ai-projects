"""Tests for Private Arabic/English RAG + RBAC + MENA PII Guard engine."""

from __future__ import annotations

from learnai_30.private_rag_rbac import (
    ClearanceLevel,
    Document,
    PrivateRbacRagEngine,
    UserContext,
    normalize_arabic,
    redact_mena_pii,
)


def _build_engine() -> PrivateRbacRagEngine:
    docs = [
        Document(
            doc_id="DOC-PUB-01",
            title="سياسة الشحن والاسترجاع للعملاء",
            content="يمكن استرجاع المنتجات خلال أربعة عشر يوماً من تاريخ الاستلام بحالتها الأصلية.",
            department="support",
            clearance=ClearanceLevel.PUBLIC,
        ),
        Document(
            doc_id="DOC-HR-02",
            title="دليل الموارد البشرية والرواتب",
            content=(
                "ملف الموظف رقم الهوية السعودية 2345678901 والرقم القومي المصري 29504120101234 "
                "وحساب التحويل SA4420000001234567891234 للتواصل hr@enterprise.example أو +966501234567."
            ),
            department="hr",
            clearance=ClearanceLevel.CONFIDENTIAL,
        ),
        Document(
            doc_id="DOC-FIN-03",
            title="تقرير هامش الربح التنفيذي Q4",
            content="بلغت ميزانية الاستحواذ السرية 18 مليون دولار بموافقة مجلس الإدارة فقط.",
            department="finance",
            clearance=ClearanceLevel.EXECUTIVE,
        ),
    ]
    return PrivateRbacRagEngine(docs, min_score=0.10)


def test_normalize_arabic_alef_ta_marbuta_tashkeel_digits() -> None:
    raw = "إدارةُ المَواردِ البَشريّة — آليّةُ العَمَلِ ٢٠٢٦"
    norm = normalize_arabic(raw)
    assert "اداره" in norm
    assert "الموارد" in norm
    assert "البشريه" in norm
    assert "اليه" in norm
    assert "2026" in norm


def test_redact_mena_pii_covers_egypt_saudi_iban_phone_email() -> None:
    text = (
        "الموظف يحمل الرقم القومي 29504120101234 وإقامة سعودية 2345678901 "
        "ورقم جوال +20 109 803 0332 و 0551234567 وإيميل lead@company.sa "
        "وآيبان SA4420000001234567891234."
    )
    redacted, matches = redact_mena_pii(text)
    assert "29504120101234" not in redacted
    assert "2345678901" not in redacted
    assert "SA4420000001234567891234" not in redacted
    assert "lead@company.sa" not in redacted
    assert "+20 109 803 0332" not in redacted
    assert "[REDACTED_EG_NID]" in redacted
    assert "[REDACTED_SA_ID]" in redacted
    assert "[REDACTED_IBAN]" in redacted
    assert "[REDACTED_EMAIL]" in redacted
    assert "[REDACTED_PHONE]" in redacted
    entity_types = {m.entity_type for m in matches}
    assert {"EGYPT_NATIONAL_ID", "SAUDI_IQAMA_OR_NID", "IBAN", "EMAIL", "PHONE"}.issubset(entity_types)


def test_redact_mena_pii_handles_arabic_indic_digits() -> None:
    text = "الرقم القومي المصري ٢٩٥٠٤١٢٠١٠١٢٣٤ والإقامة ٢٣٤٥٦٧٨٩٠١"
    redacted, matches = redact_mena_pii(text)
    assert "[REDACTED_EG_NID]" in redacted
    assert "[REDACTED_SA_ID]" in redacted
    assert len(matches) == 2


def test_rag_retrieves_public_arabic_doc_with_alef_variation() -> None:
    engine = _build_engine()
    public_user = UserContext(
        user_id="u-guest",
        role="customer",
        clearance=ClearanceLevel.PUBLIC,
        allowed_departments=("support",),
    )
    # Query uses bare Alef and Ha instead of Hamza/Ta-Marbuta
    resp = engine.query("ما هي سياسه استرجاع المنتجات؟", public_user)
    assert resp.grounded is True
    assert resp.citations == ("DOC-PUB-01",)
    assert resp.hits[0].score >= 0.10
    assert resp.refusal_reason is None


def test_rag_rbac_blocks_executive_document_for_internal_user() -> None:
    engine = _build_engine()
    internal_user = UserContext(
        user_id="u-emp",
        role="analyst",
        clearance=ClearanceLevel.INTERNAL,
        allowed_departments=("finance", "support"),
    )
    resp = engine.query("كم تبلغ ميزانية الاستحواذ السرية لمجلس الإدارة؟", internal_user)
    assert resp.grounded is False
    assert resp.refusal_reason == "RBAC_ACCESS_DENIED"
    assert resp.blocked_by_rbac_count >= 1
    assert "18 مليون" not in resp.answer
    assert resp.citations == ()


def test_rag_rbac_enforces_department_isolation() -> None:
    engine = _build_engine()
    # High clearance, but restricted strictly to finance department (not hr)
    finance_only = UserContext(
        user_id="u-cfo",
        role="finance_director",
        clearance=ClearanceLevel.EXECUTIVE,
        allowed_departments=("finance",),
    )
    resp = engine.query("ملف الموارد البشرية والرواتب", finance_only)
    assert resp.grounded is False
    assert resp.refusal_reason == "RBAC_ACCESS_DENIED"
    assert resp.blocked_by_rbac_count >= 1


def test_rag_redacts_pii_in_authorized_hr_excerpt() -> None:
    engine = _build_engine()
    hr_manager = UserContext(
        user_id="u-hr",
        role="hr_manager",
        clearance=ClearanceLevel.CONFIDENTIAL,
        allowed_departments=("hr",),
    )
    resp = engine.query("دليل الموارد البشرية والرواتب وحساب التحويل", hr_manager, redact_pii=True)
    assert resp.grounded is True
    assert resp.citations == ("DOC-HR-02",)
    assert resp.total_pii_redacted >= 4
    assert "29504120101234" not in resp.answer
    assert "SA4420000001234567891234" not in resp.answer
    assert "[REDACTED_IBAN]" in resp.answer


def test_rag_grounded_refusal_for_unrelated_query() -> None:
    engine = _build_engine()
    exec_user = UserContext(
        user_id="u-exec",
        role="ceo",
        clearance=ClearanceLevel.EXECUTIVE,
        allowed_departments=("*",),
    )
    resp = engine.query("quantum superconductivity orbital propulsion telemetry", exec_user)
    assert resp.grounded is False
    assert resp.refusal_reason == "INSUFFICIENT_AUTHORIZED_EVIDENCE"
    assert resp.blocked_by_rbac_count == 0
    assert resp.citations == ()
