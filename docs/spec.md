# clinproto-qa Technical Specification

**Version:** `0.1.1`  
**License:** `Apache-2.0`  
**Package:** `clinproto_qa`

## 1. Problem & Scope

Catch clinical protocol defects before execution: deterministic HL7 FHIR PlanDefinition/DetectedIssue validator, numeric dosage & interaction boundary checker, and milestone FSM deadlock/reachability auditor.

## 2. Module Architecture

- **`engine.py` / submodules**: FHIR PlanDefinition QA (`verify_fhir_plan`), dosage boundary & interaction checker (`check_dosage_boundaries`), milestone FSM verifier (`verify_milestone_fsm`), unified audit (`run_protocol_qa_audit`).
- **`cli.py` & `mcp_server.py`**: CLI (`fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit`) and MCP server.

## 3. CLI & MCP Interface

- **CLI binary:** `clinproto-qa` (subcommands: `fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit`)
- **MCP server:** `clinproto-qa-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`)

## 4. Invariants

- Zero third-party runtime dependencies (`dependencies = []`).
- Deterministic outputs for identical inputs.
- Strict type checking (`mypy --strict`) and zero-warning test suite (`pytest -q`).
