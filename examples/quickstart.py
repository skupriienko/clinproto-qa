"""Quickstart example for clinproto-qa."""

from clinproto_qa import check_dosage_boundaries, verify_fhir_plan, verify_milestone_fsm

plan = verify_fhir_plan(
    {
        "resourceType": "PlanDefinition",
        "id": "p1",
        "status": "active",
        "action": [{"code": [{"text": "Screen"}]}],
    }
)
assert plan["passed"] is True  # noqa: S101

dosage = check_dosage_boundaries(
    regimen=[{"agent": "med_a", "dose_mg": 50}],
    bounds_table={"med_a": {"min_mg": 10, "max_mg": 100}},
)
assert dosage["passed"] is True  # noqa: S101

fsm = verify_milestone_fsm(
    {
        "states": ["start", "done"],
        "initial_state": "start",
        "terminal_states": ["done"],
        "transitions": [{"from": "start", "to": "done", "duration_days": 1}],
    }
)
assert fsm["passed"] is True  # noqa: S101
print("clinproto-qa quickstart OK:", plan["passed"], dosage["passed"], fsm["passed"])
