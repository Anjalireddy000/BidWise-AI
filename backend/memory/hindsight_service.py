"""
hindsight_service.py  (backend/memory)

BidWise AI memory service built on Hindsight.

Public functions:
    check_connection()          -> verify the API key, URL and bank work
    retain_proposal_memory()    -> store a proposal's information in memory
    recall_proposal_memory()    -> find lessons relevant to a new RFP
    reflect_on_proposals()      -> analyze past proposals for patterns

Every public function returns a plain dict with an "ok" key and never
crashes the caller. If something goes wrong you get {"ok": False, "error": ...}.
The API key is read from backend/.env and is never printed.
"""

import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from dotenv import load_dotenv
from hindsight_client import Hindsight

try:  # works when imported as part of the package (by the FastAPI backend)
    from .memory_models import ProposalRecord, build_memory_items
except ImportError:  # works when this file is run directly as a script
    from memory_models import ProposalRecord, build_memory_items

# Load backend/.env no matter where the command is run from.
_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(_ENV_PATH, override=False)


class MemoryConfigError(RuntimeError):
    """Raised when the .env settings are missing."""


_client: Optional[Hindsight] = None


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def get_bank_id() -> str:
    return os.getenv("HINDSIGHT_BANK_ID", "bidwise-proposals")


def get_client() -> Hindsight:
    """Create the Hindsight client once and reuse it."""
    global _client
    if _client is None:
        url = os.getenv("HINDSIGHT_API_URL")
        key = os.getenv("HINDSIGHT_API_KEY")
        if not url or not key:
            raise MemoryConfigError(
                "HINDSIGHT_API_URL or HINDSIGHT_API_KEY is missing in backend/.env"
            )
        _client = Hindsight(base_url=url, api_key=key)
    return _client


def _ensure_bank() -> None:
    """Create the memory bank if it does not exist. Safe to call repeatedly."""
    try:
        get_client().create_bank(bank_id=get_bank_id(), name="BidWise Proposals")
    except MemoryConfigError:
        raise
    except Exception:
        # The bank most likely exists already. Real problems (bad key,
        # no internet) will show up in the next call, so we ignore this one.
        pass


# ----------------------------------------------------------------------
# 0. Connection check
# ----------------------------------------------------------------------
def check_connection() -> Dict[str, Any]:
    try:
        _ensure_bank()
        get_client().recall(
            bank_id=get_bank_id(),
            query="connection test",
            max_tokens=256,
            budget="low",
        )
        return {"ok": True, "bank_id": get_bank_id(), "error": None}
    except Exception as e:
        return {"ok": False, "bank_id": get_bank_id(), "error": str(e)}


