# Legal Document Risk Analyzer

An AI-powered legal document risk analysis platform that identifies, classifies, and explains risky clauses in contracts using Legal-BERT and explainable AI techniques.

## Novel Contributions

This project extends the base paper "Risk-o-Meter" (PwC, IEEE — Doc2Vec + SVM, ~91% accuracy) with **5 patent-level improvements**:

| # | Contribution | Description |
|---|---|---|
| 1 | **Legal-BERT + Multi-Task Classification** | Joint category + severity prediction using domain-specific transformer |
| 2 | **Attention-Based Explainability (XAI)** | Token-level risk highlighting via attention weights |
| 3 | **Entity-Aware Asymmetric Risk** | Per-party risk scoring based on obligation imbalance |
| 4 | **RAG Mitigation Engine + Clause Rewriting** | Suggests safer clause alternatives from a curated repository |
| 5 | **Temporal Risk Decay Curves** | Tracks deadlines, auto-renewals, and expiring protections |

### Additional Advanced Features

- **AI-Powered Clause Rewriting** — Template-based balanced rewrites (no API keys required)
- **Negotiation Playbook Generator** — Rule-based strategies per risk category
- **Multi-Document Clause Comparison** — TF-IDF cosine similarity across contracts

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11+, FastAPI, Uvicorn |
| Frontend | React 18, Vite 5, Tailwind CSS 3 |
| ML/NLP | PyTorch, HuggingFace Transformers, Legal-BERT (`nlpaueb/legal-bert-base-uncased`) |
| Reports | ReportLab (PDF), python-pptx |

> **Note:** The system runs fully offline with a heuristic fallback mode — no API keys or GPU required for demo purposes.

## Project Structure

```
legal-risk-analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application entry point
│   │   ├── routers/
│   │   │   ├── upload.py           # Document upload & sample listing
│   │   │   ├── analyze.py          # Risk analysis endpoints
│   │   │   ├── report.py           # JSON/PDF report export
│   │   │   └── advanced.py         # Rewrite, playbook, compare APIs
│   │   └── services/
│   │       ├── parser.py           # PDF/DOCX/TXT parsing
│   │       ├── bert_engine.py      # Legal-BERT classifier (+ heuristic fallback)
│   │       ├── ner_engine.py       # Named entity recognition (parties, dates, amounts)
│   │       ├── asymmetric.py       # Per-party obligation imbalance scoring
│   │       ├── rag_engine.py       # Safe clause repository & mitigation suggestions
│   │       ├── temporal.py         # Timeline & deadline extraction
│   │       ├── clause_rewriter.py  # Template-based clause rewriting
│   │       ├── negotiation_playbook.py  # Strategy generation
│   │       └── doc_comparator.py   # Multi-document TF-IDF comparison
│   ├── training/
│   │   └── train_classifier.py     # Fine-tuning script for Legal-BERT
│   └── data/samples/               # Sample contracts (NDA, employment, service)
└── frontend/
    └── src/
        ├── App.jsx
        ├── components/Navbar.jsx
        └── pages/
            ├── Home.jsx            # Landing page
            ├── Dashboard.jsx       # Analysis overview
            ├── DocumentView.jsx    # Clause details (Explain / Rewrite / Playbook tabs)
            ├── PartyView.jsx       # Asymmetric risk visualization
            ├── Timeline.jsx        # Temporal risk decay view
            └── Compare.jsx         # Multi-document comparison
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 22+

### Backend Setup

```bash
cd legal-risk-analyzer/backend
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd legal-risk-analyzer/frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173` and proxies API calls to the backend at `http://localhost:8000`.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload a document (PDF/DOCX/TXT) |
| GET | `/api/samples` | List available sample contracts |
| POST | `/api/analyze/{doc_id}` | Run full risk analysis |
| POST | `/api/analyze-sample/{name}` | Analyze a sample contract |
| GET | `/api/report/{doc_id}` | Export analysis report (JSON/PDF) |
| POST | `/api/rewrite` | Rewrite a risky clause |
| POST | `/api/playbook` | Generate negotiation playbook |
| POST | `/api/compare` | Compare clauses across documents |

## Sample Results

| Contract | Risk Score | Imbalance |
|----------|-----------|-----------|
| Service Agreement | High | 0.71 |
| Employment Contract | Medium-High | 0.62 |
| NDA | Medium | 0.40 |

## Future Work

- Fine-tune Legal-BERT on labeled legal clause dataset (4GB GPU sufficient)
- Add contract template library
- Integrate jurisdiction-specific legal databases
- Deploy as SaaS with multi-tenant support

## License

This project is developed as an academic minor project for research and educational purposes.
