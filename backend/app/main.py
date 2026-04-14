from pathlib import Path
import sqlite3
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.database import (
    UPLOAD_DIR,
    delete_template_record,
    get_connection,
    get_template,
    init_storage,
    insert_template,
    list_templates as fetch_templates,
)
from app.document_parser import UnsupportedFileType, clean_text, extract_text
from app.matcher import find_similar_templates
from app.models import MatchItem, MatchResponse, Template, TemplateRead


app = FastAPI(title="Similar Document Template Matching API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_storage()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/templates", response_model=TemplateRead)
async def upload_template(
    name: str = Form(...),
    category: str = Form("General"),
    file: UploadFile = File(...),
    connection: sqlite3.Connection = Depends(get_connection),
) -> TemplateRead:
    saved_path = await _save_upload(file)
    extracted_text = _extract_or_400(saved_path)

    if not clean_text(extracted_text):
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="No readable text found in this file.")

    template = Template(
        name=name.strip(),
        category=category.strip() or "General",
        file_name=file.filename or saved_path.name,
        file_path=str(saved_path),
        extracted_text=extracted_text,
    )
    template = insert_template(connection, template)
    return _to_template_read(template)


@app.get("/templates", response_model=list[TemplateRead])
def list_templates(connection: sqlite3.Connection = Depends(get_connection)) -> list[TemplateRead]:
    templates = fetch_templates(connection)
    return [_to_template_read(template) for template in templates]


@app.delete("/templates/{template_id}")
def delete_template(template_id: int, connection: sqlite3.Connection = Depends(get_connection)) -> dict[str, str]:
    template = get_template(connection, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found.")

    Path(template.file_path).unlink(missing_ok=True)
    delete_template_record(connection, template_id)
    return {"message": "Template deleted successfully."}


@app.post("/match", response_model=MatchResponse)
async def match_document(
    file: UploadFile = File(...),
    connection: sqlite3.Connection = Depends(get_connection),
) -> MatchResponse:
    templates = fetch_templates(connection)
    if not templates:
        raise HTTPException(status_code=400, detail="Upload at least one template before matching.")

    saved_path = await _save_upload(file, prefix="match")
    extracted_text = _extract_or_400(saved_path)
    saved_path.unlink(missing_ok=True)

    cleaned_text = clean_text(extracted_text)
    if not cleaned_text:
        raise HTTPException(status_code=400, detail="No readable text found in this file.")

    threshold = 50.0
    scores = find_similar_templates(extracted_text, templates, top_n=5)
    top_matches = [
        MatchItem(
            template_id=score.template.id or 0,
            template_name=score.template.name,
            category=score.template.category,
            similarity=score.similarity,
        )
        for score in scores
    ]
    best_match = top_matches[0] if top_matches else None
    status = "matched" if best_match and best_match.similarity >= threshold else "not_matched"

    return MatchResponse(
        status=status,
        best_match=best_match if status == "matched" else None,
        top_matches=top_matches,
        uploaded_text_length=len(cleaned_text),
        threshold=threshold,
    )


async def _save_upload(file: UploadFile, prefix: str = "template") -> Path:
    original_name = Path(file.filename or "document").name
    suffix = Path(original_name).suffix.lower()
    file_name = f"{prefix}_{uuid4().hex}{suffix}"
    saved_path = UPLOAD_DIR / file_name

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    saved_path.write_bytes(content)
    return saved_path


def _extract_or_400(file_path: Path) -> str:
    try:
        return extract_text(file_path)
    except UnsupportedFileType as exc:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="Could not read this document.") from exc


def _to_template_read(template: Template) -> TemplateRead:
    return TemplateRead(
        id=template.id or 0,
        name=template.name,
        category=template.category,
        file_name=template.file_name,
        created_at=template.created_at,
        text_length=len(clean_text(template.extracted_text)),
    )
