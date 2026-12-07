"""Unit tests for FHIR QA rule-table verifier, dosage bounds, and milestone FSM."""
from __future__ import annotations

from symbiotic_clinical_protocol_qa import (
    NON_DIAGNOSTIC_DISCLAIMER,
    check_dosage_boundaries,
    run_protocol_qa_audit,
    verify_fhir_plan,
    verify_milestone_fsm,
)


def test_verify_fhir_plan_valid_and_contraindication() -> None:
    plan = {
        "resourceType": "PlanDefinition",
        "id": "qa-plan-01",
        "status": "active",
        "action": [{"code": "agent_a"}, {"code": "agent_b"}],
    }
    res_ok = verify_fhir_plan(plan)
    assert res_ok["passed"] is True
    assert res_ok["disclaimer"] == NON_DIAGNOSTIC_DISCLAIMER

    matrix = [{"code_a": "agent_a", "code_b": "agent_b", "severity": "high", "rule_id": "R1"}]
    res_bad = verify_fhir_plan(plan, contraindication_matrix=matrix)
    assert res_bad["passed"] is False
    assert len(res_bad["triggered_contraindications"]) == 1


def test_verify_fhir_detected_issue_requires_severity() -> None:
    issue = {"resourceType": "DetectedIssue", "id": "di-1", "status": "final"}
    res = verify_fhir_plan(issue)
    assert res["passed"] is False
    assert any("severity" in err for err in res["errors"])


def test_dosage_boundaries_and_interactions() -> None:
    bounds = {"alpha": {"min_mg": 10.0, "max_mg": 100.0}, "beta": {"min_mg": 5.0, "max_mg": 50.0}}
    res_ok = check_dosage_boundaries([{"agent": "alpha", "dose_mg": 50.0}], bounds)
    assert res_ok["passed"] is True

    res_out = check_dosage_boundaries(
        [{"agent": "alpha", "dose_mg": 150.0}, {"agent": "beta", "dose_mg": 20.0}],
        bounds,
        interaction_rules=[{"agent_a": "alpha", "agent_b": "beta", "rule_id": "IX-1"}],
    )
    assert res_out["passed"] is False
    assert len(res_out["violations"]) == 1
    assert len(res_out["pairwise_interactions"]) == 1


def test_milestone_fsm_valid_and_deadlock() -> None:
    valid_fsm = {
        "states": ["intake", "phase_1", "completed"],
        "initial_state": "intake",
        "terminal_states": ["completed"],
        "transitions": [
            {"from": "intake", "to": "phase_1", "min_days": 1, "max_days": 14},
            {"from": "phase_1", "to": "completed", "min_days": 7, "max_days": 60},
        ],
    }
    assert verify_milestone_fsm(valid_fsm)["passed"] is True

    broken_fsm = {
        "states": ["intake", "stuck", "orphan", "completed"],
        "initial_state": "intake",
        "terminal_states": ["completed"],
        "transitions": [{"from": "intake", "to": "stuck", "min_days": 1, "max_days": 5}],
    }
    res_bad = verify_milestone_fsm(broken_fsm)
    assert res_bad["passed"] is False
    assert "orphan" in res_bad["unreachable_states"]
    assert "stuck" in res_bad["deadlock_states"]


def test_protocol_qa_audit_integration() -> None:
    bundle = {
        "plan": {
            "resourceType": "PlanDefinition",
            "id": "p1",
            "status": "active",
            "action": [{"code": "alpha"}],
        },
        "regimen": [{"agent": "alpha", "dose_mg": 25.0}],
        "bounds_table": {"alpha": {"min_mg": 10.0, "max_mg": 50.0}},
        "fsm": {
            "states": ["start", "done"],
            "initial_state": "start",
            "terminal_states": ["done"],
            "transitions": [{"from": "start", "to": "done", "min_days": 1, "max_days": 10}],
        },
    }
    audit = run_protocol_qa_audit(bundle)
    assert audit["overall_passed"] is True
    assert audit["disclaimer"] == NON_DIAGNOSTIC_DISCLAIMER
