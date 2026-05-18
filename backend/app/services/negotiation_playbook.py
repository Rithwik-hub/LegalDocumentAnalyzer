"""
Negotiation Playbook Generator — produces actionable negotiation strategies for risky clauses.
Rule-based, no API keys required.
"""
from typing import Dict, List

# Industry benchmarks for comparison
INDUSTRY_BENCHMARKS = {
    "liability": {
        "standard": "1x-2x annual contract value",
        "aggressive": "Unlimited or 10x+ contract value",
        "conservative": "Direct damages only, capped at fees paid",
    },
    "indemnity": {
        "standard": "Mutual, limited to third-party claims from breach/negligence",
        "aggressive": "One-sided, covers all claims including first-party",
        "conservative": "Mutual, capped at insurance coverage",
    },
    "termination": {
        "standard": "Mutual, 30-60 day notice for convenience, 15-30 day cure for cause",
        "aggressive": "One-sided immediate termination without cause or cure",
        "conservative": "Mutual with 90-day notice and 60-day cure period",
    },
    "ip_risk": {
        "standard": "Assignment of paid deliverables only, background IP retained",
        "aggressive": "All IP created during engagement assigned, including unrelated",
        "conservative": "License granted, no assignment; creator retains ownership",
    },
    "non_compete": {
        "standard": "6-12 months, narrowly defined, specific geography",
        "aggressive": "3-5 years, broadly defined, nationwide/global",
        "conservative": "Non-solicitation only, 6 months, existing clients",
    },
    "confidentiality": {
        "standard": "Mutual, 2-3 years, standard exclusions, marking required",
        "aggressive": "One-sided, perpetual, broad definition, no exclusions",
        "conservative": "Mutual, 1-2 years, narrow definition, clear carve-outs",
    },
}

# Severity-specific language
SEVERITY_CONTEXT = {
    "critical": {
        "urgency": "This clause poses severe risk and should be renegotiated before signing.",
        "leverage": "Walk away if this cannot be modified — the risk is disproportionate.",
        "tone": "firm and direct",
    },
    "high": {
        "urgency": "This clause significantly favors the other party and should be addressed.",
        "leverage": "Push back firmly — most counterparties will negotiate on this.",
        "tone": "assertive but collaborative",
    },
    "medium": {
        "urgency": "This clause has some imbalance but may be acceptable depending on deal value.",
        "leverage": "Propose changes as 'standard market terms' — easy win in negotiation.",
        "tone": "professional and reasonable",
    },
    "low": {
        "urgency": "Minor concern — address if time permits but not a deal-breaker.",
        "leverage": "Bundle with other requests as a package of 'cleanup items'.",
        "tone": "collaborative",
    },
}

