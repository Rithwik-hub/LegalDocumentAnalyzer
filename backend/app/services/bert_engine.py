"""
Legal-BERT Engine - Risk classification, severity scoring, and explainability.
Uses nlpaueb/legal-bert-base-uncased for domain-adapted legal text understanding.
"""
try:
    import torch
    import torch.nn as nn
    from transformers import AutoTokenizer, AutoModel
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

import numpy as np
from typing import List, Dict

# Risk categories
RISK_CATEGORIES = ["liability", "indemnity", "termination", "ip_risk", "non_compete", "confidentiality", "no_risk"]
SEVERITY_LEVELS = ["low", "medium", "high", "critical"]

# Legal risk ontology - trigger phrases for explainability
RISK_ONTOLOGY = {
    "liability": [
        "shall be liable", "responsible for damages", "bears all risk",
        "assumes liability", "liable for any loss", "at own risk",
        "sole responsibility", "unlimited liability", "consequential damages"
    ],
    "indemnity": [
        "shall indemnify", "hold harmless", "defend against claims",
        "indemnify and hold", "indemnification obligation", "save harmless",
        "keep indemnified", "reimburse all costs", "bear all expenses"
    ],
    "termination": [
        "may terminate", "upon breach", "with immediate effect",
        "without cause", "right to terminate", "termination for convenience",
        "cancel this agreement", "upon written notice", "automatic termination"
    ],
    "ip_risk": [
        "intellectual property", "all rights assigned", "work product",
        "work for hire", "assigns all rights", "proprietary rights",
        "patent rights", "copyright assignment", "ownership of inventions"
    ],
    "non_compete": [
        "non-compete", "shall not compete", "restricted from",
        "exclusivity", "non-solicitation", "covenant not to compete",
        "competitive activity", "restricted period", "geographic restriction"
    ],
    "confidentiality": [
        "confidential information", "shall not disclose", "trade secrets",
        "proprietary information", "non-disclosure", "keep confidential",
        "unauthorized disclosure", "return all materials", "surviving obligation"
    ]
}


if TORCH_AVAILABLE:
    _base_class = nn.Module
else:
    _base_class = object


class LegalRiskClassifier(_base_class):
    """Multi-task classifier: risk category + severity, built on Legal-BERT."""

    def __init__(self, model_name="nlpaueb/legal-bert-base-uncased"):
        super().__init__()
        self.bert = AutoModel.from_pretrained(model_name, output_attentions=True)
        self.dropout = nn.Dropout(0.1)
        self.category_head = nn.Linear(768, len(RISK_CATEGORIES))
        self.severity_head = nn.Linear(768, len(SEVERITY_LEVELS))

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        cls_output = self.dropout(outputs.last_hidden_state[:, 0, :])
        category_logits = self.category_head(cls_output)
        severity_logits = self.severity_head(cls_output)
        attentions = outputs.attentions  # tuple of (batch, heads, seq, seq)
        return category_logits, severity_logits, attentions


# Global model instance (loaded once)
_model = None
_tokenizer = None
_device = None


def _load_model():
    """Load model - uses fine-tuned checkpoint if available, else base model with heuristics."""
    global _model, _tokenizer, _device

    if _model is not None:
        return

    if not TORCH_AVAILABLE:
        print("PyTorch not available. Using pure heuristic-based classification.")
        _model = "heuristic"
        return

    _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model_name = "nlpaueb/legal-bert-base-uncased"

    print(f"Loading Legal-BERT on {_device}...")
    _tokenizer = AutoTokenizer.from_pretrained(model_name)
    _model = LegalRiskClassifier(model_name)

    # Check for fine-tuned checkpoint
    import os
    checkpoint_path = os.path.join(os.path.dirname(__file__), "..", "models", "legal_bert", "best_model.pt")
    if os.path.exists(checkpoint_path):
        print("Loading fine-tuned checkpoint...")
        _model.load_state_dict(torch.load(checkpoint_path, map_location=_device))
    else:
        print("No fine-tuned model found. Using heuristic-based classification.")

    _model.to(_device)
    _model.eval()


def get_risk_analysis(paragraphs: List[Dict]) -> List[Dict]:
    """Analyze all paragraphs for risk category, severity, and explainability."""
    _load_model()
    results = []

    for para in paragraphs:
        result = _analyze_paragraph(para)
        results.append(result)

    return results


