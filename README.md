# clinproto-qa

[![CI](https://github.com/skupriienko/clinproto-qa/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/clinproto-qa/actions/workflows/ci.yml) ![Version v0.1.1](https://img.shields.io/badge/version-v0.1.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

`clinproto-qa` is a zero-dependency deterministic CLI, Python SDK, and Stdio MCP tool designed for reproducible local verification with zero external telemetry.

## The Problem
Catch clinical protocol defects before execution: deterministic HL7 FHIR PlanDefinition/DetectedIssue validator, numeric dosage & interaction boundary checker, and milestone FSM deadlock/reachability auditor.

## Installation

```bash
pip install -e .
```

## Quickstart

Run the verified quickstart script:

```bash
python examples/quickstart.py
clinproto-qa --help
```

```python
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
assert plan["passed"] is True

dosage = check_dosage_boundaries(
    regimen=[{"agent": "med_a", "dose_mg": 50}],
    bounds_table={"med_a": {"min_mg": 10, "max_mg": 100}},
)
assert dosage["passed"] is True

fsm = verify_milestone_fsm(
    {
        "states": ["start", "done"],
        "initial_state": "start",
        "terminal_states": ["done"],
        "transitions": [{"from": "start", "to": "done", "duration_days": 1}],
    }
)
assert fsm["passed"] is True
print("clinproto-qa quickstart OK:", plan["passed"], dosage["passed"], fsm["passed"])
```

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md) for the full specification.

| Component | Responsibility |
| :--- | :--- |
| `engine.py` / submodules | FHIR PlanDefinition QA (`verify_fhir_plan`), dosage boundary & interaction checker (`check_dosage_boundaries`), milestone FSM verifier (`verify_milestone_fsm`), unified audit (`run_protocol_qa_audit`). |
| `cli.py` & `mcp_server.py` | CLI (`fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit`) and MCP server. |

- **CLI subcommands:** `fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit`
- **MCP server:** `clinproto-qa-mcp` (stdio JSON-RPC 2.0)

## Competitive Comparison Matrix

| Dimension | `clinproto-qa` | `hapifhir/org.hl7.fhir.core` | `cqframework/cqf-ruler` | `cqframework/cql-execution` | `cdisc-org/cdisc-rules-engine` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Offline FHIR PlanDefinition QA | Yes (`verify_fhir_plan`) | Full Java validator | HAPI JPA server | JS/TS CQL/ELM | SDTM/ADaM rules |
| Dosage boundary + milestone FSM | Built-in (`check_dosage_boundaries`, `verify_milestone_fsm`) | Schema only | Via CQL `$apply` | Via CQL logic | Conformance YAML |
| Runtime dependencies | Zero (`stdlib` + MCP) | JVM + IG packages | JVM + HAPI FHIR | Node.js / JS | Python + YAML stack |
| Live SNOMED / RxNorm lookup | None (offline) | Terminology server | Terminology server | Bundle-based | Controlled terminology |
| Stdio MCP server | Built-in (`clinproto-qa-mcp`) | None | None | None | None |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for primary sources.

## When NOT to Use

- You are making clinical diagnoses, prescribing decisions, or operating a regulated EHR/medical device.
- You need live HL7 FHIR server terminology validation (SNOMED/RxNorm lookup).
- You want probabilistic clinical trial simulation.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
