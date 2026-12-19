
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any

from app.ai_engine.proposal_service import proposal_service

router = APIRouter()


class RFPAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1)


class ProposalRequest(BaseModel):
    rfp_analysis: dict[str, Any]
    company_profile: dict[str, Any]
    memory_context: str = "No previous lessons supplied."


class CoverageRequest(BaseModel):
    requirements: Any
    proposal: dict[str, Any]


@router.post("/analyze-rfp")
def analyze_rfp(request: RFPAnalysisRequest):
    try:
        result = proposal_service.analyze_rfp(request.text)
        return {
            "success": True,
            "analysis": result
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"RFP analysis failed: {str(exc)}")


@router.post("/generate-proposal")
def generate_proposal(request: ProposalRequest):
    try:
        result = proposal_service.generate_proposal(
            rfp_analysis=request.rfp_analysis,
            company_profile=request.company_profile,
            memory_context=request.memory_context
        )
        return {
            "success": True,
            "proposal": result,
            "human_review_required": True
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Proposal generation failed: {str(exc)}")


@router.post("/analyze-coverage")
def analyze_coverage(request: CoverageRequest):
    try:
        result = proposal_service.analyze_coverage(
            requirements=request.requirements,
            proposal=request.proposal
        )
        return {
            "success": True,
            "coverage": result
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Coverage analysis failed: {str(exc)}")


@router.post("/rfp-summary")
def rfp_summary(request: RFPAnalysisRequest):
    try:
        result = proposal_service.analyze_rfp(request.text)
        return {
            "success": True,
            "summary": result
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"RFP summary failed: {str(exc)}")
