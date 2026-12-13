"""Egypt & GCC Real Estate Property Matcher, Payment Calculator & CRM Builder.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Features:
- Multi-market Egypt & GCC property catalog matcher (New Cairo, Sheikh Zayed,
  Riyadh, Dubai, Doha) with budget, bedroom, city, and delivery scoring.
- Exact monthly & quarterly payment calculator supporting both 0% developer
  installment plans and standard amortized bank mortgages.
- Structured CRM webhook payload builder ready for HubSpot / Pipedrive / n8n.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Sequence


@dataclass(frozen=True)
class PropertyListing:
    """Egypt or GCC residential/commercial property listing."""

    listing_id: str
    title: str
    country: str  # EG | SA | AE | QA
    city: str
    district: str
    property_type: str  # apartment | villa | townhouse | office | chalet
    bedrooms: int
    area_sqm: float
    price: float
    currency: str  # EGP | SAR | AED | QAR
    delivery_status: str = "ready"  # ready | off_plan
    amenities: tuple[str, ...] = ()


@dataclass(frozen=True)
class BuyerLead:
    """Incoming real estate buyer inquiry."""

    lead_id: str
    full_name: str
    phone: str
    email: str
    country: str
    preferred_cities: tuple[str, ...]
    property_type: str
    min_bedrooms: int
    max_budget: float
    currency: str
    down_payment_pct: float = 15.0
    tenure_years: int = 8
    annual_interest_rate_pct: float = 0.0
    financing_mode: str = "developer_installment"  # developer_installment | mortgage
    delivery_preference: str = "any"  # any | ready | off_plan


@dataclass(frozen=True)
class PaymentPlan:
    """Computed down payment, monthly/quarterly installments, and total cost."""

    property_price: float
    currency: str
    financing_mode: str
    down_payment_pct: float
    down_payment_amount: float
    financed_amount: float
    tenure_years: int
    total_months: int
    annual_interest_rate_pct: float
    monthly_payment: float
    quarterly_payment: float
    total_payable: float
    total_interest: float


@dataclass(frozen=True)
class PropertyMatch:
    """Ranked property recommendation paired with a computed payment plan."""

    listing: PropertyListing
    match_score: float  # 0.0 .. 100.0
    match_reasons: tuple[str, ...]
    payment_plan: PaymentPlan


DEFAULT_MENA_LISTINGS: tuple[PropertyListing, ...] = (
    PropertyListing(
        listing_id="EG-NC-101",
        title="3BR Garden Residence — Fifth Settlement",
        country="EG",
        city="Cairo",
        district="New Cairo",
        property_type="apartment",
        bedrooms=3,
        area_sqm=185.0,
        price=9_500_000.0,
        currency="EGP",
        delivery_status="off_plan",
        amenities=("clubhouse", "underground_parking", "security_24_7"),
    ),
    PropertyListing(
        listing_id="EG-SZ-204",
        title="Standalone Smart Villa — New Zayed",
        country="EG",
        city="Giza",
        district="Sheikh Zayed",
        property_type="villa",
        bedrooms=4,
        area_sqm=310.0,
        price=19_200_000.0,
        currency="EGP",
        delivery_status="ready",
        amenities=("private_garden", "smart_home", "clubhouse"),
    ),
    PropertyListing(
        listing_id="SA-RUH-301",
        title="Modern 3BR Apartment — Al Malqa",
        country="SA",
        city="Riyadh",
        district="Al Malqa",
        property_type="apartment",
        bedrooms=3,
        area_sqm=175.0,
        price=1_450_000.0,
        currency="SAR",
        delivery_status="ready",
        amenities=("metro_access", "smart_locks", "gym"),
    ),
    PropertyListing(
        listing_id="AE-DXB-401",
        title="2BR Marina View Suite — Dubai Creek Harbour",
        country="AE",
        city="Dubai",
        district="Dubai Creek Harbour",
        property_type="apartment",
        bedrooms=2,
        area_sqm=128.0,
        price=2_350_000.0,
        currency="AED",
        delivery_status="off_plan",
        amenities=("waterfront", "infinity_pool", "concierge"),
    ),
    PropertyListing(
        listing_id="QA-DOH-501",
        title="3BR Sea-View Apartment — Lusail Marina",
        country="QA",
        city="Doha",
        district="Lusail",
        property_type="apartment",
        bedrooms=3,
        area_sqm=190.0,
        price=2_150_000.0,
        currency="QAR",
        delivery_status="ready",
        amenities=("sea_view", "concierge", "gym"),
    ),
)


def calculate_payment_plan(
    property_price: float,
    down_payment_pct: float,
    tenure_years: int,
    annual_interest_rate_pct: float = 0.0,
    currency: str = "EGP",
    financing_mode: str = "developer_installment",
) -> PaymentPlan:
    """Compute exact monthly & quarterly installment or amortized mortgage plan."""
    if property_price <= 0:
        raise ValueError("property_price must be > 0")
    if not (0.0 <= down_payment_pct < 100.0):
        raise ValueError("down_payment_pct must be in [0, 100)")
    if tenure_years <= 0:
        raise ValueError("tenure_years must be > 0")
    if annual_interest_rate_pct < 0:
        raise ValueError("annual_interest_rate_pct must be >= 0")

    down_payment = round(property_price * (down_payment_pct / 100.0), 2)
    principal = round(property_price - down_payment, 2)
    months = tenure_years * 12

    effective_rate = 0.0 if financing_mode == "developer_installment" and annual_interest_rate_pct == 0.0 else annual_interest_rate_pct

    if effective_rate == 0.0:
        monthly = principal / months
    else:
        r = (effective_rate / 100.0) / 12.0
        factor = (1.0 + r) ** months
        monthly = principal * (r * factor) / (factor - 1.0)

    monthly_rounded = round(monthly, 2)
    quarterly_rounded = round(monthly * 3.0, 2)
    total_installments = round(monthly * months, 2)
    total_payable = round(down_payment + total_installments, 2)
    total_interest = round(max(total_payable - property_price, 0.0), 2)

    return PaymentPlan(
        property_price=round(property_price, 2),
        currency=currency,
        financing_mode=financing_mode,
        down_payment_pct=down_payment_pct,
        down_payment_amount=down_payment,
        financed_amount=principal,
        tenure_years=tenure_years,
        total_months=months,
        annual_interest_rate_pct=effective_rate,
        monthly_payment=monthly_rounded,
        quarterly_payment=quarterly_rounded,
        total_payable=total_payable,
        total_interest=total_interest,
    )


def match_properties(
    lead: BuyerLead,
    listings: Sequence[PropertyListing] = DEFAULT_MENA_LISTINGS,
    top_k: int = 3,
    budget_stretch_pct: float = 12.0,
) -> list[PropertyMatch]:
    """Rank Egypt & GCC listings for a buyer lead and attach payment plans."""
    preferred_cities_norm = {c.strip().lower() for c in lead.preferred_cities}
    matches: list[PropertyMatch] = []

    for item in listings:
        # Strict country and currency match to prevent meaningless cross-currency comparisons
        if item.country.upper() != lead.country.upper() or item.currency.upper() != lead.currency.upper():
            continue

        max_allowed = lead.max_budget * (1.0 + budget_stretch_pct / 100.0)
        if item.price > max_allowed:
            continue

        score = 0.0
        reasons: list[str] = []

        # 1. Budget alignment (up to 35 pts)
        if item.price <= lead.max_budget:
            score += 35.0
            reasons.append("Within target budget")
        else:
            over_pct = ((item.price - lead.max_budget) / lead.max_budget) * 100.0
            score += max(15.0, 30.0 - over_pct * 1.2)
            reasons.append(f"Within +{over_pct:.1f}% stretch tolerance")

        # 2. City / District match (up to 25 pts)
        if (
            not preferred_cities_norm
            or item.city.lower() in preferred_cities_norm
            or item.district.lower() in preferred_cities_norm
        ):
            score += 25.0
            reasons.append(f"Location match ({item.district}, {item.city})")
        else:
            score += 8.0

        # 3. Property type match (up to 20 pts)
        if lead.property_type.lower() in ("any", item.property_type.lower()):
            score += 20.0
            reasons.append(f"Matches property type ({item.property_type})")

        # 4. Bedroom requirement (up to 12 pts)
        if item.bedrooms >= lead.min_bedrooms:
            score += 12.0
            reasons.append(f"{item.bedrooms} bedrooms meets >= {lead.min_bedrooms} requirement")
        elif item.bedrooms == lead.min_bedrooms - 1:
            score += 4.0

        # 5. Delivery status preference (up to 8 pts)
        if lead.delivery_preference == "any" or item.delivery_status == lead.delivery_preference:
            score += 8.0
            reasons.append(f"Delivery status: {item.delivery_status}")

        plan = calculate_payment_plan(
            property_price=item.price,
            down_payment_pct=lead.down_payment_pct,
            tenure_years=lead.tenure_years,
            annual_interest_rate_pct=lead.annual_interest_rate_pct,
            currency=item.currency,
            financing_mode=lead.financing_mode,
        )
        matches.append(
            PropertyMatch(
                listing=item,
                match_score=round(min(score, 100.0), 1),
                match_reasons=tuple(reasons),
                payment_plan=plan,
            )
        )

    matches.sort(key=lambda m: (m.match_score, -m.listing.price), reverse=True)
    return matches[:top_k]


def build_crm_webhook_payload(
    lead: BuyerLead,
    matches: Sequence[PropertyMatch],
) -> dict[str, Any]:
    """Build a production CRM / n8n webhook payload for real estate follow-up."""
    top_match = matches[0] if matches else None
    if top_match and top_match.match_score >= 80.0 and lead.down_payment_pct >= 10.0:
        lead_tier = "HOT"
    elif top_match:
        lead_tier = "WARM"
    else:
        lead_tier = "NURTURE"

    return {
        "event": "real_estate.lead_matched",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "lead": {
            "lead_id": lead.lead_id,
            "full_name": lead.full_name,
            "phone": lead.phone,
            "email": lead.email,
            "country": lead.country,
            "preferred_cities": list(lead.preferred_cities),
            "max_budget": lead.max_budget,
            "currency": lead.currency,
            "tier": lead_tier,
        },
        "matched_count": len(matches),
        "recommendations": [
            {
                "listing_id": m.listing.listing_id,
                "title": m.listing.title,
                "city": m.listing.city,
                "district": m.listing.district,
                "price": m.listing.price,
                "currency": m.listing.currency,
                "match_score": m.match_score,
                "down_payment": m.payment_plan.down_payment_amount,
                "monthly_payment": m.payment_plan.monthly_payment,
                "quarterly_payment": m.payment_plan.quarterly_payment,
                "financing_mode": m.payment_plan.financing_mode,
            }
            for m in matches
        ],
    }
