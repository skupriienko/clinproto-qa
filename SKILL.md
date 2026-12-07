---
name: symbiotic-clinical-protocol-qa
description: OSS Apache-2.0 Non-Diagnostic Software-QA Rule-Table Verifier for HL7 FHIR PlanDefinition/DetectedIssue Contraindication Matrices, Dosage Boundaries, and Milestone FSMs.
---

# symbiotic-clinical-protocol-qa

**Disclaimer:** Strictly non-diagnostic software-QA verifier for synthetic HL7 FHIR rule tables and milestone FSMs; not a medical device or clinical advisor.

## CLI Usage

```bash
# Verify FHIR PlanDefinition/DetectedIssue structure & contraindication matrix
symbiotic-clinical-protocol-qa fhir-qa --input plan.json

# Verify dosage range boundaries and pairwise interaction rule tables
symbiotic-clinical-protocol-qa dosage-check --input regimen.json

# Verify longitudinal milestone FSM reachability, cycles, and durations
symbiotic-clinical-protocol-qa milestone-fsm --input fsm.json

# Run full integrated protocol QA audit
symbiotic-clinical-protocol-qa protocol-audit --input bundle.json

# Start MCP stdio JSON-RPC 2.0 server (protocol 2026-07-28)
symbiotic-clinical-protocol-qa-mcp
```

## Consolidated Capabilities

1. `SYMBIOTIC-176`: HL7 FHIR `PlanDefinition`/`DetectedIssue` rule-table, contraindication matrix, and dosage boundary QA verifier.
2. `AVATAR-159`: Longitudinal milestone FSM consistency verifier (reachability, terminal closure, duration bounds).

## MCP Tools (`2026-07-28`)

- `verify_fhir_plan_qa`: Validate FHIR `PlanDefinition`/`DetectedIssue` schema and contraindication rules.
- `check_dosage_boundaries`: Check numeric dosage range bounds and pairwise interaction tables.
- `verify_milestone_fsm`: Verify recovery milestone FSM reachability, deadlocks, and duration bounds.
- `run_protocol_qa_audit`: Execute full FHIR, dosage, and milestone FSM QA audit.
- `check_license_status`: Report OSS Apache-2.0 license status.
