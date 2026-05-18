"""Routes for advanced features: clause rewriting, negotiation playbook, document comparison."""
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from app.services.clause_rewriter import rewrite_clause
from app.services.negotiation_playbook import generate_playbook
from app.services.doc_comparator import compare_documents
from app.services.parser import _segment_paragraphs
from app.services.bert_engine import get_risk_analysis
from app.services.ner_engine import extract_entities
from app.services.asymmetric import compute_asymmetric_risk
from app.services.temporal import extract_temporal_risks
from app.services.rag_engine import get_mitigation_suggestions

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "samples")

router = APIRouter()


class RewriteRequest(BaseModel):
    text: str
    category: str
    severity: str


class PlaybookRequest(BaseModel):
    text: str
    category: str
    severity: str


class CompareRequest(BaseModel):
    sample_names: Optional[List[str]] = None
    doc_ids: Optional[List[str]] = None


@router.post("/rewrite")
async def rewrite_endpoint(req: RewriteRequest):
    """Generate a balanced rewrite for a risky clause."""
    result = rewrite_clause(req.text, req.category, req.severity)
    return result


@router.post("/playbook")
async def playbook_endpoint(req: PlaybookRequest):
    """Generate negotiation playbook for a risky clause."""
    result = generate_playbook(req.text, req.category, req.severity)
    return result


@router.post("/compare")
async def compare_endpoint(req: CompareRequest):
    """Compare multiple documents side-by-side."""
    sample_files = {
        "service_agreement": "service_agreement.txt",
        "nda": "nda_agreement.txt",
        "employment": "employment_contract.txt",
    }

    doc_analyses = []

    # Analyze requested samples
    names = req.sample_names or []
    if not names and not req.doc_ids:
        # Default: compare all samples
        names = list(sample_files.keys())

    for name in names:
        filename = sample_files.get(name, f"{name}.txt")
        sample_path = os.path.join(SAMPLES_DIR, filename)
        if not os.path.exists(sample_path):
            raise HTTPException(status_code=404, detail=f"Sample '{name}' not found")

        with open(sample_path, "r", encoding="utf-8") as f:
            text = f.read()

        paragraphs = _segment_paragraphs(text)
        risk_results = get_risk_analysis(paragraphs)
        entities = extract_entities(text)
        party_analysis = compute_asymmetric_risk(risk_results, entities)

        severity_weights = {"critical": 25, "high": 15, "medium": 8, "low": 3}
        total_risk = sum(severity_weights.get(r["severity"], 0) for r in risk_results if r["category"] != "no_risk")
        max_possible = len(paragraphs) * 25
        overall_score = min(100, int((total_risk / max(max_possible, 1)) * 100 * 3))

        doc_analyses.append({
            "doc_id": f"sample_{name}",
            "name": name.replace("_", " ").title(),
            "overall_risk_score": overall_score,
            "paragraphs": risk_results,
            "parties": party_analysis,
        })

    if len(doc_analyses) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 documents to compare")

    result = compare_documents(doc_analyses)
    return result
