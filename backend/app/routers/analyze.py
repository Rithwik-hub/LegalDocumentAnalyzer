import os
from fastapi import APIRouter, HTTPException
from app.routers.upload import documents_store
from app.services.parser import parse_document
from app.services.bert_engine import get_risk_analysis
from app.services.ner_engine import extract_entities
from app.services.asymmetric import compute_asymmetric_risk
from app.services.temporal import extract_temporal_risks
from app.services.rag_engine import get_mitigation_suggestions
from app.services.clause_rewriter import rewrite_clause
from app.services.negotiation_playbook import generate_playbook
from app.routers.report import cache_analysis

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "samples")

router = APIRouter()


@router.post("/analyze/{doc_id}")
async def analyze_document(doc_id: str):
    if doc_id not in documents_store:
        raise HTTPException(status_code=404, detail="Document not found. Upload first.")

    doc = documents_store[doc_id]
    paragraphs = doc["paragraphs"]

    # Step 1: Risk classification + severity + explainability
    risk_results = get_risk_analysis(paragraphs)

    # Step 2: Entity extraction
    entities = extract_entities(doc["text"])

    # Step 3: Asymmetric risk scoring
    party_analysis = compute_asymmetric_risk(risk_results, entities)

    # Step 4: Temporal risk
    timeline = extract_temporal_risks(doc["text"], risk_results)

    # Step 5: Mitigation, rewrite, and playbook for high/critical items
    for result in risk_results:
        if result["severity"] in ("high", "critical"):
            result["mitigation_suggestions"] = get_mitigation_suggestions(result["text"])
            result["rewrite"] = rewrite_clause(result["text"], result["category"], result["severity"])
            result["playbook"] = generate_playbook(result["text"], result["category"], result["severity"])
        elif result["severity"] == "medium":
            result["mitigation_suggestions"] = get_mitigation_suggestions(result["text"])
            result["rewrite"] = rewrite_clause(result["text"], result["category"], result["severity"])
            result["playbook"] = generate_playbook(result["text"], result["category"], result["severity"])
        else:
            result["mitigation_suggestions"] = []
            result["rewrite"] = {"has_rewrite": False}
            result["playbook"] = {"has_playbook": False}

    # Compute overall score
    severity_weights = {"critical": 25, "high": 15, "medium": 8, "low": 3}
    total_risk = sum(severity_weights.get(r["severity"], 0) for r in risk_results if r["category"] != "no_risk")
    max_possible = len(paragraphs) * 25
    overall_score = min(100, int((total_risk / max(max_possible, 1)) * 100 * 3))

    # Category breakdown
    category_breakdown = {}
    severity_breakdown = {}
    for r in risk_results:
        if r["category"] != "no_risk":
            category_breakdown[r["category"]] = category_breakdown.get(r["category"], 0) + 1
            severity_breakdown[r["severity"]] = severity_breakdown.get(r["severity"], 0) + 1

    risky_count = sum(1 for r in risk_results if r["category"] != "no_risk")

    result = {
        "doc_id": doc_id,
        "overall_risk_score": overall_score,
        "summary": {
            "total_paragraphs": len(paragraphs),
            "risky_paragraphs": risky_count,
            "category_breakdown": category_breakdown,
            "severity_breakdown": severity_breakdown,
        },
        "parties": party_analysis,
        "paragraphs": risk_results,
        "timeline": timeline,
        "entities": entities,
    }
    cache_analysis(doc_id, result)
    return result


@router.post("/analyze-sample/{name}")
async def analyze_sample(name: str):
    """Analyze a pre-loaded sample contract."""
    # Map sample names to filenames
    sample_files = {
        "service_agreement": "service_agreement.txt",
        "nda": "nda_agreement.txt",
        "employment": "employment_contract.txt",
    }
    filename = sample_files.get(name, f"{name}.txt")
    sample_path = os.path.join(SAMPLES_DIR, filename)
    if not os.path.exists(sample_path):
        raise HTTPException(status_code=404, detail=f"Sample '{name}' not found")

    with open(sample_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Parse into paragraphs
    from app.services.parser import _segment_paragraphs
    paragraphs = _segment_paragraphs(text)

    # Run full analysis pipeline
    risk_results = get_risk_analysis(paragraphs)
    entities = extract_entities(text)
    party_analysis = compute_asymmetric_risk(risk_results, entities)
    timeline = extract_temporal_risks(text, risk_results)

    for result in risk_results:
        if result["severity"] in ("high", "critical", "medium"):
            result["mitigation_suggestions"] = get_mitigation_suggestions(result["text"])
            result["rewrite"] = rewrite_clause(result["text"], result["category"], result["severity"])
            result["playbook"] = generate_playbook(result["text"], result["category"], result["severity"])
        else:
            result["mitigation_suggestions"] = []
            result["rewrite"] = {"has_rewrite": False}
            result["playbook"] = {"has_playbook": False}

    severity_weights = {"critical": 25, "high": 15, "medium": 8, "low": 3}
    total_risk = sum(severity_weights.get(r["severity"], 0) for r in risk_results if r["category"] != "no_risk")
    max_possible = len(paragraphs) * 25
    overall_score = min(100, int((total_risk / max(max_possible, 1)) * 100 * 3))

    category_breakdown = {}
    severity_breakdown = {}
    for r in risk_results:
        if r["category"] != "no_risk":
            category_breakdown[r["category"]] = category_breakdown.get(r["category"], 0) + 1
            severity_breakdown[r["severity"]] = severity_breakdown.get(r["severity"], 0) + 1

    risky_count = sum(1 for r in risk_results if r["category"] != "no_risk")

    result = {
        "doc_id": f"sample_{name}",
        "overall_risk_score": overall_score,
        "summary": {
            "total_paragraphs": len(paragraphs),
            "risky_paragraphs": risky_count,
            "category_breakdown": category_breakdown,
            "severity_breakdown": severity_breakdown,
        },
        "parties": party_analysis,
        "paragraphs": risk_results,
        "timeline": timeline,
        "entities": entities,
    }
    cache_analysis(f"sample_{name}", result)
    return result
