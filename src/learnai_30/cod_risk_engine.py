"""MENA E-Commerce Cash-on-Delivery (COD) Risk & RTO Shield Engine.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Scores COD orders on a deterministic 0-100 risk scale using:
- City-level MENA Return-to-Origin (RTO) baseline tables (Cairo, Giza, Riyadh,
  Jeddah, Dubai, Doha, Amman, Alexandria, Dammam, Abu Dhabi, Kuwait City).
- Customer return history & repeat-buyer trust weighting.
- Arabic/English address completeness scoring.
- Ticket-size, ordering-hour, and phone validity signals.
- Automatic Arabic WhatsApp confirmation / deposit recovery message generator.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .private_rag_rbac import normalize_arabic


@dataclass(frozen=True)
class CityRtoProfile:
    """Baseline COD Return-to-Origin statistics for a MENA city."""

    city_en: str
    city_ar: str
    country_code: str
    currency: str
    base_rto_rate: float  # 0.0 .. 1.0


CITY_RTO_PROFILES: dict[str, CityRtoProfile] = {
    "cairo": CityRtoProfile("Cairo", "القاهرة", "EG", "EGP", 0.14),
    "giza": CityRtoProfile("Giza", "الجيزة", "EG", "EGP", 0.16),
    "alexandria": CityRtoProfile("Alexandria", "الإسكندرية", "EG", "EGP", 0.15),
    "riyadh": CityRtoProfile("Riyadh", "الرياض", "SA", "SAR", 0.11),
    "jeddah": CityRtoProfile("Jeddah", "جدة", "SA", "SAR", 0.13),
    "dammam": CityRtoProfile("Dammam", "الدمام", "SA", "SAR", 0.12),
    "dubai": CityRtoProfile("Dubai", "دبي", "AE", "AED", 0.08),
    "abu dhabi": CityRtoProfile("Abu Dhabi", "أبوظبي", "AE", "AED", 0.09),
    "doha": CityRtoProfile("Doha", "الدوحة", "QA", "QAR", 0.09),
    "amman": CityRtoProfile("Amman", "عمّان", "JO", "JOD", 0.18),
    "kuwait city": CityRtoProfile("Kuwait City", "الكويت", "KW", "KWD", 0.10),
}

_CITY_ALIASES: dict[str, str] = {
    "القاهره": "cairo",
    "القاهرة": "cairo",
    "التجمع": "cairo",
    "الجيزه": "giza",
    "الجيزة": "giza",
    "الشيخ زايد": "giza",
    "الاسكندريه": "alexandria",
    "الرياض": "riyadh",
    "جده": "jeddah",
    "الدمام": "dammam",
    "دبي": "dubai",
    "ابوظبي": "abu dhabi",
    "ابو ظبي": "abu dhabi",
    "الدوحه": "doha",
    "عمان": "amman",
    "الكويت": "kuwait city",
}

_DEFAULT_CITY_PROFILE = CityRtoProfile("Other MENA", "مدينة أخرى", "MENA", "USD", 0.22)

_ADDRESS_MARKERS: tuple[str, ...] = (
    # Arabic normalized markers
    "شارع",
    "ش ",
    "عماره",
    "برج",
    "شقه",
    "دور",
    "حي",
    "منطقه",
    "مجمع",
    "بجوار",
    "امام",
    "مبني",
    "فيلا",
    "طريق",
    "مربع",
    # English markers
    "street",
    "st ",
    "road",
    "rd ",
    "building",
    "bldg",
    "apt",
    "floor",
    "flat",
    "villa",
    "district",
    "block",
    "tower",
    "near",
    "zone",
)

_PHONE_VALID_RE = re.compile(r"^\+?(?:20|966|971|974|965|973|968|962|0)\d{8,12}$")


@dataclass(frozen=True)
class CodOrder:
    """Incoming MENA e-commerce order for COD risk scoring."""

    order_id: str
    customer_name: str
    phone: str
    city: str
    address: str
    order_value_usd: float
    items_count: int = 1
    previous_orders: int = 0
    previous_returns: int = 0
    ordered_at_hour: int = 14
    payment_method: str = "cod"


@dataclass(frozen=True)
class CodRiskAssessment:
    """Structured COD fraud/RTO risk assessment and recommended action."""

    order_id: str
    risk_score: float  # 0.0 .. 100.0
    risk_band: str  # LOW | MEDIUM | HIGH
    action: str  # AUTO_APPROVE | WHATSAPP_OTP_CONFIRM | REQUIRE_PREPAYMENT_OR_DEPOSIT
    estimated_rto_probability: float  # 0.0 .. 1.0
    city_profile: CityRtoProfile
    address_completeness_score: float  # 0.0 .. 1.0
    risk_factors: tuple[str, ...]
    whatsapp_message_ar: str


def lookup_city_profile(city: str) -> CityRtoProfile:
    """Resolve an English or Arabic city name into its MENA RTO profile."""
    key = normalize_arabic(city)
    if key in CITY_RTO_PROFILES:
        return CITY_RTO_PROFILES[key]
    if key in _CITY_ALIASES:
        return CITY_RTO_PROFILES[_CITY_ALIASES[key]]
    for alias, canonical in _CITY_ALIASES.items():
        if alias in key:
            return CITY_RTO_PROFILES[canonical]
    for canonical, profile in CITY_RTO_PROFILES.items():
        if canonical in key:
            return profile
    return _DEFAULT_CITY_PROFILE


def score_address_completeness(address: str) -> float:
    """Score address completeness between 0.0 (unusable) and 1.0 (courier-ready)."""
    norm = normalize_arabic(address)
    if len(norm) < 8:
        return 0.05

    score = 0.0
    # Length richness (up to 0.30)
    score += min(len(norm) / 60.0, 1.0) * 0.30
    # Word count (up to 0.20)
    words = [w for w in norm.split() if len(w) >= 2]
    score += min(len(words) / 7.0, 1.0) * 0.20
    # Presence of building/street/unit numeric identifiers (0.20)
    if re.search(r"\d+", norm):
        score += 0.20
    # Structural address markers (up to 0.30)
    marker_hits = sum(1 for marker in _ADDRESS_MARKERS if marker in f" {norm} ")
    score += min(marker_hits / 3.0, 1.0) * 0.30

    return round(min(max(score, 0.0), 1.0), 3)


def generate_arabic_whatsapp_confirmation(
    order: CodOrder,
    risk_band: str,
    city_profile: CityRtoProfile,
    deposit_pct: int = 20,
) -> str:
    """Generate a ready-to-send Arabic WhatsApp confirmation/verification message."""
    name = order.customer_name.strip() or "عميلنا العزيز"
    city_label = city_profile.city_ar
    value_str = f"${order.order_value_usd:,.2f}"

    if risk_band == "HIGH":
        return (
            f"أهلاً أ/ {name}، شكراً لطلبك رقم #{order.order_id} بقيمة {value_str} "
            f"(التوصيل إلى {city_label}).\n"
            f"لتأكيد أولوية الشحن وتثبيت الطلب فوراً، يرجى تأكيد العنوان الكامل وسداد "
            f"عربون جدية بنسبة {deposit_pct}% عبر رابط الدفع الإلكتروني أو الرد برقم:\n"
            f"1️⃣ استلام رابط الدفع الإلكتروني (خصم شحن فوري)\n"
            f"2️⃣ تعديل العنوان أو رقم الهاتف\n"
            f"3️⃣ إلغاء الطلب"
        )
    if risk_band == "MEDIUM":
        return (
            f"أهلاً أ/ {name}، وصلنا طلبك رقم #{order.order_id} (الدفع عند الاستلام — "
            f"التوصيل إلى {city_label}).\n"
            f"العنوان المسجل: {order.address}\n"
            f"يرجى الرد لتجهيز الشحنة فوراً:\n"
            f"1️⃣ تأكيد الطلب والشحن\n"
            f"2️⃣ تعديل العنوان أو موعد الاستلام\n"
            f"3️⃣ إلغاء الطلب"
        )
    return (
        f"أهلاً أ/ {name}، تم تأكيد طلبك رقم #{order.order_id} بنجاح وجارٍ تجهيزه "
        f"للشحن إلى {city_label}. سيصلك رابط تتبع المندوب فور خروج الشحنة."
    )


def evaluate_cod_risk(order: CodOrder) -> CodRiskAssessment:
    """Evaluate a MENA order and produce a 0-100 COD risk score & action."""
    city_profile = lookup_city_profile(order.city)
    addr_score = score_address_completeness(order.address)

    if order.payment_method.lower() != "cod":
        msg = generate_arabic_whatsapp_confirmation(order, "LOW", city_profile)
        return CodRiskAssessment(
            order_id=order.order_id,
            risk_score=5.0,
            risk_band="LOW",
            action="AUTO_APPROVE",
            estimated_rto_probability=0.02,
            city_profile=city_profile,
            address_completeness_score=addr_score,
            risk_factors=("PREPAID_ORDER_LOW_RTO",),
            whatsapp_message_ar=msg,
        )

    factors: list[str] = []
    score = 0.0

    # 1. City baseline RTO contribution (scaled 0..25 pts)
    city_pts = min(city_profile.base_rto_rate * 100.0, 25.0)
    score += city_pts
    if city_profile.base_rto_rate >= 0.16:
        factors.append(f"HIGH_CITY_RTO:{city_profile.city_en}({int(city_profile.base_rto_rate * 100)}%)")

    # 2. Return history & repeat buyer trust weighting (-18 .. +38 pts)
    prev_orders = max(order.previous_orders, 0)
    prev_returns = max(min(order.previous_returns, prev_orders if prev_orders > 0 else order.previous_returns), 0)

    if prev_orders == 0:
        score += 12.0
        factors.append("FIRST_TIME_COD_BUYER")
    else:
        return_rate = prev_returns / prev_orders
        if prev_returns == 0 and prev_orders >= 2:
            trust_discount = min(prev_orders * 4.5, 18.0)
            score -= trust_discount
            factors.append(f"TRUSTED_REPEAT_BUYER({prev_orders}_CLEAN_ORDERS)")
        elif return_rate > 0:
            return_pts = min(return_rate * 34.0 + prev_returns * 3.5, 38.0)
            score += return_pts
            factors.append(f"PRIOR_RTO_HISTORY:{prev_returns}/{prev_orders}({int(return_rate * 100)}%)")

    # 3. Address completeness (0 .. 22 pts)
    addr_penalty = (1.0 - addr_score) * 22.0
    score += addr_penalty
    if addr_score < 0.45:
        factors.append(f"INCOMPLETE_ADDRESS(score={addr_score:.2f})")

    # 4. High order value & multi-item risk (0 .. 18 pts)
    if order.order_value_usd >= 250:
        score += 14.0 if prev_orders == 0 else 7.0
        factors.append(f"HIGH_TICKET_COD(${order.order_value_usd:.0f})")
    elif order.order_value_usd >= 120 and prev_orders == 0:
        score += 6.0
        factors.append(f"ELEVATED_FIRST_ORDER_TICKET(${order.order_value_usd:.0f})")

    if order.items_count >= 5 and prev_orders == 0:
        score += 5.0
        factors.append(f"BULK_FIRST_COD_CART({order.items_count}_ITEMS)")

    # 5. Ordering hour & phone sanity checks
    if 1 <= order.ordered_at_hour <= 5:
        score += 7.0
        factors.append(f"LATE_NIGHT_IMPULSE_HOUR({order.ordered_at_hour:02d}:00)")

    cleaned_phone = re.sub(r"[\s\-()]", "", order.phone)
    if not _PHONE_VALID_RE.match(cleaned_phone):
        score += 12.0
        factors.append("INVALID_OR_UNVERIFIED_PHONE")

    final_score = round(min(max(score, 0.0), 100.0), 1)
    est_rto = round(min(max(final_score / 115.0, 0.02), 0.95), 3)

    if final_score >= 65.0:
        band = "HIGH"
        action = "REQUIRE_PREPAYMENT_OR_DEPOSIT"
    elif final_score >= 35.0:
        band = "MEDIUM"
        action = "WHATSAPP_OTP_CONFIRM"
    else:
        band = "LOW"
        action = "AUTO_APPROVE"

    msg = generate_arabic_whatsapp_confirmation(order, band, city_profile)
    return CodRiskAssessment(
        order_id=order.order_id,
        risk_score=final_score,
        risk_band=band,
        action=action,
        estimated_rto_probability=est_rto,
        city_profile=city_profile,
        address_completeness_score=addr_score,
        risk_factors=tuple(factors),
        whatsapp_message_ar=msg,
    )