# ----------------------------------------------------------------------
# 1. RETAIN
# ----------------------------------------------------------------------
def retain_proposal_memory(
    record: Union[ProposalRecord, Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Store everything we know about one proposal in Hindsight.
    Accepts a ProposalRecord or a plain dict with the same field names.
    Storing the same proposal_id again updates the old memories
    (same document_id) instead of creating duplicates.
    """
    try:
        if isinstance(record, dict):
            record = ProposalRecord(**record)
        items = build_memory_items(record)
        _ensure_bank()
        client = get_client()
    except Exception as e:
        return {"ok": False, "stored": 0, "failed": [], "error": str(e)}

    stored: List[str] = []
    failed: List[Dict[str, str]] = []
    for item in items:
        try:
            client.retain(
                bank_id=get_bank_id(),
                content=item["content"],
                context=item["context"],
                document_id=item["document_id"],
                tags=item["tags"],
            )
            stored.append(item["document_id"])
        except Exception as e:
            failed.append({"document_id": item["document_id"], "error": str(e)})

    return {
        "ok": len(stored) > 0 and not failed,
        "proposal_id": record.proposal_id,
        "stored": len(stored),
        "document_ids": stored,
        "failed": failed,
        "error": None if not failed else "some memory items failed to save",
    }


# ----------------------------------------------------------------------
# 2. RECALL
# ----------------------------------------------------------------------
def recall_proposal_memory(
    industry: str,
    rfp_category: str = "",
    requirements: Optional[List[str]] = None,
    client_name: Optional[str] = None,
    max_tokens: int = 2048,
) -> Dict[str, Any]:
    """
    Find memories relevant to a NEW RFP.

    Only memories tagged with the same industry are searched, so a lesson
    from a logistics proposal is never applied to an ecommerce RFP.

    Returns:
        {"ok": True, "found": bool,
         "memories": [{"text": ..., "type": ...}],
         "lessons_text": "- ...\n- ..."   (empty string if nothing found),
         "error": None}
    """
    if not industry or not industry.strip():
        return {
            "ok": False, "found": False, "memories": [],
            "lessons_text": "", "error": "industry is required",
        }
    try:
        query = (
            f"Lessons learned, client feedback, preferences, recommendations "
            f"and winning strategies from past {industry} proposals"
        )
        if rfp_category:
            query += f" about {rfp_category}"
        if requirements:
            query += f". The new RFP requires: {'; '.join(requirements)}"
        if client_name:
            query += f". Client: {client_name}"

        result = get_client().recall(
            bank_id=get_bank_id(),
            query=query,
            max_tokens=max_tokens,
            budget="mid",
            tags=[f"industry:{_slug(industry)}"],
            tags_match="any_strict",  # only memories that carry the tag
        )

        memories = []
        seen = set()
        for m in (result.results or []):
            text = (getattr(m, "text", "") or "").strip()
            key = text.split(" | ")[0].strip().lower()  # ignore the metadata suffix
            if text and key not in seen:
                seen.add(key)
                memories.append(
                    {"text": text, "type": str(getattr(m, "type", ""))}
                )
        lessons_text = "\n".join(f"- {m['text']}" for m in memories)
        return {
            "ok": True,
            "found": len(memories) > 0,
            "memories": memories,
            "lessons_text": lessons_text,
            "error": None,
        }
    except Exception as e:
        return {
            "ok": False, "found": False, "memories": [],
            "lessons_text": "", "error": str(e),
        }


# ----------------------------------------------------------------------
# 3. REFLECT
# ----------------------------------------------------------------------
def reflect_on_proposals(
    industry: Optional[str] = None,
    focus: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Ask Hindsight to analyze stored proposal experiences: repeated
    weaknesses, successful strategies and recommendations.
    """
    try:
        query = focus or (
            "Analyze our past proposals. What weaknesses repeat across lost "
            "proposals, which strategies worked in won proposals, and what "
            "should we do differently in future proposals?"
        )
        kwargs: Dict[str, Any] = {}
        if industry:
            kwargs["tags"] = [f"industry:{_slug(industry)}"]
            kwargs["tags_match"] = "any_strict"

        response = get_client().reflect(
            bank_id=get_bank_id(),
            query=query,
            budget="mid",
            context="Advising a team that is preparing a new RFP response",
            **kwargs,
        )
        sources = [str(s) for s in (getattr(response, "based_on", None) or [])]
        return {"ok": True, "text": response.text, "sources": sources, "error": None}
    except Exception as e:
        return {"ok": False, "text": "", "sources": [], "error": str(e)}


# ----------------------------------------------------------------------
# Live demo: python backend\memory\hindsight_service.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    try:
        from .memory_models import get_sample_records
    except ImportError:
        from memory_models import get_sample_records

    print("1) Checking connection...")
    status = check_connection()
    print("   ", status)
    if not status["ok"]:
        raise SystemExit("Connection failed - fix this before continuing.")

    print("\n2) Retaining sample proposal P-001 (lost ecommerce proposal)...")
    p1 = get_sample_records()[0]
    result = retain_proposal_memory(p1)
    print("    stored:", result["stored"], "| ok:", result["ok"])
    if result["failed"]:
        print("    failures:", result["failed"])

    print("\n3) Recalling for a NEW ecommerce RFP (waiting for Hindsight to index)...")
    recalled = {}
    for attempt in range(1, 7):
        recalled = recall_proposal_memory(
            industry="ecommerce",
            rfp_category="online store",
            requirements=["secure payments", "order tracking"],
        )
        if recalled["found"]:
            break
        print(f"    nothing yet, waiting 5s (try {attempt}/6)...")
        time.sleep(5)
    print("    found:", recalled["found"], "| memories:", len(recalled["memories"]))
    print(recalled["lessons_text"][:1200])

    print("\n4) Recalling for an UNRELATED industry (should find nothing)...")
    other = recall_proposal_memory(industry="healthcare", rfp_category="patient portal")
    print("    found:", other["found"])

    print("\n5) Reflecting on stored proposals...")
    reflection = reflect_on_proposals()
    print("    ok:", reflection["ok"])
    print(reflection["text"][:1500] or reflection["error"])