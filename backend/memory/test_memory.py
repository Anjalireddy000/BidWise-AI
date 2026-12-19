
"""
Offline and live tests for BidWise Hindsight memory service.

Run from project root:
    python -m pytest backend/memory/test_memory.py -v

Live tests:
    $env:RUN_LIVE="1"
    python -m pytest backend/memory/test_memory.py -v -s
"""

import os
import time
import asyncio
from types import SimpleNamespace

import pytest

from memory import hindsight_service as hs
from memory.memory_models import build_memory_items, get_sample_records


live = pytest.mark.skipif(
    os.getenv("RUN_LIVE") != "1",
    reason="set RUN_LIVE=1 to run live tests"
)


# ---------------------------------------------------------
# Fake asynchronous Hindsight client
# ---------------------------------------------------------

class FakeClient:

    def __init__(self, recall_results=None, fail=False, fail_retain_for=None):
        self.recall_results = recall_results or []
        self.fail = fail
        self.fail_retain_for = fail_retain_for
        self.retained = []
        self.recall_calls = []

    async def acreate_bank(self, **kwargs):
        return None

    async def aretain(self, **kwargs):
        if self.fail:
            raise RuntimeError("boom")

        if (
            self.fail_retain_for
            and kwargs.get("document_id") == self.fail_retain_for
        ):
            raise RuntimeError("bad item")

        self.retained.append(kwargs)

    async def arecall(self, **kwargs):
        self.recall_calls.append(kwargs)

        if self.fail:
            raise RuntimeError("boom")

        return SimpleNamespace(results=self.recall_results)

    async def areflect(self, **kwargs):
        if self.fail:
            raise RuntimeError("boom")

        return SimpleNamespace(
            text="Reflection text",
            based_on=None
        )


def _run(coroutine):
    """Run an async service function in these synchronous tests."""
    return asyncio.run(coroutine)


def _mem(text, kind="world"):
    return SimpleNamespace(text=text, type=kind)


@pytest.fixture
def fake(monkeypatch):
    client = FakeClient()
    monkeypatch.setattr(hs, "get_client", lambda: client)
    return client


# ---------------------------------------------------------
# Offline: data model
# ---------------------------------------------------------

def test_sample_records_produce_expected_item_counts():
    counts = [
        len(build_memory_items(record))
        for record in get_sample_records()
    ]

    assert counts == [7, 6, 6]


def test_invalid_outcome_raises():
    record = get_sample_records()[0]
    record.outcome = "maybe"

    with pytest.raises(ValueError):
        build_memory_items(record)


def test_pending_proposal_has_no_outcome_memory():
    record = get_sample_records()[0]
    record.outcome = "pending"

    ids = [
        item["document_id"]
        for item in build_memory_items(record)
    ]

    assert "p-001-outcome" not in ids


# ---------------------------------------------------------
# Offline: retain
# ---------------------------------------------------------

def test_retain_stores_all_items(fake):
    result = _run(
        hs.retain_proposal_memory(get_sample_records()[0])
    )

    expected_count = len(build_memory_items(get_sample_records()[0]))

    assert result["ok"] is True
    assert result["stored"] == expected_count

    ids = [item["document_id"] for item in fake.retained]

    assert "p-001-lessons" in ids
    assert all(
        "industry:ecommerce" in item["tags"]
        for item in fake.retained
    )


def test_retain_accepts_plain_dict(fake):
    data = {
        "proposal_id": "P-900",
        "industry": "ecommerce",
        "rfp_category": "online store",
        "client_name": "TestCo",
        "outcome": "lost",
        "feedback": "Security section was weak.",
    }

    result = _run(hs.retain_proposal_memory(data))

    assert result["ok"] is True
    assert result["stored"] == len(
        build_memory_items(hs.ProposalRecord(**data))
    )


def test_retain_partial_failure_is_reported(fake):
    fake.fail_retain_for = "p-001-lessons"

    result = _run(
        hs.retain_proposal_memory(get_sample_records()[0])
    )

    expected_count = len(build_memory_items(get_sample_records()[0]))

    assert result["ok"] is False
    assert result["stored"] == expected_count - 1
    assert len(result["failed"]) == 1


def test_retain_api_error_does_not_crash(fake):
    fake.fail = True

    result = _run(
        hs.retain_proposal_memory(get_sample_records()[0])
    )

    expected_count = len(build_memory_items(get_sample_records()[0]))

    assert result["ok"] is False
    assert result["stored"] == 0
    assert len(result["failed"]) == expected_count


