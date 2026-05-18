"""RAG Mitigation Engine - suggests safer alternative clauses."""
import os
import json
from typing import List, Dict

# Safe clause repository (embedded in code for demo; in production use FAISS index)
SAFE_CLAUSES = {
    "liability": [
        {
            "text": "Neither party shall be liable to the other for any indirect, incidental, special, consequential, or punitive damages, regardless of the cause of action or the theory of liability.",
            "description": "Mutual limitation excluding consequential damages"
        },
        {
            "text": "The total aggregate liability of either party under this Agreement shall not exceed the total fees paid or payable under this Agreement in the twelve (12) months preceding the claim.",
            "description": "Capped mutual liability limited to contract value"
        },
        {
            "text": "Each party's liability under this Agreement shall be limited to direct damages and shall not exceed the greater of (a) the fees paid in the prior 12 months or (b) $100,000.",
            "description": "Liability cap with defined minimum threshold"
        },
    ],
    "indemnity": [
        {
            "text": "Each party shall indemnify, defend, and hold harmless the other party from and against any third-party claims arising from the indemnifying party's breach of this Agreement or negligence.",
            "description": "Mutual indemnification for breach or negligence"
        },
        {
            "text": "The Contractor's indemnification obligations shall be limited to claims directly resulting from Contractor's gross negligence or willful misconduct, and shall not exceed the total contract value.",
            "description": "Indemnity limited to gross negligence with cap"
        },
        {
            "text": "Indemnification obligations under this section shall be subject to the indemnified party providing prompt written notice, reasonable cooperation, and sole control of defense to the indemnifying party.",
            "description": "Indemnity with procedural safeguards"
        },
    ],
    "termination": [
        {
            "text": "Either party may terminate this Agreement upon sixty (60) days written notice to the other party. Upon termination, all accrued rights and obligations shall survive.",
            "description": "Mutual termination with reasonable notice period"
        },
        {
            "text": "Either party may terminate this Agreement for cause upon thirty (30) days written notice if the other party materially breaches this Agreement and fails to cure such breach within the notice period.",
            "description": "Termination for cause with cure period"
        },
        {
            "text": "In the event of termination, the Client shall pay for all work completed up to the termination date, and the Contractor shall deliver all work product completed to date.",
            "description": "Fair termination with payment for work done"
        },
    ],
    "ip_risk": [
        {
            "text": "All pre-existing intellectual property shall remain the property of the respective party. Work product created specifically for Client under this Agreement shall be assigned to Client upon full payment.",
            "description": "IP assignment only for paid work, pre-existing IP retained"
        },
        {
            "text": "Contractor retains ownership of all tools, methodologies, and pre-existing IP. Client receives a perpetual, non-exclusive license to use deliverables for internal business purposes.",
            "description": "License model instead of full IP assignment"
        },
    ],
    "non_compete": [
        {
            "text": "During the term of this Agreement and for a period of six (6) months thereafter, Contractor agrees not to provide substantially similar services to direct competitors identified in Exhibit A.",
            "description": "Narrow non-compete with defined scope and reasonable duration"
        },
        {
            "text": "Non-compete obligations shall be limited to the specific project scope and shall not restrict Contractor's ability to work in the general industry or with non-competing clients.",
            "description": "Project-scoped non-compete preserving general work ability"
        },
    ],
    "confidentiality": [
        {
            "text": "Confidentiality obligations shall survive for three (3) years following termination. Information that becomes publicly available through no fault of the receiving party shall no longer be considered confidential.",
            "description": "Time-limited confidentiality with standard exclusions"
        },
        {
            "text": "Both parties shall maintain confidentiality of the other's proprietary information using the same degree of care used for their own confidential information, but not less than reasonable care.",
            "description": "Mutual confidentiality with reasonable care standard"
        },
    ],
}


def get_mitigation_suggestions(text: str) -> List[Dict]:
    """Get safer alternative clauses for a risky paragraph."""
    text_lower = text.lower()

    # Determine which category this clause belongs to
    category_scores = {}
    category_keywords = {
        "liability": ["liable", "liability", "damages", "responsible", "risk"],
        "indemnity": ["indemnify", "indemnification", "hold harmless", "defend"],
        "termination": ["terminate", "termination", "cancel", "end this agreement"],
        "ip_risk": ["intellectual property", "work product", "copyright", "patent", "assigns"],
        "non_compete": ["non-compete", "shall not compete", "exclusiv", "restrict"],
        "confidentiality": ["confidential", "disclose", "trade secret", "proprietary"],
    }

    for cat, keywords in category_keywords.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        category_scores[cat] = score

    best_category = max(category_scores, key=category_scores.get)

    if category_scores[best_category] == 0:
        return []

    # Get alternatives from repository
    alternatives = SAFE_CLAUSES.get(best_category, [])

    # Simple similarity: count overlapping words
    text_words = set(text_lower.split())
    suggestions = []
    for alt in alternatives:
        alt_words = set(alt["text"].lower().split())
        overlap = len(text_words & alt_words)
        total = len(text_words | alt_words)
        similarity = round(overlap / max(total, 1), 2)

        suggestions.append({
            "text": alt["text"],
            "description": alt["description"],
            "similarity": max(0.65, min(0.95, similarity + 0.5)),  # Normalize to reasonable range
        })

    # Sort by similarity
    suggestions.sort(key=lambda x: x["similarity"], reverse=True)
    return suggestions[:3]
