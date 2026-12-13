"""Arabic & GCC Automatic Number Plate Recognition (ANPR) Parser & Gate Engine.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Features:
- Regex validator & normalizer for Egyptian (EG), Saudi (SA), UAE (AE), and
  Qatari (QA) vehicle license plates (handles Arabic-Indic digits & bilingual
  letter mappings).
- Smart parking duration & fee calculator (grace period, hourly billing, daily cap).
- Gate access-control decision engine (VIP, Whitelist, Visitor Ticket, Blacklist).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

_ARABIC_DIGITS_MAP = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

# Valid Egyptian plate letters (17 official standardized Arabic letters)
_EG_LETTERS = "أابجدرسصطعهقكلمنوىي"
# Official Saudi plate letter bilingual mapping (17 standardized pairs)
SAUDI_AR_TO_LATIN: dict[str, str] = {
    "أ": "A",
    "ا": "A",
    "ب": "B",
    "ح": "J",
    "د": "D",
    "ر": "R",
    "س": "S",
    "ص": "X",
    "ط": "T",
    "ع": "E",
    "ق": "G",
    "ك": "K",
    "ل": "L",
    "م": "Z",
    "ن": "N",
    "ه": "H",
    "و": "U",
    "ى": "V",
    "ي": "V",
}
_SA_LATIN_SET = set(SAUDI_AR_TO_LATIN.values())

_UAE_EMIRATES: dict[str, str] = {
    "DXB": "DXB",
    "DUBAI": "DXB",
    "دبي": "DXB",
    "AUH": "AUH",
    "ABUDHABI": "AUH",
    "أبوظبي": "AUH",
    "ابوظبي": "AUH",
    "SHJ": "SHJ",
    "SHARJAH": "SHJ",
    "الشارقة": "SHJ",
    "الشارقه": "SHJ",
    "AJM": "AJM",
    "عجمان": "AJM",
    "RAK": "RAK",
    "FUJ": "FUJ",
    "UAQ": "UAQ",
}

_UAE_RE = re.compile(
    r"^(DXB|DUBAI|AUH|ABUDHABI|SHJ|SHARJAH|AJM|RAK|FUJ|UAQ|دبي|أبوظبي|ابوظبي|الشارقة|الشارقه|عجمان)\s+([A-Z]{1,2}|\d{1,2})\s+(\d{1,5})$",
    re.IGNORECASE,
)
_QATAR_RE = re.compile(r"^(?:QA|QATAR|قطر)[\s\-]+(\d{4,6})$", re.IGNORECASE)
_SA_LATIN_RE = re.compile(r"^([A-Z])\s*([A-Z])\s*([A-Z])[\s\-]+(\d{1,4})$", re.IGNORECASE)
_SA_PREFIX_RE = re.compile(r"^(?:SA|KSA|السعودية|السعوديه)[\s\-]+(.+)$", re.IGNORECASE)
_EG_PREFIX_RE = re.compile(r"^(?:EG|EGYPT|مصر)[\s\-]+(.+)$", re.IGNORECASE)


@dataclass(frozen=True)
class ParsedPlate:
    """Normalized vehicle plate parse result."""

    raw: str
    normalized: str
    country: str  # EG | SA | AE | QA | UNKNOWN
    letters: str
    digits: str
    region_code: str
    is_valid: bool
    error: str | None = None


@dataclass(frozen=True)
class ParkingRateProfile:
    """Configurable smart-parking fee tariff."""

    currency: str = "EGP"
    grace_period_minutes: int = 15
    hourly_rate: float = 20.0
    daily_cap: float = 150.0


@dataclass(frozen=True)
class ParkingFeeResult:
    """Calculated parking duration and fee breakdown."""

    plate_normalized: str
    duration_minutes: int
    billable_hours: int
    total_fee: float
    currency: str
    within_grace_period: bool


@dataclass(frozen=True)
class AccessDecision:
    """Smart gate authorization decision for an incoming vehicle plate."""

    allowed: bool
    decision_code: str  # ALLOW_VIP | ALLOW_WHITELIST | ALLOW_VISITOR_TICKET | DENY_BLACKLIST | DENY_INVALID_PLATE
    reason: str
    plate: ParsedPlate


def _clean_plate_text(raw: str) -> str:
    text = raw.translate(_ARABIC_DIGITS_MAP)
    text = re.sub(r"[\u0640\u064B-\u065F]", "", text)
    text = re.sub(r"[|_]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_egypt_body(raw: str, body: str) -> ParsedPlate | None:
    """Parse Egypt plate: 2-3 Arabic letters + 3-4 digits (order-flexible)."""
    m1 = re.match(rf"^([{_EG_LETTERS}](?:\s*[{_EG_LETTERS}]){{1,2}})[\s\-]+(\d{{3,4}})$", body)
    m2 = re.match(rf"^(\d{{3,4}})[\s\-]+([{_EG_LETTERS}](?:\s*[{_EG_LETTERS}]){{1,2}})$", body)
    match = m1 or m2
    if not match:
        return None
    letters_raw = match.group(1) if m1 else match.group(2)
    digits = match.group(2) if m1 else match.group(1)
    letters = re.sub(r"\s+", "", letters_raw).replace("أ", "ا").replace("ي", "ى")
    if len(letters) not in (2, 3):
        return None
    spaced = " ".join(letters)
    return ParsedPlate(
        raw=raw,
        normalized=f"EG:{spaced}-{digits}",
        country="EG",
        letters=letters,
        digits=digits,
        region_code="EGY",
        is_valid=True,
    )


def _parse_saudi_body(raw: str, body: str) -> ParsedPlate | None:
    """Parse Saudi plate: 3 official Arabic or Latin letters + 1-4 digits."""
    # Latin format e.g. "A B J 1234" or "BRG 5050"
    m_lat = _SA_LATIN_RE.match(body.upper())
    if m_lat:
        l1, l2, l3, digits = m_lat.group(1), m_lat.group(2), m_lat.group(3), m_lat.group(4)
        if {l1, l2, l3}.issubset(_SA_LATIN_SET):
            letters = f"{l1}{l2}{l3}"
            return ParsedPlate(
                raw=raw,
                normalized=f"SA:{letters}-{digits}",
                country="SA",
                letters=letters,
                digits=digits,
                region_code="KSA",
                is_valid=True,
            )
        return None

    # Arabic 3-letter Saudi plate mapped to official Latin equivalent
    sa_chars = "".join(SAUDI_AR_TO_LATIN.keys())
    m_ar = re.match(rf"^([{sa_chars}])\s*([{sa_chars}])\s*([{sa_chars}])[\s\-]+(\d{{1,4}})$", body)
    if m_ar:
        l1, l2, l3, digits = m_ar.groups()
        latin = SAUDI_AR_TO_LATIN[l1] + SAUDI_AR_TO_LATIN[l2] + SAUDI_AR_TO_LATIN[l3]
        return ParsedPlate(
            raw=raw,
            normalized=f"SA:{latin}-{digits}",
            country="SA",
            letters=latin,
            digits=digits,
            region_code="KSA",
            is_valid=True,
        )
    return None


def parse_arabic_plate(raw_plate: str, country_hint: str | None = None) -> ParsedPlate:
    """Validate and normalize Egyptian, Saudi, UAE, or Qatari license plates."""
    cleaned = _clean_plate_text(raw_plate)
    hint = (country_hint or "").strip().upper()

    # 1. Explicit UAE format
    if hint in ("", "AE", "UAE"):
        m_uae = _UAE_RE.match(cleaned)
        if m_uae:
            emirate_raw, cat, digits = m_uae.groups()
            emirate = _UAE_EMIRATES[emirate_raw.upper()] if emirate_raw.upper() in _UAE_EMIRATES else _UAE_EMIRATES[emirate_raw]
            cat_norm = cat.upper()
            return ParsedPlate(
                raw=raw_plate,
                normalized=f"AE:{emirate}-{cat_norm}-{digits}",
                country="AE",
                letters=cat_norm if cat_norm.isalpha() else "",
                digits=digits,
                region_code=emirate,
                is_valid=True,
            )

    # 2. Explicit Qatar format
    if hint in ("", "QA", "QATAR"):
        m_qa = _QATAR_RE.match(cleaned)
        if m_qa:
            digits = m_qa.group(1)
            return ParsedPlate(
                raw=raw_plate,
                normalized=f"QA:{digits}",
                country="QA",
                letters="",
                digits=digits,
                region_code="QAT",
                is_valid=True,
            )
        if hint in ("QA", "QATAR") and re.fullmatch(r"\d{4,6}", cleaned):
            return ParsedPlate(
                raw=raw_plate,
                normalized=f"QA:{cleaned}",
                country="QA",
                letters="",
                digits=cleaned,
                region_code="QAT",
                is_valid=True,
            )

    # 3. Explicit SA or EG prefix
    m_sa_pref = _SA_PREFIX_RE.match(cleaned)
    if m_sa_pref:
        parsed = _parse_saudi_body(raw_plate, m_sa_pref.group(1))
        if parsed:
            return parsed

    m_eg_pref = _EG_PREFIX_RE.match(cleaned)
    if m_eg_pref:
        parsed = _parse_egypt_body(raw_plate, m_eg_pref.group(1))
        if parsed:
            return parsed

    # 4. Hint-driven SA or EG parsing
    if hint in ("SA", "KSA"):
        parsed = _parse_saudi_body(raw_plate, cleaned)
        if parsed:
            return parsed
    elif hint in ("EG", "EGYPT"):
        parsed = _parse_egypt_body(raw_plate, cleaned)
        if parsed:
            return parsed
    else:
        # Unhinted: Latin 3-letter plates -> SA; Arabic plates -> EG first (2-3 letters + 3-4 digits), else SA
        if re.search(r"[A-Za-z]", cleaned):
            parsed = _parse_saudi_body(raw_plate, cleaned)
            if parsed:
                return parsed
        else:
            parsed = _parse_egypt_body(raw_plate, cleaned)
            if parsed:
                return parsed
            parsed = _parse_saudi_body(raw_plate, cleaned)
            if parsed:
                return parsed

    return ParsedPlate(
        raw=raw_plate,
        normalized="",
        country="UNKNOWN",
        letters="",
        digits="",
        region_code="",
        is_valid=False,
        error=f"Unrecognized or invalid MENA license plate format: '{raw_plate}'",
    )


def calculate_parking_fee(
    plate: ParsedPlate,
    entry_time: datetime,
    exit_time: datetime,
    tariff: ParkingRateProfile | None = None,
) -> ParkingFeeResult:
    """Compute parking duration and total fee with grace period & daily cap."""
    if exit_time < entry_time:
        raise ValueError("exit_time cannot be earlier than entry_time")

    profile = tariff or ParkingRateProfile()
    duration_minutes = int(math.ceil((exit_time - entry_time).total_seconds() / 60.0))

    if duration_minutes <= profile.grace_period_minutes:
        return ParkingFeeResult(
            plate_normalized=plate.normalized or plate.raw,
            duration_minutes=duration_minutes,
            billable_hours=0,
            total_fee=0.0,
            currency=profile.currency,
            within_grace_period=True,
        )

    billable_hours = int(math.ceil(duration_minutes / 60.0))
    full_days, rem_hours = divmod(billable_hours, 24)
    day_fee = full_days * profile.daily_cap
    rem_fee = min(rem_hours * profile.hourly_rate, profile.daily_cap)
    total_fee = round(day_fee + rem_fee, 2)

    return ParkingFeeResult(
        plate_normalized=plate.normalized or plate.raw,
        duration_minutes=duration_minutes,
        billable_hours=billable_hours,
        total_fee=total_fee,
        currency=profile.currency,
        within_grace_period=False,
    )


class AccessControlGate:
    """Whitelist/VIP/Blacklist ANPR gate authorization engine."""

    def __init__(
        self,
        whitelist: Iterable[tuple[str, str | None]] = (),
        vip_list: Iterable[tuple[str, str | None]] = (),
        blacklist: Iterable[tuple[str, str | None]] = (),
        allow_visitors: bool = True,
    ) -> None:
        self.allow_visitors = allow_visitors
        self._whitelist: set[str] = {
            parse_arabic_plate(p, hint).normalized
            for p, hint in whitelist
            if parse_arabic_plate(p, hint).is_valid
        }
        self._vip: set[str] = {
            parse_arabic_plate(p, hint).normalized
            for p, hint in vip_list
            if parse_arabic_plate(p, hint).is_valid
        }
        self._blacklist: set[str] = {
            parse_arabic_plate(p, hint).normalized
            for p, hint in blacklist
            if parse_arabic_plate(p, hint).is_valid
        }

    def evaluate_access(self, raw_plate: str, country_hint: str | None = None) -> AccessDecision:
        """Authorize or deny gate opening based on normalized ANPR reading."""
        parsed = parse_arabic_plate(raw_plate, country_hint=country_hint)
        if not parsed.is_valid:
            return AccessDecision(
                allowed=False,
                decision_code="DENY_INVALID_PLATE",
                reason=parsed.error or "Plate failed format validation",
                plate=parsed,
            )

        if parsed.normalized in self._blacklist:
            return AccessDecision(
                allowed=False,
                decision_code="DENY_BLACKLIST",
                reason="Vehicle is on the security watchlist; escalate to gate officer.",
                plate=parsed,
            )

        if parsed.normalized in self._vip:
            return AccessDecision(
                allowed=True,
                decision_code="ALLOW_VIP",
                reason="VIP vehicle recognized; barrier opened automatically (fee waived).",
                plate=parsed,
            )

        if parsed.normalized in self._whitelist:
            return AccessDecision(
                allowed=True,
                decision_code="ALLOW_WHITELIST",
                reason="Authorized resident/employee vehicle; barrier opened.",
                plate=parsed,
            )

        if self.allow_visitors:
            return AccessDecision(
                allowed=True,
                decision_code="ALLOW_VISITOR_TICKET",
                reason="Valid plate; visitor parking session started.",
                plate=parsed,
            )

        return AccessDecision(
            allowed=False,
            decision_code="DENY_NOT_WHITELISTED",
            reason="Restricted facility: visitor entry disabled.",
            plate=parsed,
        )