def _analyze_paragraph(para: Dict) -> Dict:
    """Analyze a single paragraph."""
    text = para["text"]

    # If no model available, use pure heuristic mode
    if _model == "heuristic" or not TORCH_AVAILABLE:
        return _heuristic_only_analysis(para)

    # Tokenize
    inputs = _tokenizer(
        text,
        max_length=512,
        padding="max_length",
        truncation=True,
        return_tensors="pt"
    ).to(_device)

    with torch.no_grad():
        category_logits, severity_logits, attentions = _model(
            inputs["input_ids"], inputs["attention_mask"]
        )

    # Get predictions
    category_probs = torch.softmax(category_logits, dim=-1)[0]
    severity_probs = torch.softmax(severity_logits, dim=-1)[0]

    # Use heuristic-boosted classification (since model may not be fine-tuned yet)
    category_idx, confidence, category = _heuristic_classify(text, category_probs)
    severity = _determine_severity(text, category, severity_probs)

    # Extract attention-based explanations
    highlighted_tokens = _extract_attention_highlights(text, inputs, attentions)

    # Generate natural language explanation
    explanation = _generate_explanation(text, category, severity, highlighted_tokens)

    return {
        "id": para["id"],
        "text": text,
        "category": category,
        "severity": severity,
        "confidence": round(confidence, 3),
        "explanation": explanation,
        "highlighted_tokens": highlighted_tokens[:10],  # Top 10 tokens
    }


def _heuristic_classify(text: str, model_probs) -> tuple:
    """Combine model predictions with ontology-based heuristics."""
    text_lower = text.lower()

    # Score based on ontology triggers
    ontology_scores = {}
    for category, triggers in RISK_ONTOLOGY.items():
        score = sum(1 for trigger in triggers if trigger in text_lower)
        ontology_scores[category] = score

    max_ontology_cat = max(ontology_scores, key=ontology_scores.get)
    max_ontology_score = ontology_scores[max_ontology_cat]

    # If ontology finds strong signals, use it; otherwise use model
    if max_ontology_score >= 2:
        category = max_ontology_cat
        confidence = min(0.95, 0.7 + max_ontology_score * 0.08)
        category_idx = RISK_CATEGORIES.index(category)
    elif max_ontology_score == 1:
        category = max_ontology_cat
        confidence = 0.65 + model_probs[RISK_CATEGORIES.index(max_ontology_cat)].item() * 0.2
        category_idx = RISK_CATEGORIES.index(category)
    else:
        category_idx = torch.argmax(model_probs).item()
        category = RISK_CATEGORIES[category_idx]
        confidence = model_probs[category_idx].item()

        # If model confidence is low and no ontology match, mark as no_risk
        if confidence < 0.4 and max_ontology_score == 0:
            category = "no_risk"
            confidence = 0.6
            category_idx = RISK_CATEGORIES.index("no_risk")

    return category_idx, confidence, category


def _determine_severity(text: str, category: str, severity_probs) -> str:
    """Determine severity based on language intensity."""
    if category == "no_risk":
        return "low"

    text_lower = text.lower()

    # Critical indicators
    critical_signals = ["unlimited liability", "all damages", "sole risk", "indemnify against all",
                        "immediate termination", "without notice", "irrevocable", "perpetual"]
    # High indicators
    high_signals = ["shall indemnify", "shall be liable", "may terminate", "assigns all rights",
                    "consequential damages", "full responsibility"]
    # Medium indicators
    medium_signals = ["reasonable efforts", "limited to", "capped at", "subject to", "mutual"]

    critical_count = sum(1 for s in critical_signals if s in text_lower)
    high_count = sum(1 for s in high_signals if s in text_lower)
    medium_count = sum(1 for s in medium_signals if s in text_lower)

    if critical_count >= 2:
        return "critical"
    elif critical_count >= 1 or high_count >= 2:
        return "high"
    elif high_count >= 1 or (medium_count == 0 and category in ("liability", "indemnity")):
        return "high"
    elif medium_count >= 1:
        return "medium"
    else:
        return "low"


def _extract_attention_highlights(text: str, inputs: dict, attentions: tuple) -> List[Dict]:
    """Extract top attention-weighted tokens for explainability."""
    # Use last layer attention, average across heads
    last_layer_attention = attentions[-1][0]  # (heads, seq, seq)
    avg_attention = last_layer_attention.mean(dim=0)  # (seq, seq)

    # Get attention FROM [CLS] token to all others
    cls_attention = avg_attention[0].cpu().numpy()

    # Get tokens
    tokens = _tokenizer.convert_ids_to_tokens(inputs["input_ids"][0].cpu())
    attention_mask = inputs["attention_mask"][0].cpu().numpy()

    # Build token-score pairs (skip special tokens and padding)
    token_scores = []
    for i, (token, score, mask) in enumerate(zip(tokens, cls_attention, attention_mask)):
        if mask == 0 or token in ("[CLS]", "[SEP]", "[PAD]"):
            continue
        # Merge subword tokens
        if token.startswith("##"):
            if token_scores:
                token_scores[-1]["token"] += token[2:]
                token_scores[-1]["weight"] = max(token_scores[-1]["weight"], float(score))
        else:
            token_scores.append({"token": token, "weight": round(float(score), 4)})

    # Sort by attention weight
    token_scores.sort(key=lambda x: x["weight"], reverse=True)
    return token_scores[:15]


