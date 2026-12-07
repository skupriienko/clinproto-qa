"""Property-based invariant tests for FHIR QA, dosage bounds, and milestone FSM."""
from __future__ import annotations

import random

from symbiotic_clinical_protocol_qa import (
    check_dosage_boundaries,
    verify_fhir_plan,
    verify_milestone_fsm,
)


def test_property_dosage_within_inclusive_bounds_always_passes() -> None:
    rng = random.Random(11)
    bounds = {"agent_x": {"min_mg": 5.0, "max_mg": 50.0}}
    for _ in range(25):
        dose = rng.uniform(5.0, 50.0)
        res = check_dosage_boundaries([{"agent": "agent_x", "dose_mg": dose}], bounds)
        assert res["passed"] is True


def test_property_fsm_reachable_plus_unreachable_equals_states() -> None:
    rng = random.Random(22)
    for _ in range(15):
        states = [f"s{i}" for i in range(rng.randint(2, 6))]
        transitions = [
            {"from": rng.choice(states), "to": rng.choice(states), "min_days": 0, "max_days": 10}
            for _ in range(rng.randint(0, 8))
        ]
        res = verify_milestone_fsm(
            {
                "states": states,
                "initial_state": states[0],
                "terminal_states": [states[-1]],
                "transitions": transitions,
            }
        )
        assert len(res["reachable_states"]) + len(res["unreachable_states"]) == len(states)


def test_property_disclaimer_always_present() -> None:
    assert "disclaimer" in verify_fhir_plan({"resourceType": "PlanDefinition", "id": "1"})
    assert "disclaimer" in check_dosage_boundaries([], {})
    assert "disclaimer" in verify_milestone_fsm({})
