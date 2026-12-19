
from typing import Any, Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.ai_engine.proposal_service import proposal_service
from memory.hindsight_service import (
    recall_proposal_memory,
    retain_proposal_memory,
    reflect_on_proposals,
    check_connection,
)
from memory.memory_models import ProposalRecord

router = APIRouter()


# ---------------------------------------------------------
# REQUEST MODELS
# ---------------------------------------------------------

class RFPAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1)


class ProposalRequest(BaseModel):
    rfp_analysis: dict[str, Any]
    company_profile: dict[str, Any]

    industry: Optional[str] = None
    rfp_category: Optional[str] = None
    client_name: Optional[str] = None
    requirements: list[str] = Field(default_factory=list)

    memory_context: str = "No previous lessons supplied."


class CoverageRequest(BaseModel):
    requirements: Any
    proposal: dict[str, Any]


class ProposalFeedbackRequest(BaseModel):
    proposal_id: str
    industry: str
    rfp_category: str
    client_name: str

    requirements: list[str] = Field(default_factory=list)
    client_preferences: list[str] = Field(default_factory=list)

    outcome: Literal["won", "lost", "pending"] = "pending"
    outcome_reason: Optional[str] = None
    feedback: Optional[str] = None

    lessons_learned: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    winning_strategies: list[str] = Field(default_factory=list)


# ---------------------------------------------------------
# 1. ANALYZE RFP
# ---------------------------------------------------------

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
        raise HTTPException(
            status_code=500,
            detail=f"RFP analysis failed: {str(exc)}"
        )


# ---------------------------------------------------------
# 2. GENERATE PROPOSAL WITH HINDSIGHT MEMORY
# ---------------------------------------------------------

@router.post("/generate-proposal")
async def generate_proposal(request: ProposalRequest):
    try:
        memory_result = {
            "ok": False,
            "found": False,
            "lessons_text": "",
            "memories": [],
            "error": None,
            "status": "skipped"
        }

        memory_context = request.memory_context or ""

        if request.industry and request.industry.strip():
            memory_result = await recall_proposal_memory(
                industry=request.industry,
                rfp_category=request.rfp_category or "",
                requirements=request.requirements,
                client_name=request.client_name
            )

            if memory_result.get("ok") and memory_result.get("found"):
                memory_context += (
                    "\n\nRelevant lessons from previous proposals:\n"
                    + memory_result.get("lessons_text", "")
                )

            memory_result["status"] = (
                "success" if memory_result.get("ok")
                else "unavailable"
            )

        # Keep synchronous Groq processing outside the event loop.
        result = await run_in_threadpool(
            proposal_service.generate_proposal,
            rfp_analysis=request.rfp_analysis,
            company_profile=request.company_profile,
            memory_context=(
                memory_context or "No previous lessons supplied."
            )
        )

        return {
            "success": True,
            "proposal": result,
            "human_review_required": True,
            "memory": {
                "status": memory_result["status"],
                "lessons_found": memory_result.get("found", False),
                "lessons": memory_result.get("memories", []),
                "error": memory_result.get("error")
            }
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Proposal generation failed: {str(exc)}"
        )


# ---------------------------------------------------------
# 3. ANALYZE PROPOSAL COVERAGE
# ---------------------------------------------------------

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
        raise HTTPException(
            status_code=500,
            detail=f"Coverage analysis failed: {str(exc)}"
        )


# ---------------------------------------------------------
# 4. RFP SUMMARY
# ---------------------------------------------------------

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
        raise HTTPException(
            status_code=500,
            detail=f"RFP summary failed: {str(exc)}"
        )


# ---------------------------------------------------------
# 5. SAVE PROPOSAL FEEDBACK TO HINDSIGHT
# ---------------------------------------------------------

@router.post("/proposal-feedback")
async def save_proposal_feedback(request: ProposalFeedbackRequest):
    try:
        record = ProposalRecord(**request.model_dump())

        result = await retain_proposal_memory(record)

        return {
            "success": result.get("ok", False),
            "message": (
                "Proposal feedback stored in Hindsight."
                if result.get("ok")
                else "Could not completely store proposal feedback."
            ),
            "memory_result": result
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Saving proposal feedback failed: {str(exc)}"
        )


# ---------------------------------------------------------
# 6. GET MEMORY INSIGHTS
# ---------------------------------------------------------

@router.get("/memory-insights")
async def get_memory_insights(
    industry: Optional[str] = None,
    focus: Optional[str] = None
):
    result = await reflect_on_proposals(
        industry=industry,
        focus=focus
    )

    return {
        "success": result.get("ok", False),
        "insights": result.get("text", ""),
        "sources": result.get("sources", []),
        "error": result.get("error")
    }


# ---------------------------------------------------------
# 7. CHECK HINDSIGHT CONNECTION
# ---------------------------------------------------------

@router.get("/memory-health")
async def memory_health():
    result = await check_connection()

    return {
        "success": result.get("ok", False),
        "service": "Hindsight Memory",
        "bank_id": result.get("bank_id"),
        "error": result.get("error")
    }