def test_retain_invalid_outcome_returns_error(fake):
    data = {
        "proposal_id": "P-901",
        "industry": "ecommerce",
        "rfp_category": "online store",
        "client_name": "TestCo",
        "outcome": "maybe",
    }

    result = _run(hs.retain_proposal_memory(data))

    assert result["ok"] is False
    assert "outcome" in result["error"].lower()


# ---------------------------------------------------------
# Offline: recall
# ---------------------------------------------------------

def test_recall_empty_result_is_handled(fake):
    result = _run(
        hs.recall_proposal_memory(industry="ecommerce")
    )

    assert result["ok"] is True
    assert result["found"] is False
    assert result["memories"] == []
    assert result["lessons_text"] == ""


def test_recall_returns_lessons(fake):
    fake.recall_results = [
        _mem("Always include a security architecture section.")
    ]

    result = _run(
        hs.recall_proposal_memory(
            industry="ecommerce",
            rfp_category="online store"
        )
    )

    assert result["found"] is True
    assert "security" in result["lessons_text"].lower()


def test_recall_filters_by_industry_tag(fake):
    _run(hs.recall_proposal_memory(industry="Ecommerce"))

    assert len(fake.recall_calls) == 1

    call = fake.recall_calls[0]

    assert call["tags"] == ["industry:ecommerce"]
    assert call["tags_match"] == "any_strict"


def test_recall_requires_industry(fake):
    result = _run(
        hs.recall_proposal_memory(industry="  ")
    )

    assert result["ok"] is False
    assert fake.recall_calls == []


def test_recall_api_error_does_not_crash(fake):
    fake.fail = True

    result = _run(
        hs.recall_proposal_memory(industry="ecommerce")
    )

    assert result["ok"] is False
    assert result["found"] is False
    assert "boom" in result["error"]


def test_recall_removes_duplicates(fake):
    fake.recall_results = [
        _mem("Include a security section. | When: 2026-12-17"),
        _mem("Include a security section."),
        _mem("Provide milestone pricing."),
    ]

    result = _run(
        hs.recall_proposal_memory(industry="ecommerce")
    )

    assert len(result["memories"]) == 2


# ---------------------------------------------------------
# Offline: reflect and configuration
# ---------------------------------------------------------

def test_reflect_returns_text(fake):
    result = _run(
        hs.reflect_on_proposals(industry="ecommerce")
    )

    assert result["ok"] is True
    assert result["text"] == "Reflection text"


def test_reflect_api_error_does_not_crash(fake):
    fake.fail = True

    result = _run(hs.reflect_on_proposals())

    assert result["ok"] is False
    assert result["text"] == ""


def test_missing_config_gives_clear_error(monkeypatch):
    monkeypatch.setattr(hs, "_client", None)
    monkeypatch.delenv("HINDSIGHT_API_KEY", raising=False)

    with pytest.raises(hs.MemoryConfigError):
        hs.get_client()

    status = _run(hs.check_connection())

    assert status["ok"] is False


# ---------------------------------------------------------
# Live tests: real Hindsight
# ---------------------------------------------------------

def _recall_with_wait(**kwargs):
    """Wait for newly stored memories to become searchable."""

    result = {}

    for _ in range(8):
        result = _run(
            hs.recall_proposal_memory(**kwargs)
        )

        if result["found"]:
            return result

        time.sleep(5)

    return result


@live
def test_live_connection():
    status = _run(hs.check_connection())

    assert status["ok"], status["error"]


@live
def test_live_relevant_lesson_and_no_unrelated_lesson():
    records = get_sample_records()

    for record in (records[0], records[2]):
        result = _run(hs.retain_proposal_memory(record))
        assert result["ok"], result.get("error")

    result = _recall_with_wait(
        industry="ecommerce",
        rfp_category="online store",
        requirements=["secure payments", "order tracking"],
    )

    assert result["found"], "No ecommerce memories found"

    text = result["lessons_text"].lower()

    assert "security" in text
    assert "itemized pricing" not in text
    assert "swiftfreight" not in text


@live
def test_live_unrelated_industry_returns_nothing():
    result = _run(
        hs.recall_proposal_memory(
            industry="healthcare",
            rfp_category="patient portal"
        )
    )

    assert result["ok"] is True
    assert result["found"] is False


@live
def test_live_reflect_works():
    result = _run(
        hs.reflect_on_proposals(industry="ecommerce")
    )

    assert result["ok"], result["error"]
    assert len(result["text"]) > 50
