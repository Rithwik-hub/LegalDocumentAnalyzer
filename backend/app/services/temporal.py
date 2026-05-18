"""Temporal Risk Module - extracts time-bound obligations and computes risk timeline."""
import re
from typing import List, Dict
from datetime import datetime, timedelta


def extract_temporal_risks(text: str, risk_results: List[Dict]) -> List[Dict]:
    """Extract temporal events and compute risk timeline."""
    timeline = []

    text_lower = text.lower()

    # Detect auto-renewal
    auto_renewal = re.search(
        r'(?:auto(?:matically)?[\s-]*renew|shall renew|will renew).*?(?:(\d+)|one|two|three)\s*(?:\(\d+\)\s*)?(year|month|day)',
        text_lower
    )
    if auto_renewal:
        duration = auto_renewal.group(1) or "1"
        unit = auto_renewal.group(2)
        timeline.append({
            "event": f"Auto-renewal: contract renews for {duration} {unit}(s) if not terminated",
            "risk_type": "commitment_escalation",
            "risk_delta": 15,
            "severity": "high",
            "context": _get_context(text, auto_renewal.start(), auto_renewal.end()),
        })

    # Detect notice periods
    notice_match = re.search(
        r'(\d+)\s*(day|month|week)s?\s*(?:prior\s+)?(?:written\s+)?notice',
        text_lower
    )
    if notice_match:
        timeline.append({
            "event": f"Notice deadline: {notice_match.group(1)} {notice_match.group(2)}(s) notice required before termination",
            "risk_type": "deadline",
            "risk_delta": 10,
            "severity": "medium",
            "context": _get_context(text, notice_match.start(), notice_match.end()),
        })

    # Detect liability caps with expiry
    cap_expiry = re.search(
        r'(?:limitation|cap|limit).*?(?:expire|end|cease|terminate).*?(\d+)\s*(year|month)',
        text_lower
    )
    if cap_expiry:
        timeline.append({
            "event": f"Liability cap expires after {cap_expiry.group(1)} {cap_expiry.group(2)}(s) — exposure becomes unlimited",
            "risk_type": "protection_expiry",
            "risk_delta": 25,
            "severity": "critical",
            "context": _get_context(text, cap_expiry.start(), cap_expiry.end()),
        })

    # Detect performance guarantee periods
    guarantee = re.search(
        r'(?:guarantee|warranty|performance)\s*(?:period|obligation).*?(\d+)\s*(year|month|day)',
        text_lower
    )
    if guarantee:
        timeline.append({
            "event": f"Guarantee period: {guarantee.group(1)} {guarantee.group(2)}(s) of performance obligation",
            "risk_type": "obligation_period",
            "risk_delta": 8,
            "severity": "medium",
            "context": _get_context(text, guarantee.start(), guarantee.end()),
        })

    # Detect surviving obligations
    survival = re.search(
        r'(?:surviv|survive|surviving).*?(?:terminat|expir).*?(\d+)\s*(year|month)',
        text_lower
    )
    if survival:
        timeline.append({
            "event": f"Surviving obligations: {survival.group(1)} {survival.group(2)}(s) after termination",
            "risk_type": "post_termination",
            "risk_delta": 12,
            "severity": "medium",
            "context": _get_context(text, survival.start(), survival.end()),
        })

    # Detect indefinite obligations (survive indefinitely / continue indefinitely)
    indefinite = re.search(
        r'(?:surviv|continu|remain).*?(?:indefinite|perpetual|in perpetuity)',
        text_lower
    )
    if indefinite:
        timeline.append({
            "event": "Indefinite obligation: survives termination without time limit",
            "risk_type": "perpetual_obligation",
            "risk_delta": 20,
            "severity": "critical",
            "context": _get_context(text, indefinite.start(), indefinite.end()),
        })

    # Detect penalty/escalation clauses
    penalty = re.search(
        r'(?:penalty|liquidated damages|late fee|interest).*?(\d+(?:\.\d+)?)\s*%',
        text_lower
    )
    if penalty:
        timeline.append({
            "event": f"Financial penalty: {penalty.group(1)}% applied for non-compliance",
            "risk_type": "financial_escalation",
            "risk_delta": 18,
            "severity": "high",
            "context": _get_context(text, penalty.start(), penalty.end()),
        })

    # Detect non-compete duration
    non_compete_duration = re.search(
        r'(?:non[\s-]*compete|shall not compete|restrict).*?(\d+)\s*(year|month)',
        text_lower
    )
    if non_compete_duration:
        timeline.append({
            "event": f"Non-compete restriction: {non_compete_duration.group(1)} {non_compete_duration.group(2)}(s) post-termination",
            "risk_type": "restriction_period",
            "risk_delta": 10,
            "severity": "medium",
            "context": _get_context(text, non_compete_duration.start(), non_compete_duration.end()),
        })

    # Sort by risk_delta (most impactful first)
    timeline.sort(key=lambda x: x["risk_delta"], reverse=True)

    # Add cumulative risk score
    cumulative = 0
    for event in timeline:
        cumulative += event["risk_delta"]
        event["cumulative_risk"] = cumulative

    return timeline


def _get_context(text: str, start: int, end: int, window: int = 100) -> str:
    """Get surrounding context for a match."""
    ctx_start = max(0, start - window)
    ctx_end = min(len(text), end + window)
    return text[ctx_start:ctx_end].strip()
