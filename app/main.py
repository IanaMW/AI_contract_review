from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.config import get_settings
from app.schemas.review import ImportKnowledgeResponse, ReviewRequest, ReviewResponse
from app.services.review_service import ReviewService

app = FastAPI(title="AI Contract Review", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/knowledge/import", response_model=ImportKnowledgeResponse)
async def import_knowledge(file: UploadFile = File(...)) -> ImportKnowledgeResponse:
    settings = get_settings()
    target_path = settings.knowledge_raw_dir / f"{uuid4().hex}_{file.filename}"
    target_path.write_bytes(await file.read())
    service = ReviewService(settings)
    imported = service.import_knowledge_file(target_path)
    return ImportKnowledgeResponse(imported_chunks=imported, filename=file.filename or target_path.name)


@app.post("/contracts/upload")
async def upload_contract(file: UploadFile = File(...)) -> dict[str, str]:
    settings = get_settings()
    contract_id = uuid4().hex
    filename = file.filename or f"{contract_id}.txt"
    target_path = settings.contracts_dir / f"{contract_id}_{filename}"
    target_path.write_bytes(await file.read())
    return {"contract_id": contract_id, "path": str(target_path)}


@app.post("/review/rag", response_model=ReviewResponse)
def review_rag(request: ReviewRequest) -> ReviewResponse:
    return ReviewService(get_settings()).review(request, mode="rag")


@app.post("/review/chunk", response_model=ReviewResponse)
def review_chunk(request: ReviewRequest) -> ReviewResponse:
    return ReviewService(get_settings()).review(request, mode="chunk")


@app.post("/review/hybrid", response_model=ReviewResponse)
def review_hybrid(request: ReviewRequest) -> ReviewResponse:
    return ReviewService(get_settings()).review(request, mode="hybrid")


@app.get("/reports/{report_id}")
def download_report(report_id: str) -> FileResponse:
    report_path = get_settings().reports_dir / f"{report_id}.md"
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(Path(report_path), media_type="text/markdown", filename=report_path.name)
