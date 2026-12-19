
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.requirement_extractor import extract_requirements
from app.services.summary_generator import generate_rfp_summary

router = APIRouter()


class RFPAnalysisRequest(BaseModel):
    text: str


@router.post("/analyze-rfp")
def analyze_rfp(request: RFPAnalysisRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="RFP text cannot be empty"
        )

    return extract_requirements(request.text)


@router.post("/rfp-summary")
def rfp_summary(request: RFPAnalysisRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="RFP text cannot be empty"
        )

    analysis = extract_requirements(request.text)

    summary = generate_rfp_summary(
        request.text,
        analysis
    )

    return summary
