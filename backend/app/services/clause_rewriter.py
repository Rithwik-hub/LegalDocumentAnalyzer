"""
Clause Rewriting Engine — generates balanced alternative wording for risky clauses.
Fully template-based, no API keys required.
"""
from typing import Dict, List


REWRITE_STRATEGIES = {
    "liability": {
        "principles": [
            "Cap liability to contract value or 12 months of fees",
            "Make liability mutual (both parties equally bound)",
            "Exclude consequential/indirect damages for both parties",
            "Add force majeure carve-out",
        ],
        "templates": [
            {
                "trigger": "unlimited liability",
                "rewrite": "Each party's total aggregate liability under this Agreement shall not exceed the total fees paid or payable in the twelve (12) months preceding the claim. Neither party shall be liable for indirect, incidental, special, or consequential damages.",
                "explanation": "Caps liability to 12 months of fees and excludes indirect damages for both parties."
            },
            {
                "trigger": "sole risk",
                "rewrite": "Each party assumes responsibility for risks within its reasonable control. Neither party shall be liable for failures caused by circumstances beyond its reasonable control, including force majeure events.",
                "explanation": "Replaces one-sided risk allocation with mutual responsibility bounded by control."
            },
            {
                "trigger": "bears all risk",
                "rewrite": "Risk shall be allocated proportionally based on each party's degree of control and fault. Total liability of either party shall not exceed the greater of (a) fees paid in the prior 12 months, or (b) the applicable insurance coverage.",
                "explanation": "Proportional risk allocation with a defined cap."
            },
            {
                "trigger": "liable for any",
                "rewrite": "Each party shall be liable only for direct damages arising from its material breach or negligence. In no event shall either party's liability exceed the total fees paid under this Agreement in the twelve (12) months preceding the event giving rise to liability.",
                "explanation": "Limits liability to direct damages from material breach with a 12-month fee cap."
            },
            {
                "trigger": "responsible for damages",
                "rewrite": "A party shall be responsible only for direct damages caused by its proven negligence or material breach, subject to the aggregate liability cap stated herein.",
                "explanation": "Requires proven fault and applies aggregate cap."
            },
        ]
    },
    "indemnity": {
        "principles": [
            "Make indemnification mutual",
            "Limit to third-party claims only",
            "Require prompt notice and cooperation",
            "Cap indemnification to insurance coverage or contract value",
        ],
        "templates": [
            {
                "trigger": "shall indemnify",
                "rewrite": "Each party shall indemnify, defend, and hold harmless the other party from third-party claims arising from the indemnifying party's (a) material breach of this Agreement, (b) negligence or willful misconduct, or (c) violation of applicable law. The indemnifying party's obligation is contingent upon receiving prompt written notice and reasonable cooperation.",
                "explanation": "Makes indemnification mutual, limits to third-party claims, and requires notice."
            },
            {
                "trigger": "hold harmless",
                "rewrite": "Each party agrees to hold the other harmless from claims directly caused by the holding party's breach, subject to the limitation of liability set forth herein. Indemnification obligations shall not exceed the total contract value.",
                "explanation": "Mutual hold harmless with cap tied to contract value."
            },
            {
                "trigger": "reimburse all costs",
                "rewrite": "The breaching party shall reimburse the non-breaching party's reasonable and documented costs directly arising from a material breach, subject to the aggregate liability cap. The non-breaching party shall take reasonable steps to mitigate damages.",
                "explanation": "Limits reimbursement to reasonable documented costs with duty to mitigate."
            },
        ]
    },
    "termination": {
        "principles": [
            "Allow mutual termination for convenience with reasonable notice",
            "Provide cure period before termination for cause",
            "Ensure fair treatment of accrued obligations on termination",
            "Include transition assistance period",
        ],
        "templates": [
            {
                "trigger": "without cause",
                "rewrite": "Either party may terminate this Agreement without cause upon sixty (60) days' prior written notice. Upon termination, all accrued obligations shall survive, and the terminating party shall pay for all services rendered through the termination date.",
                "explanation": "Mutual termination right with 60-day notice and payment for work done."
            },
            {
                "trigger": "immediate termination",
                "rewrite": "Either party may terminate this Agreement immediately upon written notice if the other party: (a) commits a material breach that remains uncured for thirty (30) days after written notice, (b) becomes insolvent, or (c) violates applicable law.",
                "explanation": "Immediate termination only for material breach (with cure period), insolvency, or legal violation."
            },
            {
                "trigger": "may terminate",
                "rewrite": "Either party may terminate this Agreement: (a) for convenience, upon thirty (30) days' written notice; or (b) for cause, if the other party materially breaches and fails to cure within fifteen (15) business days of written notice specifying the breach.",
                "explanation": "Balanced termination with both convenience and for-cause options, including cure period."
            },
            {
                "trigger": "right to terminate",
                "rewrite": "Each party shall have the right to terminate this Agreement upon thirty (30) days' written notice for convenience, or immediately for cause following a fifteen (15) day cure period. Upon termination, a transition period of thirty (30) days shall apply.",
                "explanation": "Mutual termination right with notice, cure period, and transition assistance."
            },
        ]
    },
    "ip_risk": {
        "principles": [
            "Distinguish pre-existing IP from work product",
            "Limit assignment to work directly commissioned and paid for",
            "Retain rights to general knowledge, tools, and methodologies",
            "Grant license-back for internal use if full assignment required",
        ],
        "templates": [
            {
                "trigger": "all rights assigned",
                "rewrite": "Work Product specifically created for and paid by the Client under this Agreement shall be assigned to the Client upon full payment. Each party retains ownership of its Pre-Existing IP. The performing party retains the right to use general knowledge, skills, and methodologies developed during the engagement.",
                "explanation": "Assignment limited to paid work product; pre-existing IP and general knowledge retained."
            },
            {
                "trigger": "work for hire",
                "rewrite": "Deliverables created under a Statement of Work and paid in full shall be considered work-for-hire owned by the Client. The Contractor retains ownership of pre-existing tools and frameworks, granting Client a perpetual, non-exclusive license to use them as embedded in the Deliverables.",
                "explanation": "Work-for-hire limited to specific paid deliverables with license-back for embedded tools."
            },
            {
                "trigger": "assigns all rights",
                "rewrite": "The performing party assigns intellectual property rights in Deliverables created under and paid for by this Agreement. Pre-existing intellectual property remains with its original owner, with a non-exclusive license for use within the Deliverables. Inventions unrelated to the scope of work remain the property of their creator.",
                "explanation": "Scoped assignment with carve-outs for pre-existing and unrelated IP."
            },
            {
                "trigger": "intellectual property",
                "rewrite": "Intellectual property created specifically as Deliverables under this Agreement shall be owned by the commissioning party upon full payment. Background IP, tools, and general methodologies remain with their original owner. A non-exclusive license is granted for Background IP embedded in Deliverables.",
                "explanation": "Clear separation between foreground IP (assigned) and background IP (licensed)."
            },
        ]
    },
    "non_compete": {
        "principles": [
            "Limit duration to 12 months maximum",
            "Narrow geographic scope to relevant markets",
            "Define competition narrowly (specific products/services)",
            "Provide compensation during restriction period",
        ],
        "templates": [
            {
                "trigger": "shall not compete",
                "rewrite": "For a period of twelve (12) months following termination, the restricted party shall not directly solicit the other party's existing clients with whom they had material contact during the final six (6) months of the engagement. This restriction applies only to services substantially similar to those provided under this Agreement.",
                "explanation": "Limited to 12 months, narrowed to existing clients with direct contact."
            },
            {
                "trigger": "non-solicitation",
                "rewrite": "For twelve (12) months following termination, neither party shall directly solicit for employment any person employed by the other party with whom they worked during the engagement. General recruitment advertising not targeted at the other party's employees does not constitute a violation.",
                "explanation": "Mutual non-solicitation limited to 12 months with carve-out for general advertising."
            },
            {
                "trigger": "exclusivity",
                "rewrite": "During the term of this Agreement, exclusivity applies only to the specific deliverables and services described in each Statement of Work. The performing party may engage in other work that does not directly conflict with active project deliverables.",
                "explanation": "Exclusivity narrowed to specific active projects rather than blanket restriction."
            },
        ]
    },
    "confidentiality": {
        "principles": [
            "Set reasonable duration (2-3 years, not perpetual)",
            "Define clear exclusions (public info, prior knowledge, independent development)",
            "Allow disclosure under legal compulsion with notice",
            "Require return OR destruction of materials (not both)",
        ],
        "templates": [
            {
                "trigger": "shall not disclose",
                "rewrite": "Each party shall maintain the confidentiality of the other party's Confidential Information for three (3) years following disclosure. Exclusions: (a) publicly available information, (b) information known prior to disclosure, (c) independently developed information, (d) information received from a third party without restriction. Disclosure is permitted if required by law with reasonable advance notice.",
                "explanation": "Mutual, 3-year limit, standard exclusions, and legal compulsion carve-out."
            },
            {
                "trigger": "indefinitely",
                "rewrite": "Confidentiality obligations shall survive for three (3) years following termination, except for trade secrets which shall be protected for as long as they maintain trade secret status under applicable law.",
                "explanation": "Replaces indefinite obligation with 3-year term plus reasonable trade secret protection."
            },
            {
                "trigger": "confidential information",
                "rewrite": "\"Confidential Information\" means information clearly marked as confidential or that a reasonable person would understand to be confidential given the circumstances. Information disclosed orally must be confirmed in writing within thirty (30) days. Standard exclusions apply (public domain, prior knowledge, independent development, third-party disclosure).",
                "explanation": "Requires marking/confirmation and includes standard exclusions."
            },
        ]
    },
}