# Playbook entries per category
PLAYBOOK_DATABASE = {
    "liability": {
        "why_problematic": [
            "Exposes you to potentially unlimited financial loss",
            "Creates asymmetric risk — one party bears disproportionate exposure",
            "May exceed insurance coverage, creating uninsurable gaps",
            "Consequential damages can far exceed the contract value",
        ],
        "what_to_ask": [
            "Request a mutual liability cap tied to fees paid (12 months is standard)",
            "Ask to exclude indirect, special, and consequential damages",
            "Propose that liability be proportional to fault",
            "Request inclusion of a force majeure clause",
            "Ask for liability to be limited to direct damages only",
        ],
        "fallback_positions": [
            "Accept a higher cap (2x annual fees) if mutual exclusion of consequential damages is agreed",
            "Agree to uncapped liability for specific carve-outs only (IP infringement, confidentiality breach, gross negligence)",
            "Propose tiered liability: standard cap for general claims, higher cap for specific serious breaches",
        ],
        "talking_points": [
            "Our insurance covers up to $X — liability beyond this is effectively uninsurable",
            "Industry standard for contracts of this size is a 1x-2x fee cap",
            "We're happy to accept mutual unlimited liability for willful misconduct only",
            "This allocation doesn't reflect the relative control each party has over risks",
        ],
    },
    "indemnity": {
        "why_problematic": [
            "One-sided indemnification creates unfair cost allocation",
            "Broad indemnity can cover claims the indemnifying party cannot control",
            "Without a cap, indemnity exposure is potentially unlimited",
            "Lacks standard procedural protections (notice, control of defense)",
        ],
        "what_to_ask": [
            "Make indemnification mutual — both parties indemnify for their own breaches",
            "Limit indemnification to third-party claims only",
            "Add requirements for prompt notice and right to control defense",
            "Cap indemnification at the limitation of liability amount",
            "Require the indemnified party to mitigate damages",
        ],
        "fallback_positions": [
            "Accept broader indemnity scope if capped at insurance coverage amount",
            "Agree to uncapped indemnity for IP infringement claims only (industry standard)",
            "Accept one-sided indemnity if scope is narrowed to breach and negligence only",
        ],
        "talking_points": [
            "Mutual indemnification is the market standard — one-sided creates relationship imbalance",
            "We need control-of-defense rights to manage our exposure responsibly",
            "Without a cap, this indemnity could exceed the entire contract value many times over",
            "We're willing to stand behind our work, but need proportional exposure",
        ],
    },
    "termination": {
        "why_problematic": [
            "One-sided termination rights create power imbalance",
            "Lack of cure period means termination for trivial issues",
            "No notice period prevents orderly wind-down",
            "May forfeit work-in-progress without compensation",
        ],
        "what_to_ask": [
            "Make termination rights mutual — both parties can terminate equally",
            "Add a 30-day cure period for material breach before termination is effective",
            "Require 30-60 days written notice for termination for convenience",
            "Ensure payment for work completed up to termination date",
            "Add a transition assistance period (30 days) after notice",
        ],
        "fallback_positions": [
            "Accept shorter cure period (15 business days) if termination triggers are clearly defined",
            "Agree to immediate termination for insolvency/legal violations only, with cure for everything else",
            "Accept 30-day notice (vs. preferred 60) if payment-on-termination clause is included",
        ],
        "talking_points": [
            "A cure period protects both parties from termination over curable administrative issues",
            "We need time to transition — immediate termination disrupts operations for everyone",
            "We should both have equal ability to exit this relationship",
            "Payment for completed work is a fundamental fairness issue",
        ],
    },
    "ip_risk": {
        "why_problematic": [
            "Overly broad IP assignment may capture unrelated inventions",
            "Assignment of pre-existing IP strips core business assets",
            "Work-for-hire designation for all work ignores background IP",
            "'During or outside working hours' captures personal projects",
        ],
        "what_to_ask": [
            "Limit assignment to Deliverables specifically commissioned and paid for",
            "Explicitly carve out pre-existing IP with a license for use in Deliverables",
            "Retain rights to general knowledge, skills, and methodologies",
            "Narrow scope to 'related to the company's business' during working hours only",
            "Add a schedule listing pre-existing IP that is excluded from assignment",
        ],
        "fallback_positions": [
            "Accept full assignment of Deliverables if pre-existing IP schedule is agreed",
            "Agree to broad assignment if a perpetual license-back is granted for internal tools",
            "Accept 'related to business' scope if 'during working hours' limitation is added",
        ],
        "talking_points": [
            "We can't assign IP we created before this engagement — it would be legally problematic",
            "General skills and methodologies aren't assignable — they go with the person",
            "A license to use background IP in deliverables gives you everything you need operationally",
            "Industry standard is assignment of paid deliverables only, not blanket IP transfer",
        ],
    },
    "non_compete": {
        "why_problematic": [
            "Excessive duration limits career/business options unreasonably",
            "Broad geographic scope may be unenforceable and overly restrictive",
            "Vague definition of 'competition' creates uncertainty",
            "No compensation during restriction period (required in many jurisdictions)",
            "May not be enforceable in some states (e.g., California)",
        ],
        "what_to_ask": [
            "Reduce duration to 6-12 months (maximum enforceable in most jurisdictions)",
            "Narrow geographic scope to cities/regions where business actually operates",
            "Define 'competitive activity' specifically (name products/services, not broad categories)",
            "Request garden leave pay or compensation during the restriction period",
            "Convert non-compete to non-solicitation (clients only, not all competition)",
        ],
        "fallback_positions": [
            "Accept 12 months if scope is limited to direct client solicitation only",
            "Agree to broader definition if geographic scope is narrowed to one city/state",
            "Accept the duration if compensation (50%+ of salary) is paid during the restricted period",
        ],
        "talking_points": [
            "Courts in our jurisdiction routinely strike down non-competes exceeding 12 months",
            "A non-solicitation achieves your legitimate interest without over-restricting us",
            "This restriction should come with compensation — we can't earn but are bound",
            "The geographic scope goes far beyond where we actually compete for the same clients",
        ],
    },
    "confidentiality": {
        "why_problematic": [
            "Perpetual obligations are unreasonable for non-trade-secret information",
            "Overly broad definition captures information that shouldn't be restricted",
            "No standard exclusions (public domain, prior knowledge, independent development)",
            "Return AND destruction requirement is impractical (backups, email archives)",
            "One-sided obligation when both parties share sensitive information",
        ],
        "what_to_ask": [
            "Set a reasonable duration (3 years for general info, longer for trade secrets only)",
            "Add standard exclusions: public domain, prior knowledge, independent development, legal compulsion",
            "Make confidentiality obligations mutual",
            "Allow either return OR destruction (not both) with standard backup exceptions",
            "Require that information be marked 'Confidential' to qualify for protection",
        ],
        "fallback_positions": [
            "Accept 5-year term (vs. preferred 3) if standard exclusions are included",
            "Agree to broader definition if marking requirement is added",
            "Accept one-sided obligation if scope is clearly defined and term is limited",
        ],
        "talking_points": [
            "Perpetual obligations are not market standard and create indefinite compliance burden",
            "Standard exclusions protect against inadvertent breach for public/known information",
            "We handle confidential information responsibly but need clear boundaries",
            "A marking requirement helps both parties know exactly what's protected",
        ],
    },
}


