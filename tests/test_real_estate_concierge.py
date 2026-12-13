"""Tests for Egypt & GCC Real Estate Concierge & Mortgage/Installment Engine."""

from __future__ import annotations

import pytest

from learnai_30.real_estate_concierge import (
    DEFAULT_MENA_LISTINGS,
    BuyerLead,
    build_crm_webhook_payload,
    calculate_payment_plan,
    match_properties,
)


def test_developer_zero_interest_installment_plan() -> None:
    plan = calculate_payment_plan(
        property_price=10_000_000.0,
        down_payment_pct=10.0,
        tenure_years=10,
        annual_interest_rate_pct=0.0,
        currency="EGP",
        financing_mode="developer_installment",
    )
    assert plan.down_payment_amount == pytest.approx(1_000_000.0)
    assert plan.financed_amount == pytest.approx(9_000_000.0)
    assert plan.total_months == 120
    assert plan.monthly_payment == pytest.approx(75_000.0)
    assert plan.quarterly_payment == pytest.approx(225_000.0)
    assert plan.total_interest == pytest.approx(0.0)


def test_amortized_mortgage_plan_math() -> None:
    # 1,000,000 SAR, 20% down => 800,000 financed at 6% APR over 20 years (240 months)
    plan = calculate_payment_plan(
        property_price=1_000_000.0,
        down_payment_pct=20.0,
        tenure_years=20,
        annual_interest_rate_pct=6.0,
        currency="SAR",
        financing_mode="mortgage",
    )
    # Standard amortization: 800000 * 0.005 * 1.005^240 / (1.005^240 - 1) ≈ 5731.45
    assert plan.financed_amount == pytest.approx(800_000.0)
    assert plan.monthly_payment == pytest.approx(5731.45, abs=0.5)
    assert plan.total_interest > 500_000.0
    assert plan.total_payable == pytest.approx(plan.property_price + plan.total_interest, abs=1.0)


def test_match_properties_egypt_and_gcc_isolation() -> None:
    egypt_lead = BuyerLead(
        lead_id="LD-EG-01",
        full_name="كريم محمود",
        phone="+201012345678",
        email="karim@example.com",
        country="EG",
        preferred_cities=("New Cairo", "Cairo"),
        property_type="apartment",
        min_bedrooms=3,
        max_budget=10_000_000.0,
        currency="EGP",
        down_payment_pct=15.0,
        tenure_years=8,
    )
    matches = match_properties(egypt_lead, DEFAULT_MENA_LISTINGS)
    assert len(matches) == 1
    assert matches[0].listing.listing_id == "EG-NC-101"
    assert matches[0].match_score >= 90.0
    assert matches[0].payment_plan.currency == "EGP"

    sa_lead = BuyerLead(
        lead_id="LD-SA-02",
        full_name="فهد العتيبي",
        phone="+966501234567",
        email="fahad@example.sa",
        country="SA",
        preferred_cities=("Riyadh",),
        property_type="apartment",
        min_bedrooms=3,
        max_budget=1_500_000.0,
        currency="SAR",
        down_payment_pct=20.0,
        tenure_years=15,
        annual_interest_rate_pct=5.5,
        financing_mode="mortgage",
    )
    sa_matches = match_properties(sa_lead, DEFAULT_MENA_LISTINGS)
    assert len(sa_matches) == 1
    assert sa_matches[0].listing.listing_id == "SA-RUH-301"


def test_build_crm_webhook_payload_hot_and_nurture() -> None:
    lead = BuyerLead(
        lead_id="LD-AE-09",
        full_name="Nadia Al-Mansoori",
        phone="+971509876543",
        email="nadia@example.ae",
        country="AE",
        preferred_cities=("Dubai",),
        property_type="apartment",
        min_bedrooms=2,
        max_budget=2_500_000.0,
        currency="AED",
        down_payment_pct=20.0,
        tenure_years=10,
    )
    matches = match_properties(lead, DEFAULT_MENA_LISTINGS)
    payload = build_crm_webhook_payload(lead, matches)
    assert payload["event"] == "real_estate.lead_matched"
    assert payload["lead"]["tier"] == "HOT"
    assert payload["matched_count"] == 1
    assert payload["recommendations"][0]["listing_id"] == "AE-DXB-401"

    empty_payload = build_crm_webhook_payload(lead, [])
    assert empty_payload["lead"]["tier"] == "NURTURE"
    assert empty_payload["matched_count"] == 0


def test_payment_plan_invalid_inputs_raise() -> None:
    with pytest.raises(ValueError):
        calculate_payment_plan(0, 10, 5)
    with pytest.raises(ValueError):
        calculate_payment_plan(1_000_000, 100, 5)
    with pytest.raises(ValueError):
        calculate_payment_plan(1_000_000, 10, 0)
