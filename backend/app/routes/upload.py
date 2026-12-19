
from fastapi import APIRouter, UploadFile, File, HTTPException
import pymupdf

from app.services.requirement_extractor import extract_requirements
from app.services.summary_generator import generate_rfp_summary

router = APIRouter()


@router.post("/upload-rfp")
async def upload_rfp(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    try:
        document = pymupdf.open(
            stream=content,
            filetype="pdf"
        )

        extracted_text = "\n".join(
            page.get_text() for page in document
        )

        total_pages = len(document)
        document.close()

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF"
            )

        return {
            "success": True,
            "filename": file.filename,
            "total_pages": total_pages,
            "total_characters": len(extracted_text),
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid or unreadable PDF file"
        )


@router.post("/upload-and-analyze")
async def upload_and_analyze_rfp(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    try:
        document = pymupdf.open(
            stream=content,
            filetype="pdf"
        )

        extracted_text = "\n".join(
            page.get_text() for page in document
        )

        total_pages = len(document)
        document.close()

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF"
            )

        # Step 1: Extract requirements
        analysis_result = extract_requirements(extracted_text)

        # Step 2: Generate structured summary
        summary_result = generate_rfp_summary(
            extracted_text,
            analysis_result
        )

        return {
            "success": True,
            "filename": file.filename,
            "total_pages": total_pages,
            "total_characters": len(extracted_text),
            "analysis": analysis_result,
            "summary": summary_result["summary"]
        }

    except HTTPException:
        raise

    except Exception as e:
     print("UPLOAD AND ANALYZE ERROR:", repr(e))
    raise HTTPException(
        status_code=500,
        detail=f"Internal error: {str(e)}"
    )