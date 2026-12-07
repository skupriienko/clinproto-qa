# symbiotic-clinical-protocol-qa

> **NON-MEDICAL SOFTWARE-QA DISCLAIMER:** This tool is strictly a deterministic software quality-assurance (QA) rule-table and finite-state-machine (FSM) verifier for synthetic/test HL7 FHIR JSON structures (`PlanDefinition`, `DetectedIssue`, dosage boundary tables, and milestone FSMs). It does **not** provide medical advice, clinical diagnosis, or treatment recommendations.

Zero-dependency OSS Apache-2.0 protocol QA toolkit consolidating two BWI concepts:

1. **Symbiotic Healer QA (#176)** — Deterministic rule-table verifier for HL7 FHIR `PlanDefinition` / `DetectedIssue` contraindication matrices, pairwise interaction rules, and dosage range boundary checks.
2. **Project Avatar FSM (#159)** — Longitudinal recovery milestone FSM consistency verifier checking state reachability, terminal-state deadlock, invalid durations, and monotonic progression invariants.

## Quick Start

```bash
PYTHONPATH=src python -m symbiotic_clinical_protocol_qa.cli fhir-qa --input plan.json
PYTHONPATH=src python -m symbiotic_clinical_protocol_qa.cli dosage-check --input regimen.json
PYTHONPATH=src python -m symbiotic_clinical_protocol_qa.cli milestone-fsm --input fsm.json
PYTHONPATH=src python -m symbiotic_clinical_protocol_qa.cli protocol-audit --input bundle.json

# Start Stdio MCP Server (protocolVersion 2026-07-28)
PYTHONPATH=src python -m symbiotic_clinical_protocol_qa.mcp_server
```

## Verification

```bash
PYTHONPATH=src pytest -W error
ruff check .
mypy --strict src
```
