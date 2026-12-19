
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from tempfile import NamedTemporaryFile

from document_processing.extractor import extract_text

app = FastAPI(title="BidWise-AI Backend")


@app.get("/")
def home():
    return {"message": "BidWise-AI Backend is running"}


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in [".pdf", ".docx"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded document is empty"
        )

    try:
        with NamedTemporaryFile(
            suffix=extension,
            delete=True
        ) as temp_file:

            temp_file.write(content)
            temp_file.flush()

            extracted_text = extract_text(temp_file.name)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No text found in document"
            )

        return {
            "filename": file.filename,
            "status": "success",
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {error}"
        )
