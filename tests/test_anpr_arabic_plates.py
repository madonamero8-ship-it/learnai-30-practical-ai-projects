"""Tests for Egyptian, Saudi, UAE, and Qatari ANPR License Plate & Gate Engine."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from learnai_30.anpr_arabic_plates import (
    AccessControlGate,
    ParkingRateProfile,
    calculate_parking_fee,
    parse_arabic_plate,
)


def test_parse_egyptian_plate_arabic_and_indic_digits() -> None:
    p1 = parse_arabic_plate("أ ب ج ١٢٣٤")
    assert p1.is_valid is True
    assert p1.country == "EG"
    assert p1.digits == "1234"
    assert p1.normalized == "EG:ا ب ج-1234"

    p2 = parse_arabic_plate("456 س ص")
    assert p2.is_valid is True
    assert p2.country == "EG"
    assert p2.digits == "456"


def test_parse_saudi_plate_arabic_and_latin_normalize_equivalently() -> None:
    ar_plate = parse_arabic_plate("ب ر ق ٥٠٥٠", country_hint="SA")
    en_plate = parse_arabic_plate("BRG 5050", country_hint="SA")
    assert ar_plate.is_valid is True
    assert en_plate.is_valid is True
    assert ar_plate.country == "SA"
    assert ar_plate.normalized == en_plate.normalized == "SA:BRG-5050"


def test_parse_uae_plates_english_and_arabic() -> None:
    dxb = parse_arabic_plate("DXB A 12345")
    assert dxb.is_valid is True
    assert dxb.country == "AE"
    assert dxb.region_code == "DXB"
    assert dxb.normalized == "AE:DXB-A-12345"

    auh = parse_arabic_plate("أبوظبي 12 98765")
    assert auh.is_valid is True
    assert auh.country == "AE"
    assert auh.region_code == "AUH"
    assert auh.normalized == "AE:AUH-12-98765"


def test_parse_qatar_plates() -> None:
    q1 = parse_arabic_plate("QA 123456")
    assert q1.is_valid is True
    assert q1.country == "QA"
    assert q1.normalized == "QA:123456"

    q2 = parse_arabic_plate("قطر ٤٨٢٩١")
    assert q2.is_valid is True
    assert q2.country == "QA"
    assert q2.normalized == "QA:48291"


def test_invalid_plate_rejected() -> None:
    bad = parse_arabic_plate("INVALID-@@@")
    assert bad.is_valid is False
    assert bad.country == "UNKNOWN"


def test_parking_fee_grace_period_hourly_and_daily_cap() -> None:
    plate = parse_arabic_plate("DXB B 7777")
    tariff = ParkingRateProfile(currency="AED", grace_period_minutes=15, hourly_rate=10.0, daily_cap=60.0)
    t0 = datetime(2026, 12, 13, 10, 0, 0)

    grace = calculate_parking_fee(plate, t0, t0 + timedelta(minutes=12), tariff)
    assert grace.within_grace_period is True
    assert grace.total_fee == 0.0

    three_hrs = calculate_parking_fee(plate, t0, t0 + timedelta(hours=2, minutes=15), tariff)
    assert three_hrs.billable_hours == 3
    assert three_hrs.total_fee == 30.0

    capped = calculate_parking_fee(plate, t0, t0 + timedelta(hours=10), tariff)
    assert capped.total_fee == 60.0  # hits daily cap

    with pytest.raises(ValueError):
        calculate_parking_fee(plate, t0, t0 - timedelta(minutes=5), tariff)


def test_access_control_gate_decisions() -> None:
    gate = AccessControlGate(
        vip_list=[("DXB A 1001", "AE")],
        whitelist=[("ب ر ق 5050", "SA")],
        blacklist=[("QA 999999", "QA")],
        allow_visitors=True,
    )
    assert gate.evaluate_access("دبي A 1001").decision_code == "ALLOW_VIP"
    assert gate.evaluate_access("BRG 5050", country_hint="SA").decision_code == "ALLOW_WHITELIST"
    denied_black = gate.evaluate_access("QA 999999")
    assert denied_black.allowed is False
    assert denied_black.decision_code == "DENY_BLACKLIST"

    visitor = gate.evaluate_access("أ ب ج 1234")
    assert visitor.allowed is True
    assert visitor.decision_code == "ALLOW_VISITOR_TICKET"

    invalid = gate.evaluate_access("???")
    assert invalid.allowed is False
    assert invalid.decision_code == "DENY_INVALID_PLATE"
