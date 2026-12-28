"""Non-diagnostic software-QA verifier for HL7 FHIR PlanDefinition/DetectedIssue & dosage tables."""

from __future__ import annotations

from typing import Any

NON_DIAGNOSTIC_DISCLAIMER = (
    "NON-MEDICAL SOFTWARE-QA DISCLAIMER: Strictly deterministic software-QA verification "
    "of synthetic HL7 FHIR rule tables; not for clinical diagnosis or medical advice."
)


def verify_fhir_plan(
    plan: dict[str, Any],
    contraindication_matrix: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate HL7 FHIR PlanDefinition/DetectedIssue structure and contraindication matrix."""
    resource_type = str(plan.get("resourceType", ""))
    errors: list[str] = []
    warnings: list[str] = []

    if resource_type not in {"PlanDefinition", "DetectedIssue"}:
        errors.append(f"Unsupported resourceType: {resource_type!r}")
    if not plan.get("id"):
        errors.append("Missing required FHIR 'id' field.")
    if not plan.get("status"):
        warnings.append("Missing recommended FHIR 'status' field.")

    actions = list(plan.get("action", []))
    action_codes: set[str] = set()
    for idx, act in enumerate(actions):
        code = str(act.get("code", "")).strip()
        if not code:
            errors.append(f"Action at index {idx} is missing 'code'.")
        else:
            action_codes.add(code.lower())

    matrix = contraindication_matrix or []
    triggered_issues: list[dict[str, str]] = []
    for rule in matrix:
        a = str(rule.get("code_a", "")).strip().lower()
        b = str(rule.get("code_b", "")).strip().lower()
        if a and b and a in action_codes and b in action_codes:
            triggered_issues.append(
                {
                    "code_a": a,
                    "code_b": b,
                    "severity": str(rule.get("severity", "high")),
                    "rule_id": str(rule.get("rule_id", f"{a}+{b}")),
                    "note": str(rule.get("note", "Contraindication rule-table match")),
                }
            )

    if resource_type == "DetectedIssue" and not plan.get("severity"):
        errors.append("DetectedIssue requires 'severity' field.")

    passed = len(errors) == 0 and len(triggered_issues) == 0
    return {
        "disclaimer": NON_DIAGNOSTIC_DISCLAIMER,
        "resource_type": resource_type,
        "passed": passed,
        "errors": errors,
        "warnings": warnings,
        "action_count": len(actions),
        "triggered_contraindications": triggered_issues,
    }


def check_dosage_boundaries(
    regimen: list[dict[str, Any]],
    bounds_table: dict[str, dict[str, float]],
    interaction_rules: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Verify numeric dosage range boundaries and pairwise rule-table interactions."""
    violations: list[dict[str, object]] = []
    present_agents: set[str] = set()

    for item in regimen:
        agent = str(item.get("agent", "")).strip().lower()
        dose = float(item.get("dose_mg", 0.0))
        if not agent:
            violations.append({"agent": "", "type": "missing_agent", "detail": "Empty agent key."})
            continue
        present_agents.add(agent)
        if dose <= 0.0:
            violations.append(
                {
                    "agent": agent,
                    "type": "non_positive_dose",
                    "dose_mg": dose,
                    "detail": "Dose must be strictly positive.",
                }
            )
            continue

        bounds = bounds_table.get(agent)
        if bounds is None:
            violations.append(
                {
                    "agent": agent,
                    "type": "unknown_agent",
                    "dose_mg": dose,
                    "detail": "Agent not found in QA bounds table.",
                }
            )
            continue

        min_mg = float(bounds.get("min_mg", 0.0))
        max_mg = float(bounds.get("max_mg", float("inf")))
        if dose < min_mg or dose > max_mg:
            violations.append(
                {
                    "agent": agent,
                    "type": "out_of_range",
                    "dose_mg": dose,
                    "min_mg": min_mg,
                    "max_mg": max_mg,
                    "detail": f"Dose {dose} outside QA bounds [{min_mg}, {max_mg}].",
                }
            )

    interactions: list[dict[str, str]] = []
    for rule in interaction_rules or []:
        a = str(rule.get("agent_a", "")).strip().lower()
        b = str(rule.get("agent_b", "")).strip().lower()
        if a and b and a in present_agents and b in present_agents:
            interactions.append(
                {
                    "agent_a": a,
                    "agent_b": b,
                    "severity": str(rule.get("severity", "high")),
                    "rule_id": str(rule.get("rule_id", f"{a}+{b}")),
                }
            )

    return {
        "disclaimer": NON_DIAGNOSTIC_DISCLAIMER,
        "passed": len(violations) == 0 and len(interactions) == 0,
        "checked_count": len(regimen),
        "violations": violations,
        "pairwise_interactions": interactions,
    }
