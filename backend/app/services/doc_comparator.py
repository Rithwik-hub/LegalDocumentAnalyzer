"""
Multi-Document Clause Comparison — compares equivalent clauses across contracts using TF-IDF.
No API keys required.
"""
import re
import math
from typing import Dict, List, Tuple
from collections import Counter


def compare_documents(doc_analyses: List[Dict]) -> Dict:
    """
    Compare multiple analyzed documents side-by-side.
    Each doc_analysis should have: doc_id, name, paragraphs (from analysis result).
    """
    if len(doc_analyses) < 2:
        return {"error": "Need at least 2 documents to compare"}

    # Group clauses by risk category across all documents
    category_groups = _group_by_category(doc_analyses)

    # For each category, find the best matching clauses across documents
    comparisons = []
    for category, doc_clauses in category_groups.items():
        if len(doc_clauses) < 2:
            continue

        comparison = _compare_category(category, doc_clauses, doc_analyses)
        if comparison:
            comparisons.append(comparison)

    # Overall comparison summary
    summary = _generate_comparison_summary(doc_analyses, comparisons)

    return {
        "documents": [{"doc_id": d["doc_id"], "name": d["name"]} for d in doc_analyses],
        "comparisons": comparisons,
        "summary": summary,
        "recommendation": _generate_recommendation(doc_analyses, comparisons),
    }


def _group_by_category(doc_analyses: List[Dict]) -> Dict[str, List[Dict]]:
    """Group risky clauses by category, tagged with their source document."""
    groups = {}
    for doc in doc_analyses:
        for para in doc.get("paragraphs", []):
            cat = para.get("category", "no_risk")
            if cat == "no_risk":
                continue
            if cat not in groups:
                groups[cat] = []
            groups[cat].append({
                "doc_id": doc["doc_id"],
                "doc_name": doc["name"],
                "text": para["text"],
                "severity": para["severity"],
                "confidence": para.get("confidence", 0),
                "paragraph_id": para.get("id", ""),
            })
    return groups


def _compare_category(category: str, doc_clauses: List[Dict], doc_analyses: List[Dict]) -> Dict:
    """Compare clauses within the same category across documents."""
    # Group by document
    by_doc = {}
    for clause in doc_clauses:
        doc_id = clause["doc_id"]
        if doc_id not in by_doc:
            by_doc[doc_id] = []
        by_doc[doc_id].append(clause)

    # Need at least 2 documents with this category
    if len(by_doc) < 2:
        return None

    # Find the most representative clause from each document (highest severity)
    severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}
    representative = {}
    for doc_id, clauses in by_doc.items():
        clauses.sort(key=lambda x: severity_order.get(x["severity"], 0), reverse=True)
        representative[doc_id] = clauses[0]

    # Compute similarity between representative clauses
    texts = [representative[doc_id]["text"] for doc_id in representative]
    similarity = _compute_tfidf_similarity(texts[0], texts[1]) if len(texts) >= 2 else 0

    # Determine which document has better terms
    doc_ids = list(representative.keys())
    clause_a = representative[doc_ids[0]]
    clause_b = representative[doc_ids[1]]

    sev_a = severity_order.get(clause_a["severity"], 0)
    sev_b = severity_order.get(clause_b["severity"], 0)

    if sev_a < sev_b:
        better_doc = doc_ids[0]
        verdict = f"{clause_a['doc_name']} has more favorable {category.replace('_', ' ')} terms"
    elif sev_b < sev_a:
        better_doc = doc_ids[1]
        verdict = f"{clause_b['doc_name']} has more favorable {category.replace('_', ' ')} terms"
    else:
        better_doc = None
        verdict = f"Both documents have similar {category.replace('_', ' ')} risk levels"

    return {
        "category": category,
        "category_label": category.replace("_", " ").title(),
        "clauses": [
            {
                "doc_id": doc_ids[0],
                "doc_name": clause_a["doc_name"],
                "text": clause_a["text"][:300],
                "severity": clause_a["severity"],
                "clause_count": len(by_doc[doc_ids[0]]),
            },
            {
                "doc_id": doc_ids[1],
                "doc_name": clause_b["doc_name"],
                "text": clause_b["text"][:300],
                "severity": clause_b["severity"],
                "clause_count": len(by_doc[doc_ids[1]]),
            },
        ],
        "similarity_score": round(similarity, 2),
        "better_document": better_doc,
        "verdict": verdict,
    }