def _generate_explanation(text: str, category: str, severity: str, highlights: List[Dict]) -> str:
    """Generate human-readable explanation."""
    if category == "no_risk":
        return "This paragraph does not contain significant risk indicators."

    category_descriptions = {
        "liability": "legal liability or financial responsibility",
        "indemnity": "indemnification obligations requiring compensation for losses",
        "termination": "contract termination or cancellation conditions",
        "ip_risk": "intellectual property rights assignment or transfer",
        "non_compete": "competitive restrictions or non-solicitation obligations",
        "confidentiality": "confidentiality or non-disclosure requirements"
    }

    # Find which trigger phrases are present
    text_lower = text.lower()
    found_triggers = []
    if category in RISK_ONTOLOGY:
        for trigger in RISK_ONTOLOGY[category]:
            if trigger in text_lower:
                found_triggers.append(trigger)

    top_tokens = [h["token"] for h in highlights[:5]]
    trigger_str = ", ".join(f'"{t}"' for t in found_triggers[:3]) if found_triggers else ", ".join(f'"{t}"' for t in top_tokens[:3])

    severity_desc = {
        "critical": "extremely high risk requiring immediate attention",
        "high": "significant risk that should be carefully reviewed",
        "medium": "moderate risk with some protective language present",
        "low": "minor risk with largely balanced terms"
    }

    explanation = (
        f"This paragraph is classified as **{category.upper()}** (Severity: {severity.upper()}) "
        f"because it contains language indicating {category_descriptions.get(category, 'legal risk')}. "
        f"Key trigger phrases: {trigger_str}. "
        f"Assessment: {severity_desc.get(severity, '')}."
    )

    return explanation


def _heuristic_only_analysis(para: Dict) -> Dict:
    """Pure heuristic analysis when torch/model not available."""
    text = para["text"]
    text_lower = text.lower()

    # Score each category
    ontology_scores = {}
    found_triggers_map = {}
    for category, triggers in RISK_ONTOLOGY.items():
        found = [t for t in triggers if t in text_lower]
        ontology_scores[category] = len(found)
        found_triggers_map[category] = found

    max_cat = max(ontology_scores, key=ontology_scores.get)
    max_score = ontology_scores[max_cat]

    if max_score >= 2:
        category = max_cat
        confidence = min(0.95, 0.7 + max_score * 0.08)
    elif max_score == 1:
        category = max_cat
        confidence = 0.65
    else:
        category = "no_risk"
        confidence = 0.7

    severity = _determine_severity(text, category, None) if TORCH_AVAILABLE else _determine_severity_simple(text, category)

    # Simple token highlighting from triggers
    highlighted_tokens = []
    if category != "no_risk":
        for trigger in found_triggers_map.get(category, []):
            highlighted_tokens.append({"token": trigger, "weight": round(0.7 + len(trigger) * 0.01, 4)})

    explanation = _generate_explanation(text, category, severity, highlighted_tokens)

    return {
        "id": para["id"],
        "text": text,
        "category": category,
        "severity": severity,
        "confidence": round(confidence, 3),
        "explanation": explanation,
        "highlighted_tokens": highlighted_tokens[:10],
    }


def _determine_severity_simple(text: str, category: str) -> str:
    """Determine severity without torch tensors."""
    if category == "no_risk":
        return "low"

    text_lower = text.lower()

    critical_signals = ["unlimited liability", "all damages", "sole risk", "indemnify against all",
                        "immediate termination", "without notice", "irrevocable", "perpetual"]
    high_signals = ["shall indemnify", "shall be liable", "may terminate", "assigns all rights",
                    "consequential damages", "full responsibility"]
    medium_signals = ["reasonable efforts", "limited to", "capped at", "subject to", "mutual"]

    critical_count = sum(1 for s in critical_signals if s in text_lower)
    high_count = sum(1 for s in high_signals if s in text_lower)
    medium_count = sum(1 for s in medium_signals if s in text_lower)

    if critical_count >= 2:
        return "critical"
    elif critical_count >= 1 or high_count >= 2:
        return "high"
    elif high_count >= 1 or (medium_count == 0 and category in ("liability", "indemnity")):
        return "high"
    elif medium_count >= 1:
        return "medium"
    else:
        return "low"
