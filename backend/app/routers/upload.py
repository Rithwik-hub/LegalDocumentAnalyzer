import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.parser import parse_document

router = APIRouter()

# In-memory store for uploaded documents
documents_store = {}


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith((".pdf", ".docx")):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size exceeds 10MB limit")

    doc_id = str(uuid.uuid4())
    file_ext = file.filename.rsplit(".", 1)[-1].lower()

    try:
        parsed = parse_document(content, file_ext)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse document: {str(e)}")

    documents_store[doc_id] = {
        "filename": file.filename,
        "text": parsed["text"],
        "paragraphs": parsed["paragraphs"],
    }

    return {
        "doc_id": doc_id,
        "filename": file.filename,
        "text": parsed["text"],
        "paragraphs": parsed["paragraphs"],
        "paragraph_count": len(parsed["paragraphs"]),
    }


@router.get("/samples")
def list_samples():
    return {
        "samples": [
            {"name": "service_agreement", "label": "Service Agreement (High Liability)"},
            {"name": "nda", "label": "Non-Disclosure Agreement"},
            {"name": "employment", "label": "Employment Contract"},
        ]
    }
