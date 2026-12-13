"""Learn AI Academy — 30 Practical AI Applications Reference Suite (MIT #32).

Zero-dependency Python 3.10–3.12 production reference engines backing the
30 live practical AI applications taught 1-on-1 online by Eng. Ibrahim Elghazaly
at Learn AI Academy (https://tantajobs.com/student-projects).
"""

from .anpr_arabic_plates import (
    AccessControlGate,
    AccessDecision,
    ParsedPlate,
    ParkingFeeResult,
    ParkingRateProfile,
    calculate_parking_fee,
    parse_arabic_plate,
)
from .arabic_cx_sentiment import (
    CxAnalysisResult,
    CxBatchSummary,
    analyze_cx_feedback,
    detect_arabic_dialect,
    summarize_cx_batch,
)
from .cod_risk_engine import (
    CITY_RTO_PROFILES,
    CityRtoProfile,
    CodOrder,
    CodRiskAssessment,
    evaluate_cod_risk,
    generate_arabic_whatsapp_confirmation,
    lookup_city_profile,
    score_address_completeness,
)
from .genai_ad_engine import (
    CommercialAdBrief,
    NanoBananaPromptSpec,
    ReelsPacingReport,
    SubtitleCue,
    build_nano_banana_8k_prompt,
    build_subtitle_cues,
    export_srt_subtitles,
    format_srt_timestamp,
    validate_reels_pacing,
)
from .private_rag_rbac import (
    ClearanceLevel,
    Document,
    PiiMatch,
    PrivateRbacRagEngine,
    RagResponse,
    RetrievedChunk,
    UserContext,
    normalize_arabic,
    redact_mena_pii,
    tokenize_bilingual,
)
from .real_estate_concierge import (
    DEFAULT_MENA_LISTINGS,
    BuyerLead,
    PaymentPlan,
    PropertyListing,
    PropertyMatch,
    build_crm_webhook_payload,
    calculate_payment_plan,
    match_properties,
)
from .sql_bi_analytics import (
    BranchKpi,
    ReorderAlert,
    SqlBiAnalyticsEngine,
    UnsafeSqlError,
    validate_readonly_sql,
)
from .vision_ppe_qc import (
    BoundingBox,
    DangerZone,
    PpeFrameReport,
    PpeViolation,
    QcMetricsReport,
    calculate_qc_metrics,
    compute_iou,
    evaluate_ppe_compliance,
    non_max_suppression,
    point_in_polygon,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    # 1. Private RAG + RBAC + PII
    "ClearanceLevel",
    "Document",
    "PiiMatch",
    "PrivateRbacRagEngine",
    "RagResponse",
    "RetrievedChunk",
    "UserContext",
    "normalize_arabic",
    "redact_mena_pii",
    "tokenize_bilingual",
    # 2. MENA COD Risk Shield
    "CITY_RTO_PROFILES",
    "CityRtoProfile",
    "CodOrder",
    "CodRiskAssessment",
    "evaluate_cod_risk",
    "generate_arabic_whatsapp_confirmation",
    "lookup_city_profile",
    "score_address_completeness",
    # 3. Industrial Vision PPE & QC
    "BoundingBox",
    "DangerZone",
    "PpeFrameReport",
    "PpeViolation",
    "QcMetricsReport",
    "calculate_qc_metrics",
    "compute_iou",
    "evaluate_ppe_compliance",
    "non_max_suppression",
    "point_in_polygon",
    # 4. Arabic/GCC ANPR
    "AccessControlGate",
    "AccessDecision",
    "ParsedPlate",
    "ParkingFeeResult",
    "ParkingRateProfile",
    "calculate_parking_fee",
    "parse_arabic_plate",
    # 5. Arabic CX Sentiment
    "CxAnalysisResult",
    "CxBatchSummary",
    "analyze_cx_feedback",
    "detect_arabic_dialect",
    "summarize_cx_batch",
    # 6. Safe Read-Only SQL BI
    "BranchKpi",
    "ReorderAlert",
    "SqlBiAnalyticsEngine",
    "UnsafeSqlError",
    "validate_readonly_sql",
    # 7. Real Estate Concierge
    "DEFAULT_MENA_LISTINGS",
    "BuyerLead",
    "PaymentPlan",
    "PropertyListing",
    "PropertyMatch",
    "build_crm_webhook_payload",
    "calculate_payment_plan",
    "match_properties",
    # 8. GenAI 8K Ad & Reels Studio
    "CommercialAdBrief",
    "NanoBananaPromptSpec",
    "ReelsPacingReport",
    "SubtitleCue",
    "build_nano_banana_8k_prompt",
    "build_subtitle_cues",
    "export_srt_subtitles",
    "format_srt_timestamp",
    "validate_reels_pacing",
]
