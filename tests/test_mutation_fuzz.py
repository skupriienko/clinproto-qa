"""Mutation, boundary, and fuzz tests for symbiotic-clinical-protocol-qa."""
from __future__ import annotations

import random

from symbiotic_clinical_protocol_qa import (
    check_dosage_boundaries,
    verify_fhir_plan,
    verify_milestone_fsm,
)


def test_mutation_empty_inputs_fail_safely() -> None:
    assert verify_fhir_plan({})["passed"] is False
    assert verify_milestone_fsm({})["passed"] is False
    assert check_dosage_boundaries([{"agent": "", "dose_mg": 0.0}], {})["passed"] is False


def test_mutation_invalid_fsm_duration_and_unknown_state() -> None:
    fsm = {
        "states": ["a", "b"],
        "initial_state": "a",
        "terminal_states": ["b", "ghost"],
        "transitions": [
            {"from": "a", "to": "b", "min_days": 10, "max_days": 5},
            {"from": "a", "to": "missing", "min_days": -1, "max_days": 2},
        ],
    }
    res = verify_milestone_fsm(fsm)
    assert res["passed"] is False
    assert len(res["errors"]) >= 3


def test_fuzz_dosage_random_values() -> None:
    rng = random.Random(33)
    bounds = {"a": {"min_mg": 10.0, "max_mg": 20.0}}
    for _ in range(25):
        dose = rng.uniform(-10.0, 40.0)
        res = check_dosage_boundaries([{"agent": "a", "dose_mg": dose}], bounds)
        expected = 10.0 <= dose <= 20.0
        assert res["passed"] is expected


def test_fuzz_fhir_actions_and_matrix() -> None:
    rng = random.Random(44)
    codes = ["c1", "c2", "c3", "c4", ""]
    for _ in range(20):
        acts = [{"code": rng.choice(codes)} for _ in range(rng.randint(0, 4))]
        res = verify_fhir_plan(
            {"resourceType": "PlanDefinition", "id": "fuzz", "status": "draft", "action": acts},
            contraindication_matrix=[{"code_a": "c1", "code_b": "c2"}],
        )
        assert isinstance(res["passed"], bool)
