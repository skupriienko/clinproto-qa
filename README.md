# symbiotic-clinical-protocol-qa

[![CI](https://github.com/skupriienko/symbiotic-clinical-protocol-qa/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/symbiotic-clinical-protocol-qa/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg)

Zero-dependency FHIR plan schema QA, deterministic dosage boundary checker, milestone FSM verifier, and protocol audit engine.

> **Non-Diagnostic Software Engineering QA Disclaimer:** This library performs **syntactic, schema, boundary, and finite-state-machine verification** on software protocol payloads (such as FHIR-like JSON structures and configuration tables). It is strictly a software engineering QA tool and **does not** provide medical advice, clinical decision support, or patient diagnosis.

## Why It Exists & Architecture

Healthcare software pipelines integrate heterogeneous protocol schemas, numeric range configs, and multi-step workflow state machines where malformed payloads or invalid state transitions can break downstream integrations. `symbiotic-clinical-protocol-qa` provides deterministic, zero-dependency structural QA gates for protocol JSON artifacts.

### Module Layout

- `engine.py` — Deterministic FHIR plan schema QA, numeric dosage boundary checks, milestone FSM validation, and composite protocol audit.
- `models.py` — Typed QA findings, boundary reports, and FSM transition models.
- `cli.py` & `mcp_server.py` — CLI (`fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit`) and MCP server.

## Installation

```bash
pip install "git+https://github.com/skupriienko/symbiotic-clinical-protocol-qa.git"
```

## Quickstart

### CLI

```bash
symbiotic-clinical-protocol-qa fhir-qa --input plan.json
symbiotic-clinical-protocol-qa dosage-check --input bounds.json
symbiotic-clinical-protocol-qa protocol-audit --input bundle.json
```

Available CLI subcommands: `fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit`.

### Python API

```python
from symbiotic_clinical_protocol_qa.engine import verify_fhir_plan_qa, verify_milestone_fsm

qa = verify_fhir_plan_qa({"resourceType": "CarePlan", "status": "active", "intent": "plan"})
print(qa)
```

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "symbiotic-clinical-protocol-qa": {
      "command": "symbiotic-clinical-protocol-qa-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `verify_fhir_plan_qa`, `check_dosage_boundaries`, `verify_milestone_fsm`, `run_protocol_qa_audit`, `check_license_status`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` with deterministic outputs and zero external network calls.

## Development & Verification

```bash
pytest -q
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

Licensed under **Apache-2.0**. See [LICENSE](LICENSE) for details.
