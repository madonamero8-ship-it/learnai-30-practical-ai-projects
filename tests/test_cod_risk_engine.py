"""Tests for MENA E-Commerce COD Risk Shield engine."""

from __future__ import annotations

from learnai_30.cod_risk_engine import (
    CITY_RTO_PROFILES,
    CodOrder,
    evaluate_cod_risk,
    lookup_city_profile,
    score_address_completeness,
)


def test_city_rto_table_includes_all_required_mena_cities() -> None:
    required = {"cairo", "giza", "riyadh", "jeddah", "dubai", "doha", "amman"}
    assert required.issubset(set(CITY_RTO_PROFILES.keys()))


def test_lookup_city_profile_supports_arabic_and_english() -> None:
    assert lookup_city_profile("القاهرة").city_en == "Cairo"
    assert lookup_city_profile("الرياض").city_en == "Riyadh"
    assert lookup_city_profile("دبي").city_en == "Dubai"
    assert lookup_city_profile("الدوحة").city_en == "Doha"
    assert lookup_city_profile("عمّان").city_en == "Amman"
    assert lookup_city_profile("Giza").country_code == "EG"
    assert lookup_city_profile("Unknown Town").base_rto_rate == 0.22


def test_address_completeness_distinguishes_detailed_vs_sparse() -> None:
    detailed = "شارع التسعين الشمالي، عمارة 14، الدور الثالث، شقة 12، بجوار المستشفى الجوي، التجمع الخامس"
    sparse = "القاهرة"
    assert score_address_completeness(detailed) >= 0.85
    assert score_address_completeness(sparse) <= 0.15


def test_low_risk_repeat_buyer_auto_approved() -> None:
    order = CodOrder(
        order_id="ORD-501",
        customer_name="أحمد حسن",
        phone="+971501234567",
        city="Dubai",
        address="Villa 18, Street 4, Al Barsha District, near Mall of the Emirates",
        order_value_usd=85.0,
        items_count=1,
        previous_orders=5,
        previous_returns=0,
        ordered_at_hour=15,
        payment_method="cod",
    )
    res = evaluate_cod_risk(order)
    assert res.risk_band == "LOW"
    assert res.action == "AUTO_APPROVE"
    assert 0.0 <= res.risk_score < 35.0
    assert "ORD-501" in res.whatsapp_message_ar


def test_medium_risk_first_time_cod_triggers_whatsapp_otp() -> None:
    order = CodOrder(
        order_id="ORD-502",
        customer_name="سارة علي",
        phone="+966551234567",
        city="Jeddah",
        address="حي الروضة، شارع التحلية، مبنى 9",
        order_value_usd=140.0,
        items_count=2,
        previous_orders=0,
        previous_returns=0,
        ordered_at_hour=18,
        payment_method="cod",
    )
    res = evaluate_cod_risk(order)
    assert res.risk_band == "MEDIUM"
    assert res.action == "WHATSAPP_OTP_CONFIRM"
    assert 35.0 <= res.risk_score < 65.0
    assert "1️⃣" in res.whatsapp_message_ar and "3️⃣" in res.whatsapp_message_ar


def test_high_risk_repeat_returner_incomplete_address_requires_deposit() -> None:
    order = CodOrder(
        order_id="ORD-503",
        customer_name="طارق",
        phone="12345",
        city="Amman",
        address="وسط البلد",
        order_value_usd=340.0,
        items_count=6,
        previous_orders=4,
        previous_returns=3,
        ordered_at_hour=3,
        payment_method="cod",
    )
    res = evaluate_cod_risk(order)
    assert res.risk_band == "HIGH"
    assert res.action == "REQUIRE_PREPAYMENT_OR_DEPOSIT"
    assert res.risk_score >= 65.0
    assert "عربون" in res.whatsapp_message_ar
    assert any("PRIOR_RTO_HISTORY" in f for f in res.risk_factors)
    assert any("INCOMPLETE_ADDRESS" in f for f in res.risk_factors)
    assert any("INVALID_OR_UNVERIFIED_PHONE" in f for f in res.risk_factors)


def test_prepaid_order_overrides_cod_risk() -> None:
    order = CodOrder(
        order_id="ORD-504",
        customer_name="منى",
        phone="+201001112233",
        city="Cairo",
        address="المعادي",
        order_value_usd=500.0,
        previous_orders=0,
        payment_method="prepaid",
    )
    res = evaluate_cod_risk(order)
    assert res.risk_band == "LOW"
    assert res.action == "AUTO_APPROVE"
    assert res.risk_score <= 10.0
