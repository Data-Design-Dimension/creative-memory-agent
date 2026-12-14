"""Integration: does Memanto Cloud flag two contradicting, well-sourced motion rules?

Needs `memanto serve` running and `memanto login` done. Uses a throwaway agent
so test memories never reach the project's real memory agent.
"""

import json
import time
import uuid
from pathlib import Path

import pytest

from creative_memory.memanto_client import MemantoClient, MemantoError

RULES = json.loads((Path(__file__).parent / "fixtures" / "motion_rules.json").read_text())


@pytest.fixture(scope="module")
def memanto():
    client = MemantoClient()
    agent_id = f"cma-test-{uuid.uuid4().hex[:8]}"
    try:
        client.create_agent(agent_id, "creative-memory-agent integration test (auto-deleted)")
    except (MemantoError, OSError) as e:
        pytest.skip(f"Memanto server unavailable: {e}")
    try:
        client.activate(agent_id)
        for rule in RULES:
            client.remember(
                agent_id,
                rule["content"],
                type="preference",  # conflict detection ignores `instruction`
                title=rule["source_name"],
                tags=rule["tags"],
                confidence=0.95,
                provenance="imported",
                source="agent",
            )
        yield client, agent_id
    finally:
        client.delete_agent(agent_id)


def test_recall_returns_both_motion_rules(memanto):
    client, agent_id = memanto
    # New memories are indexed asynchronously; poll briefly.
    for _ in range(12):
        result = client.recall(agent_id, "easing and timing for UI transitions", limit=10)
        if result["count"] >= 2:
            break
        time.sleep(5)
    print("\nRECALL:", json.dumps(result, indent=2, default=str))
    text = json.dumps(result)
    assert "cubic-bezier(0.2, 0, 0, 1)" in text
    assert "spring animations" in text


def test_memanto_flags_motion_conflict(memanto):
    client, agent_id = memanto
    # Conflict detection reads an index that lags recall by ~10-30s; retry until it catches up.
    for _ in range(6):
        time.sleep(15)
        client.daily_summary(agent_id)
        report = client.generate_conflicts(agent_id)
        if report["conflicts"].get("conflict_count"):
            break
    print("\nCONFLICT REPORT:", json.dumps(report, indent=2, default=str))
    conflicts = client.list_conflicts(agent_id)
    print("\nCONFLICTS:", json.dumps(conflicts, indent=2, default=str))
    assert conflicts["count"] >= 1, "Memanto did not flag the easing-vs-spring contradiction"
    [conflict] = conflicts["conflicts"]
    assert conflict["type"] == "contradiction"
    pair = conflict["old_content"] + conflict["new_content"]
    assert "cubic-bezier" in pair and "spring" in pair