def _generate_comparison_summary(doc_analyses: List[Dict], comparisons: List[Dict]) -> Dict:
    """Generate overall comparison summary."""
    doc_scores = {}
    for doc in doc_analyses:
        doc_scores[doc["doc_id"]] = {
            "name": doc["name"],
            "overall_risk": doc.get("overall_risk_score", 0),
            "risky_clauses": sum(1 for p in doc.get("paragraphs", []) if p.get("category") != "no_risk"),
            "critical_count": sum(1 for p in doc.get("paragraphs", []) if p.get("severity") == "critical"),
            "high_count": sum(1 for p in doc.get("paragraphs", []) if p.get("severity") == "high"),
            "categories_won": 0,
        }

    # Count which doc has better terms per category
    for comp in comparisons:
        if comp.get("better_document"):
            doc_scores[comp["better_document"]]["categories_won"] += 1

    # Determine overall recommendation
    docs_list = list(doc_scores.values())
    docs_list.sort(key=lambda x: x["overall_risk"])

    return {
        "document_scores": doc_scores,
        "lowest_risk": docs_list[0]["name"] if docs_list else None,
        "highest_risk": docs_list[-1]["name"] if docs_list else None,
        "categories_compared": len(comparisons),
    }


def _generate_recommendation(doc_analyses: List[Dict], comparisons: List[Dict]) -> str:
    """Generate an actionable recommendation."""
    if not doc_analyses or not comparisons:
        return "Insufficient data for comparison."

    scores = [(d.get("overall_risk_score", 0), d["name"]) for d in doc_analyses]
    scores.sort()

    best = scores[0]
    worst = scores[-1]

    if best[0] == worst[0]:
        return "Both documents have similar overall risk profiles. Review individual clause comparisons for nuanced differences."

    diff = worst[0] - best[0]
    if diff > 30:
        return f"{best[1]} is significantly less risky (score: {best[0]}) compared to {worst[1]} (score: {worst[0]}). Strongly recommend proceeding with {best[1]} or using its terms as a negotiation baseline."
    elif diff > 15:
        return f"{best[1]} offers moderately better terms (score: {best[0]} vs {worst[0]}). Consider using {best[1]} as the starting template for negotiation."
    else:
        return f"Risk levels are similar ({best[1]}: {best[0]}, {worst[1]}: {worst[0]}). Choose based on other business factors; risk difference is marginal."


def _compute_tfidf_similarity(text_a: str, text_b: str) -> float:
    """Compute cosine similarity between two texts using TF-IDF."""
    # Tokenize
    tokens_a = _tokenize(text_a)
    tokens_b = _tokenize(text_b)

    if not tokens_a or not tokens_b:
        return 0.0

    # Build vocabulary
    vocab = list(set(tokens_a + tokens_b))

    # Compute TF
    tf_a = Counter(tokens_a)
    tf_b = Counter(tokens_b)

    # Compute TF-IDF vectors (IDF with 2 documents)
    vec_a = []
    vec_b = []
    for term in vocab:
        # TF component
        tfa = tf_a.get(term, 0) / len(tokens_a)
        tfb = tf_b.get(term, 0) / len(tokens_b)

        # IDF component (2 documents)
        doc_count = (1 if term in tf_a else 0) + (1 if term in tf_b else 0)
        idf = math.log(2 / doc_count) + 1

        vec_a.append(tfa * idf)
        vec_b.append(tfb * idf)

    # Cosine similarity
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a * a for a in vec_a))
    mag_b = math.sqrt(sum(b * b for b in vec_b))

    if mag_a == 0 or mag_b == 0:
        return 0.0

    return dot / (mag_a * mag_b)


def _tokenize(text: str) -> List[str]:
    """Simple tokenizer: lowercase, remove punctuation, filter stopwords."""
    text = text.lower()
    tokens = re.findall(r'\b[a-z]+\b', text)

    stopwords = {
        'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'shall', 'can', 'to', 'of', 'in', 'for',
        'on', 'with', 'at', 'by', 'from', 'as', 'into', 'through', 'during',
        'before', 'after', 'and', 'but', 'or', 'nor', 'not', 'so', 'yet',
        'both', 'either', 'neither', 'each', 'every', 'all', 'any', 'few',
        'more', 'most', 'other', 'some', 'such', 'no', 'only', 'own', 'same',
        'than', 'too', 'very', 'just', 'because', 'if', 'when', 'where',
        'how', 'what', 'which', 'who', 'whom', 'this', 'that', 'these',
        'those', 'it', 'its', 'he', 'she', 'they', 'them', 'their', 'we',
        'our', 'you', 'your', 'his', 'her', 'my',
    }

    return [t for t in tokens if t not in stopwords and len(t) > 2]
