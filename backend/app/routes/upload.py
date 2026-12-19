
from fastapi import APIRouter, UploadFile, File, HTTPException
import pymupdf

from app.ai_engine.proposal_service import proposal_service

router = APIRouter()


async def extract_pdf_text(file: UploadFile):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    try:
        with pymupdf.open(stream=content, filetype="pdf") as document:
            extracted_text = "\n".join(
                page.get_text("text") for page in document
            )
            total_pages = len(document)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF."
            )

        return extracted_text, total_pages

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid or unreadable PDF file."
        )


@router.post("/upload-rfp")
async def upload_rfp(file: UploadFile = File(...)):
    extracted_text, total_pages = await extract_pdf_text(file)

    return {
        "success": True,
        "filename": file.filename,
        "total_pages": total_pages,
        "total_characters": len(extracted_text),
        "extracted_text": extracted_text
    }


@router.post("/upload-and-analyze")
async def upload_and_analyze_rfp(file: UploadFile = File(...)):
    extracted_text, total_pages = await extract_pdf_text(file)

    try:
        analysis = proposal_service.analyze_rfp(extracted_text)

        return {
            "success": True,
            "filename": file.filename,
            "total_pages": total_pages,
            "total_characters": len(extracted_text),
            "analysis": analysis,
            "human_review_required": True
        }

    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"AI analysis failed: {str(exc)}"
        )
