
import os
import re
import asyncio
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from dotenv import load_dotenv
from hindsight_client import Hindsight

try:
    from .memory_models import ProposalRecord, build_memory_items
except ImportError:
    from memory_models import ProposalRecord, build_memory_items


# ---------------------------------------------------------
# ENVIRONMENT CONFIGURATION
# ---------------------------------------------------------

_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(_ENV_PATH, override=False)


class MemoryConfigError(RuntimeError):
    """Raised when Hindsight configuration is missing."""


# ---------------------------------------------------------
# CLIENT CONFIGURATION
# ---------------------------------------------------------

_client: Optional[Hindsight] = None


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def get_bank_id() -> str:
    return os.getenv("HINDSIGHT_BANK_ID", "bidwise-proposals")


def get_client() -> Hindsight:
    global _client

    if _client is None:
        url = os.getenv("HINDSIGHT_API_URL")
        key = os.getenv("HINDSIGHT_API_KEY")

        if not url or not key:
            raise MemoryConfigError(
                "HINDSIGHT_API_URL or HINDSIGHT_API_KEY "
                "is missing in backend/.env"
            )

        _client = Hindsight(
            base_url=url,
            api_key=key,
        )

    return _client


# ---------------------------------------------------------
# CREATE / VERIFY MEMORY BANK
# ---------------------------------------------------------

async def _ensure_bank() -> None:
    """Create or update the BidWise memory bank asynchronously."""

    client = get_client()

    await client.acreate_bank(
        bank_id=get_bank_id(),
        name="BidWise Proposals",
    )


# ---------------------------------------------------------
# 1. CONNECTION CHECK
# ---------------------------------------------------------

async def check_connection() -> Dict[str, Any]:
    """Verify the Hindsight cloud connection."""

    try:
        await _ensure_bank()

        client = get_client()

        await client.arecall(
            bank_id=get_bank_id(),
            query="BidWise connection test",
            max_tokens=256,
            budget="low",
        )

        return {
            "ok": True,
            "bank_id": get_bank_id(),
            "error": None,
        }

    except Exception as e:
        return {
            "ok": False,
            "bank_id": get_bank_id(),
            "error": str(e),
        }


# ---------------------------------------------------------
# 2. RETAIN PROPOSAL MEMORY
# ---------------------------------------------------------