def rewrite_clause(text: str, category: str, severity: str) -> Dict:
    """Generate a balanced rewrite of a risky clause."""
    if category == "no_risk" or category not in REWRITE_STRATEGIES:
        return {"has_rewrite": False}

    strategy = REWRITE_STRATEGIES[category]
    text_lower = text.lower()

    # Find best matching template
    best_template = None
    best_score = 0

    for template in strategy["templates"]:
        trigger = template["trigger"].lower()
        if trigger in text_lower:
            pos_score = 1 - (text_lower.index(trigger) / max(len(text_lower), 1))
            score = 10 + pos_score * 5
            if score > best_score:
                best_score = score
                best_template = template

    if not best_template and strategy["templates"]:
        best_template = strategy["templates"][0]

    if not best_template:
        return {"has_rewrite": False}

    changes = _summarize_changes(text, best_template["rewrite"], category)

    return {
        "has_rewrite": True,
        "original": text,
        "rewritten": best_template["rewrite"],
        "explanation": best_template["explanation"],
        "principles_applied": strategy["principles"],
        "changes_summary": changes,
        "risk_reduction": _estimate_risk_reduction(severity),
        "original_severity": severity,
        "projected_severity": _project_new_severity(severity),
    }


def _summarize_changes(original: str, rewritten: str, category: str) -> List[str]:
    """Generate human-readable summary of changes."""
    changes = []
    orig_lower = original.lower()
    new_lower = rewritten.lower()

    if "each party" in new_lower and "each party" not in orig_lower:
        changes.append("Changed from one-sided to mutual obligation")
    if any(w in new_lower for w in ["not exceed", "cap", "limit", "maximum"]) and \
       not any(w in orig_lower for w in ["not exceed", "cap", "limit"]):
        changes.append("Added liability/damage cap")
    if any(w in new_lower for w in ["twelve (12) months", "three (3) years", "thirty (30) days"]):
        if "indefinite" in orig_lower or "perpetual" in orig_lower or "five (5) year" in orig_lower:
            changes.append("Replaced excessive/indefinite term with reasonable duration")
    if "cure" in new_lower and "cure" not in orig_lower:
        changes.append("Added cure period before termination")
    if "excludes" in new_lower or "exclusion" in new_lower or "exception" in new_lower:
        if "excludes" not in orig_lower and "exclusion" not in orig_lower:
            changes.append("Added standard exclusions/exceptions")
    if "notice" in new_lower and "notice" not in orig_lower:
        changes.append("Added written notice requirement")
    if "pre-existing" in new_lower and "pre-existing" not in orig_lower:
        changes.append("Added pre-existing IP carve-out")
    if "mutual" in new_lower and "mutual" not in orig_lower:
        changes.append("Made obligation mutual between parties")

    if not changes:
        changes.append(f"Rebalanced {category.replace('_', ' ')} terms to industry standard")

    return changes


def _estimate_risk_reduction(severity: str) -> str:
    return {"critical": "70-85%", "high": "50-70%", "medium": "30-50%", "low": "10-20%"}.get(severity, "Unknown")


def _project_new_severity(severity: str) -> str:
    return {"critical": "medium", "high": "low", "medium": "low", "low": "low"}.get(severity, severity)
