from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload, analyze, report, advanced

app = FastAPI(
    title="Legal Risk Analyzer",
    description="AI-powered legal contract risk analysis with Legal-BERT",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(analyze.router, prefix="/api", tags=["Analysis"])
app.include_router(report.router, prefix="/api", tags=["Report"])
app.include_router(advanced.router, prefix="/api", tags=["Advanced"])


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "model": "legal-bert-base-uncased"}
