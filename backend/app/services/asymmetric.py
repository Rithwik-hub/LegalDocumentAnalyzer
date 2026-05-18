"""Asymmetric Risk Scorer - computes per-party risk profiles."""
import re
from typing import List, Dict


def compute_asymmetric_risk(risk_results: List[Dict], entities: Dict) -> Dict:
    """Compute risk score per party and imbalance metric."""
    parties = entities.get("parties", [])

    if len(parties) < 2:
        parties = [
            {"name": "Party A", "role": "First Party"},
            {"name": "Party B", "role": "Second Party"},
        ]

    party_a = parties[0]
    party_b = parties[1]

    severity_weights = {"critical": 25, "high": 15, "medium": 8, "low": 3}

    party_a_risk = 0
    party_b_risk = 0
    party_a_clauses = []
    party_b_clauses = []

    for result in risk_results:
        if result["category"] == "no_risk":
            continue

        text_lower = result["text"].lower()
        risk_bearer = _identify_risk_bearer(text_lower, party_a, party_b)
        weight = severity_weights.get(result["severity"], 0)

        result["risk_bearer"] = risk_bearer

        if risk_bearer == "party_a":
            party_a_risk += weight
            party_a_clauses.append(result["id"])
        elif risk_bearer == "party_b":
            party_b_risk += weight
            party_b_clauses.append(result["id"])
        else:
            # Shared risk
            party_a_risk += weight * 0.5
            party_b_risk += weight * 0.5

    total_risk = party_a_risk + party_b_risk
    if total_risk == 0:
        imbalance = 0.0
    else:
        imbalance = round(abs(party_a_risk - party_b_risk) / total_risk, 2)

    return {
        "party_a": {
            "name": party_a["name"],
            "role": party_a["role"],
            "risk_score": round(party_a_risk),
            "risky_clauses": party_a_clauses,
            "obligations": len(party_a_clauses),
        },
        "party_b": {
            "name": party_b["name"],
            "role": party_b["role"],
            "risk_score": round(party_b_risk),
            "risky_clauses": party_b_clauses,
            "obligations": len(party_b_clauses),
        },
        "imbalance_score": imbalance,
        "imbalance_description": _describe_imbalance(imbalance, party_a["name"], party_b["name"]),
    }


def _identify_risk_bearer(text: str, party_a: Dict, party_b: Dict) -> str:
    """Determine which party bears the risk in a clause using dependency patterns."""
    # Look for obligation patterns and match to parties
    obligation_patterns = [
        (r"(?:contractor|vendor|provider|consultant|licensee|employee)\s+shall",  "party_b"),
        (r"(?:client|company|employer|licensor)\s+shall", "party_a"),
        (r"(?:contractor|vendor|provider|consultant|licensee|employee)\s+(?:is|will be)\s+(?:liable|responsible)", "party_b"),
        (r"(?:client|company|employer|licensor)\s+(?:is|will be)\s+(?:liable|responsible)", "party_a"),
        (r"(?:contractor|vendor|provider|consultant|licensee|employee)\s+(?:shall|agrees to)\s+indemnify", "party_b"),
        (r"(?:client|company|employer|licensor)\s+(?:shall|agrees to)\s+indemnify", "party_a"),
        (r"(?:client|company|employer|licensor)\s+may\s+terminate", "party_b"),  # party_b bears termination risk
        (r"(?:contractor|vendor|provider|consultant|licensee|employee)\s+may\s+terminate", "party_a"),
    ]

    # Also check for party names directly
    a_name = party_a["name"].lower()
    b_name = party_b["name"].lower()
    a_role = party_a["role"].lower()
    b_role = party_b["role"].lower()

    for pattern, bearer in obligation_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return bearer

    # Check party names for obligation signals
    b_obligation_signals = [
        f"{b_name} shall", f"{b_name} agrees", f"{b_name} must",
        f"{b_name} acknowledges", f"{b_role} shall", f"{b_role} agrees",
    ]
    a_obligation_signals = [
        f"{a_name} shall", f"{a_name} agrees", f"{a_name} must",
        f"{a_name} acknowledges", f"{a_role} shall", f"{a_role} agrees",
    ]

    b_hits = sum(1 for s in b_obligation_signals if s in text)
    a_hits = sum(1 for s in a_obligation_signals if s in text)

    # "Party X shall indemnify/pay/reimburse" = X bears risk
    if f"{b_name} shall indemnify" in text or f"{b_name} shall reimburse" in text or f"{b_name} shall pay" in text:
        return "party_b"
    if f"{a_name} shall indemnify" in text or f"{a_name} shall reimburse" in text or f"{a_name} shall pay" in text:
        return "party_a"

    # If one party "may terminate" — the OTHER party bears risk
    a_may_terminate = f"{a_name} may terminate" in text or f"{a_role} may terminate" in text
    b_may_terminate = f"{b_name} may terminate" in text or f"{b_role} may terminate" in text
    if a_may_terminate and not b_may_terminate:
        return "party_b"
    if b_may_terminate and not a_may_terminate:
        return "party_a"

    # General obligation count
    if b_hits > a_hits:
        return "party_b"
    elif a_hits > b_hits:
        return "party_a"

    return "shared"


def _describe_imbalance(score: float, name_a: str, name_b: str) -> str:
    if score < 0.2:
        return "Contract terms are relatively balanced between parties."
    elif score < 0.4:
        return "Slight imbalance in risk distribution."
    elif score < 0.6:
        return f"Moderate imbalance — one party bears significantly more risk."
    elif score < 0.8:
        return f"Significant imbalance — contract is substantially one-sided."
    else:
        return f"Critical imbalance — contract is heavily one-sided. Legal review strongly recommended."
