"""Unified QA audit engine for symbiotic-clinical-protocol-qa."""
from __future__ import annotations

from typing import Any

from .fhir_qa import NON_DIAGNOSTIC_DISCLAIMER, check_dosage_boundaries, verify_fhir_plan
from .milestone_fsm import verify_milestone_fsm


def run_protocol_qa_audit(bundle: dict[str, Any]) -> dict[str, Any]:
    """Run integrated FHIR PlanDefinition QA, dosage boundary check, and milestone FSM QA."""
    plan = dict(bundle.get("plan", {}))
    matrix = list(bundle.get("contraindication_matrix", []))
    fhir_res = verify_fhir_plan(plan, contraindication_matrix=matrix)

    regimen = list(bundle.get("regimen", []))
    bounds = dict(bundle.get("bounds_table", {}))
    interactions = list(bundle.get("interaction_rules", []))
    dosage_res = check_dosage_boundaries(regimen, bounds, interaction_rules=interactions)

    fsm = dict(bundle.get("fsm", {}))
    fsm_res = verify_milestone_fsm(fsm)

    all_passed = bool(fhir_res["passed"] and dosage_res["passed"] and fsm_res["passed"])
    return {
        "disclaimer": NON_DIAGNOSTIC_DISCLAIMER,
        "overall_passed": all_passed,
        "fhir_qa": fhir_res,
        "dosage_qa": dosage_res,
        "milestone_fsm_qa": fsm_res,
    }


def check_license_status() -> dict[str, str]:
    """Return OSS Apache-2.0 license metadata."""
    return {
        "package": "symbiotic-clinical-protocol-qa",
        "license": "Apache-2.0",
        "model": "oss",
        "disclaimer": NON_DIAGNOSTIC_DISCLAIMER,
    }