async def retain_proposal_memory(
    record: Union[ProposalRecord, Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Store proposal feedback and lessons in Hindsight.

    Memory categories:
        - Overview
        - Requirements
        - Client preferences
        - Outcome
        - Feedback
        - Lessons learned
        - Recommendations
        - Winning strategies
    """

    proposal_id = (
        record.get("proposal_id")
        if isinstance(record, dict)
        else getattr(record, "proposal_id", None)
    )

    try:
        if isinstance(record, dict):
            record = ProposalRecord(**record)

        items = build_memory_items(record)

        await _ensure_bank()

    except Exception as e:
        return {
            "ok": False,
            "proposal_id": proposal_id,
            "stored": 0,
            "document_ids": [],
            "failed": [],
            "error": str(e),
        }

    client = get_client()

    stored: List[str] = []
    failed: List[Dict[str, str]] = []

    for item in items:
        try:
            await client.aretain(
                bank_id=get_bank_id(),
                content=item["content"],
                context=item["context"],
                document_id=item["document_id"],
                tags=item["tags"],
            )

            stored.append(item["document_id"])

        except Exception as e:
            failed.append({
                "document_id": item["document_id"],
                "error": str(e),
            })

    return {
        "ok": len(stored) > 0 and len(failed) == 0,
        "proposal_id": record.proposal_id,
        "stored": len(stored),
        "document_ids": stored,
        "failed": failed,
        "error": (
            None if not failed
            else "Some memory items failed to save"
        ),
    }


# ---------------------------------------------------------
# 3. RECALL PROPOSAL MEMORY
# ---------------------------------------------------------

async def recall_proposal_memory(
    industry: str,
    rfp_category: str = "",
    requirements: Optional[List[str]] = None,
    client_name: Optional[str] = None,
    max_tokens: int = 2048,
) -> Dict[str, Any]:
    """Retrieve relevant lessons from previous proposals."""

    if not industry or not industry.strip():
        return {
            "ok": False,
            "found": False,
            "memories": [],
            "lessons_text": "",
            "error": "industry is required",
        }

    try:
        query = (
            f"Lessons learned, client feedback, preferences, "
            f"recommendations and winning strategies from "
            f"past {industry} proposals"
        )

        if rfp_category:
            query += f" about {rfp_category}"

        if requirements:
            query += (
                ". The new RFP requires: "
                + "; ".join(requirements)
            )

        if client_name:
            query += f". Client: {client_name}"

        client = get_client()

        result = await client.arecall(
            bank_id=get_bank_id(),
            query=query,
            max_tokens=max_tokens,
            budget="mid",
            tags=[f"industry:{_slug(industry)}"],
            tags_match="any_strict",
        )

        memories = []
        seen = set()

        for memory in (getattr(result, "results", None) or []):
            memory_text = (
                getattr(memory, "text", "") or ""
            ).strip()

            key = memory_text.split(" | ")[0].strip().lower()

            if memory_text and key not in seen:
                seen.add(key)

                memories.append({
                    "text": memory_text,
                    "type": str(
                        getattr(memory, "type", "")
                    ),
                })

        lessons_text = "\n".join(
            f"- {memory['text']}"
            for memory in memories
        )

        return {
            "ok": True,
            "found": len(memories) > 0,
            "memories": memories,
            "lessons_text": lessons_text,
            "error": None,
        }

    except Exception as e:
        return {
            "ok": False,
            "found": False,
            "memories": [],
            "lessons_text": "",
            "error": str(e),
        }


# ---------------------------------------------------------
# 4. REFLECT ON PROPOSALS
# ---------------------------------------------------------

async def reflect_on_proposals(
    industry: Optional[str] = None,
    focus: Optional[str] = None,
) -> Dict[str, Any]:
    """Analyze stored proposal experiences."""

    try:
        query = focus or (
            "Analyze our past proposals. What weaknesses repeat "
            "across lost proposals, which strategies worked in "
            "won proposals, and what should we do differently "
            "in future proposals?"
        )

        kwargs: Dict[str, Any] = {}

        if industry:
            kwargs["tags"] = [
                f"industry:{_slug(industry)}"
            ]
            kwargs["tags_match"] = "any_strict"

        client = get_client()

        response = await client.areflect(
            bank_id=get_bank_id(),
            query=query,
            budget="mid",
            context=(
                "Advising a team preparing a new RFP response"
            ),
            **kwargs,
        )

        sources = [
            str(source)
            for source in (
                getattr(response, "based_on", None) or []
            )
        ]

        return {
            "ok": True,
            "text": getattr(response, "text", ""),
            "sources": sources,
            "error": None,
        }

    except Exception as e:
        return {
            "ok": False,
            "text": "",
            "sources": [],
            "error": str(e),
        }


# ---------------------------------------------------------
# 5. LIVE TEST
# ---------------------------------------------------------

async def main():
    try:
        from .memory_models import get_sample_records
    except ImportError:
        from memory_models import get_sample_records

    print("\n1. Checking Hindsight connection...")

    status = await check_connection()
    print(status)

    if not status["ok"]:
        raise SystemExit("Hindsight connection failed.")

    print("\n2. Retaining sample proposal...")

    sample = get_sample_records()[0]
    result = await retain_proposal_memory(sample)

    print("Stored:", result["stored"])
    print("Success:", result["ok"])

    if result["failed"]:
        print("Failures:", result["failed"])

    print("\n3. Recalling proposal lessons...")

    recalled = await recall_proposal_memory(
        industry="ecommerce",
        rfp_category="online store",
        requirements=[
            "secure payments",
            "order tracking",
        ],
    )

    print("Found:", recalled["found"])
    print(recalled["lessons_text"][:1200])

    print("\n4. Testing industry filtering...")

    other = await recall_proposal_memory(
        industry="healthcare",
        rfp_category="patient portal",
    )

    print("Healthcare memories found:", other["found"])

    print("\n5. Reflecting on past proposals...")

    reflection = await reflect_on_proposals()

    print("Success:", reflection["ok"])
    print(reflection["text"][:1500] or reflection["error"])


if __name__ == "__main__":
    asyncio.run(main())
