"""
memory_models.py  (backend/memory)

Data model for BidWise AI's memory system.
- ProposalRecord: all the information we know about one proposal.
- build_memory_items(): converts a record into small, self-contained
  memory items ready to be retained in Hindsight (done in Phase 4).
- Synthetic (fictional) sample data for testing and the demo.

This file does NOT talk to Hindsight, so it can be tested on its own.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

VALID_OUTCOMES = ("won", "lost", "pending")


@dataclass
class ProposalRecord:
    proposal_id: str                      # e.g. "P-001"
    industry: str                         # e.g. "ecommerce"
    rfp_category: str                     # e.g. "online retail platform"
    client_name: str                      # fictional client name
    requirements: List[str] = field(default_factory=list)
    client_preferences: List[str] = field(default_factory=list)
    outcome: str = "pending"              # won / lost / pending
    outcome_reason: Optional[str] = None  # why it was won or lost
    feedback: Optional[str] = None        # feedback typed by the user
    lessons_learned: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    winning_strategies: List[str] = field(default_factory=list)


def _slug(text: str) -> str:
    """'Online Retail Platform' -> 'online-retail-platform' (safe for tags/IDs)."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _join(items: List[str]) -> str:
    return "; ".join(i.strip() for i in items if i and i.strip())


def build_memory_items(record: ProposalRecord) -> List[Dict]:
    """
    Convert one ProposalRecord into a list of memory items.
    Each item is a dict with: document_id, content, context, tags.
    """
    if record.outcome not in VALID_OUTCOMES:
        raise ValueError(
            f"outcome must be one of {VALID_OUTCOMES}, got '{record.outcome}'"
        )

    pid = record.proposal_id
    label = (
        f"Proposal {pid} ({record.industry}, {record.rfp_category}, "
        f"client {record.client_name})"
    )
    base_tags = [
        f"proposal:{_slug(pid)}",
        f"industry:{_slug(record.industry)}",
        f"category:{_slug(record.rfp_category)}",
        f"outcome:{record.outcome}",
    ]
    items: List[Dict] = []

    def add(kind: str, content: str) -> None:
        items.append(
            {
                "document_id": f"{_slug(pid)}-{kind}",
                "content": content,
                "context": f"BidWise proposal history: {kind}",
                "tags": base_tags + [f"kind:{kind}"],
            }
        )

    add(
        "overview",
        f"{label} was prepared in response to an RFP. "
        f"Current status: {record.outcome}.",
    )

    if record.requirements:
        add(
            "requirements",
            f"{label} had these RFP requirements: {_join(record.requirements)}.",
        )

    if record.client_preferences:
        add(
            "preferences",
            f"{label}: the client expressed these preferences: "
            f"{_join(record.client_preferences)}.",
        )

    if record.outcome != "pending":
        text = f"{label} was marked as {record.outcome}."
        if record.outcome_reason:
            text += f" Reason for the {record.outcome} outcome: {record.outcome_reason}"
        add("outcome", text)

    if record.feedback:
        add("feedback", f"{label} received this feedback: {record.feedback}")

    if record.lessons_learned:
        add(
            "lessons",
            f"Lesson learned from {label}, which was {record.outcome}: "
            f"{_join(record.lessons_learned)}.",
        )

    if record.recommendations:
        add(
            "recommendations",
            f"Recommendations for future {record.industry} proposals, "
            f"based on {label}: {_join(record.recommendations)}.",
        )

    if record.outcome == "won" and record.winning_strategies:
        add(
            "strategy",
            f"Successful strategies from {label}, which was won: "
            f"{_join(record.winning_strategies)}.",
        )

    return items


# ----------------------------------------------------------------------
# Synthetic sample data (all names are fictional)
# ----------------------------------------------------------------------
def get_sample_records() -> List[ProposalRecord]:
    p1 = ProposalRecord(
        proposal_id="P-001",
        industry="ecommerce",
        rfp_category="online retail platform",
        client_name="ShopNest Retail",
        requirements=[
            "product catalog with search and filters",
            "secure online payments",
            "order tracking",
            "support for 50,000 concurrent users",
            "admin dashboard",
        ],
        client_preferences=[
            "delivery in three phased milestones",
            "fixed-price contract",
        ],
        outcome="lost",
        outcome_reason=(
            "the security architecture and data protection measures were "
            "not explained sufficiently."
        ),
        feedback=(
            "The proposal did not explain the security architecture and "
            "data protection measures sufficiently."
        ),
        lessons_learned=[
            "always include a dedicated security architecture section "
            "covering encryption in transit and at rest, secure payment "
            "handling, access control and incident response"
        ],
        recommendations=[
            "add a security and data protection section to every ecommerce "
            "proposal",
            "state compliance measures for payment data",
        ],
    )

    p2 = ProposalRecord(
        proposal_id="P-002",
        industry="ecommerce",
        rfp_category="marketplace platform",
        client_name="UrbanCart Ltd",
        requirements=[
            "mobile-first storefront",
            "multi-vendor marketplace",
            "inventory synchronization",
        ],
        client_preferences=["weekly progress reports"],
        outcome="won",
        outcome_reason=(
            "a clear phased roadmap with milestone pricing and a detailed "
            "scalability plan."
        ),
        feedback=(
            "The client said the phased roadmap and scalability plan gave "
            "them confidence."
        ),
        winning_strategies=[
            "milestone-based timeline with a fixed price per milestone",
            "included a load-testing plan",
        ],
    )

    p3 = ProposalRecord(
        proposal_id="P-003",
        industry="logistics",
        rfp_category="fleet management",
        client_name="SwiftFreight Logistics",
        requirements=["real-time fleet tracking", "route optimization"],
        outcome="lost",
        outcome_reason="pricing was unclear and no implementation timeline was given.",
        feedback="The pricing breakdown was unclear and there was no timeline.",
        lessons_learned=[
            "always provide an itemized pricing table and an implementation "
            "timeline"
        ],
        recommendations=["include a week-by-week delivery schedule"],
    )
    return [p1, p2, p3]


if __name__ == "__main__":
    total = 0
    for rec in get_sample_records():
        items = build_memory_items(rec)
        total += len(items)
        print(f"{rec.proposal_id}: {len(items)} memory items")

    print("\n--- All memory items for P-001 ---")
    for item in build_memory_items(get_sample_records()[0]):
        print(f"\n[{item['document_id']}]")
        print("TAGS   :", item["tags"])
        print("CONTENT:", item["content"])

    print(f"\nTotal memory items across all samples: {total}")