def generate_playbook(text: str, category: str, severity: str, parties: Dict = None) -> Dict:
    """Generate a negotiation playbook for a risky clause."""
    if category == "no_risk" or category not in PLAYBOOK_DATABASE:
        return {"has_playbook": False}

    playbook = PLAYBOOK_DATABASE[category]
    severity_ctx = SEVERITY_CONTEXT.get(severity, SEVERITY_CONTEXT["medium"])
    benchmark = INDUSTRY_BENCHMARKS.get(category, {})

    # Determine how far from standard this clause is
    position = _assess_position(text, category)

    # Pick the most relevant items based on the specific text
    relevant_problems = _pick_relevant(playbook["why_problematic"], text, 3)
    relevant_asks = _pick_relevant(playbook["what_to_ask"], text, 4)
    relevant_fallbacks = _pick_relevant(playbook["fallback_positions"], text, 2)
    relevant_talking_points = _pick_relevant(playbook["talking_points"], text, 3)

    return {
        "has_playbook": True,
        "category": category,
        "severity": severity,
        "urgency": severity_ctx["urgency"],
        "recommended_tone": severity_ctx["tone"],
        "leverage_advice": severity_ctx["leverage"],
        "position_assessment": position,
        "industry_benchmark": benchmark,
        "why_problematic": relevant_problems,
        "what_to_ask_for": relevant_asks,
        "fallback_positions": relevant_fallbacks,
        "talking_points": relevant_talking_points,
        "negotiation_priority": _get_priority_label(severity),
        "walk_away_threshold": _get_walk_away(category, severity),
    }


def _assess_position(text: str, category: str) -> str:
    """Assess how far the clause deviates from market standard."""
    text_lower = text.lower()
    benchmark = INDUSTRY_BENCHMARKS.get(category, {})

    aggressive_signals = [
        "unlimited", "perpetual", "indefinite", "sole", "exclusive",
        "irrevocable", "without cause", "without notice", "all rights",
        "five (5) year", "shall not", "waives", "forfeits",
    ]

    signal_count = sum(1 for s in aggressive_signals if s in text_lower)

    if signal_count >= 3:
        return f"Significantly aggressive — well beyond market standard. {benchmark.get('aggressive', '')}"
    elif signal_count >= 2:
        return f"Moderately aggressive — exceeds typical market terms. Standard is: {benchmark.get('standard', '')}"
    elif signal_count >= 1:
        return f"Slightly aggressive — minor deviation from standard. Market norm: {benchmark.get('standard', '')}"
    else:
        return f"Near standard terms. Market benchmark: {benchmark.get('standard', '')}"


def _pick_relevant(items: List[str], text: str, count: int) -> List[str]:
    """Pick the most relevant items based on text content."""
    text_lower = text.lower()

    scored = []
    for item in items:
        # Score by keyword overlap
        item_words = set(item.lower().split())
        text_words = set(text_lower.split())
        overlap = len(item_words & text_words)
        scored.append((overlap, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored[:count]]


def _get_priority_label(severity: str) -> str:
    return {
        "critical": "MUST NEGOTIATE — Do not sign without changes",
        "high": "STRONGLY RECOMMENDED — Push for modification",
        "medium": "RECOMMENDED — Raise if possible",
        "low": "OPTIONAL — Nice to have, not essential",
    }.get(severity, "REVIEW")


def _get_walk_away(category: str, severity: str) -> str:
    """Define the walk-away threshold."""
    if severity == "critical":
        return "If the counterparty refuses any modification to this clause, seriously consider walking away from the deal."
    elif severity == "high":
        return "If they won't budge, ensure other protections (insurance, escrow, cap elsewhere) offset this risk."
    else:
        return "Not a walk-away issue, but document the risk acceptance if proceeding unchanged."
