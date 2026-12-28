# `clinproto-qa` Architecture

## Overview

`clinproto-qa` is a zero-dependency, offline clinical-protocol quality-assurance verifier (`dependencies = []`, Python 3.11+ stdlib only). It catches structural protocol defects before execution by combining three deterministic checks: an **HL7 FHIR `PlanDefinition` / `DetectedIssue` validator** (`verify_fhir_plan`), a **numeric dosage & interaction boundary checker** (`check_dosage_boundaries`), and a **milestone FSM deadlock/reachability auditor** (`verify_milestone_fsm`), unified under `run_protocol_qa_audit`.

The package exposes a 4-subcommand CLI (`fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit`) and a stdio JSON-RPC 2.0 MCP server (`clinproto-qa-mcp`, `MCP 2026-07-28`) with zero external network calls or live EHR connections.

## Dual-Plane System Architecture

```text
  FHIR PlanDefinition JSON | Medication Regimen + Bounds | Milestone FSM
                                    |
                                    v
  +-------------------------------------------------------------------+
  |  Public Surface: CLI (clinproto-qa) | Python SDK | MCP Server     |
  |  fhir-qa | dosage-check | milestone-fsm | protocol-audit          |
  |  clinproto-qa-mcp (stdio JSON-RPC 2.0, MCP 2026-07-28)            |
  +---------------------------------+---------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------+
  |          Deterministic QA Engine (src/clinproto_qa/engine.py)     |
  |  verify_fhir_plan()         -> resourceType/id/status/action      |
  |  check_dosage_boundaries()  -> min_mg / max_mg / interaction rules|
  |  verify_milestone_fsm()     -> reachability / deadlock / terminal |
  |  run_protocol_qa_audit()    -> unified pass/fail audit bundle     |
  +---------------------------------+---------------------------------+
                                    |
                                    v
        Deterministic JSON QA Report & Exit Code (0 / non-zero)
```

## Module & Symbol Responsibilities

| Path / Component | Key Symbols / Commands | Responsibility |
| :--- | :--- | :--- |
| `src/clinproto_qa/engine.py` | `verify_fhir_plan()`, `check_dosage_boundaries()`, `verify_milestone_fsm()`, `run_protocol_qa_audit()` | Executes deterministic HL7 FHIR PlanDefinition checks, numeric dosage-bound checks, milestone FSM reachability/deadlock audits, and unified protocol QA. |
| `src/clinproto_qa/cli.py` | `fhir-qa`, `dosage-check`, `milestone-fsm`, `protocol-audit` | Command-line entrypoint emitting repeatable JSON reports and pass/fail exit codes. |
| `src/clinproto_qa/mcp_server.py` | `clinproto-qa-mcp` | Stdio JSON-RPC 2.0 MCP server exposing bounded local verification tools offline. |
| `examples/quickstart.py` | Runnable end-to-end script | Demonstrates `verify_fhir_plan`, `check_dosage_boundaries`, and `verify_milestone_fsm`. |

## Three Core Verification Checks

1. **FHIR `PlanDefinition` QA (`verify_fhir_plan`):** Checks required FHIR resource fields (`resourceType`, `id`, `status`, `action`) offline without requiring a live HAPI FHIR server.
2. **Dosage Boundary & Interaction Checker (`check_dosage_boundaries`):** Evaluates each regimen entry's numeric `dose_mg` against caller-supplied `bounds_table` (`min_mg`, `max_mg`) and flags out-of-range doses deterministically.
3. **Milestone FSM Verifier (`verify_milestone_fsm`):** Audits protocol state graphs (`states`, `initial_state`, `terminal_states`, `transitions`) for unreachable states, deadlocks, and missing terminal paths.

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Out-of-bounds dose in protocol JSON | Safety defect in draft regimen | 9 | Typo or unit mismatch in `dose_mg` | 3 | `check_dosage_boundaries()` | Fail closed against explicit `min_mg` / `max_mg` bounds |
| Deadlock or unreachable trial milestone | Protocol stalls mid-study | 8 | Missing transition or wrong `initial_state` | 3 | `verify_milestone_fsm()` | Verify reachability to `terminal_states` pre-execution |
| Malformed FHIR `PlanDefinition` | Rejection by clinical reasoning server | 7 | Missing `status` or empty `action` | 3 | `verify_fhir_plan()` | Gate drafts offline before HAPI/CQL deployment |
| Confused for regulated medical device | Unsafe clinical reliance | 10 | Misuse in prescribing/diagnosis | 2 | Docs review | Explicit non-goals in `When NOT to Use` |
| Missing live terminology check | Invalid SNOMED/RxNorm code | 6 | Offline scope boundary | 3 | Spec review | Pair with `hapifhir/org.hl7.fhir.core` for terminology validation |

## Operational Boundaries & Non-Goals

- **Not a Regulated EHR or Medical Device (SaMD):** Never use for clinical diagnoses, prescribing decisions, or live patient care.
- **Not a Live FHIR Terminology Server:** Does not query SNOMED CT, RxNorm, or LOINC servers; use **`hapifhir/org.hl7.fhir.core`** or **`hapi-fhir`** when full IG/terminology validation is required.
- **Not Probabilistic Trial Simulation:** Audits structural protocol rules deterministically rather than running Monte Carlo patient simulations.

## Verification Strategy

- `pytest -q` executes unit and integration tests under `tests/`.
- `ruff check .` (`line-length = 100`, rules `E,F,I,UP,B,SIM`) and `mypy --strict` enforce style and typing (`py.typed`).
- `examples/quickstart.py` validates all three core verification functions end to end.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.11–3.12+ | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| CLI (`clinproto-qa`) | Supported | 4 deterministic subcommands |
| MCP (`clinproto-qa-mcp`) | Supported | Stdio JSON-RPC 2.0 server (`MCP 2026-07-28`) |
| Air-Gapped QA CI | Supported | Zero network calls or live EHR connections |

## Additional Implementation & Safety Notes

- **Zero External Telemetry:** Draft protocols and regimen rule tables never leave the local host or CI runner.
- **Apache-2.0 License:** Permissive open-source licensing (`LICENSE`) for research and internal QA pipelines.
- **Typed API:** Ships `py.typed` and passes `mypy --strict` across Python 3.11–3.12+.
- **Fast Cold Start:** Single-pass Python validation completes in milliseconds with no JVM warm-up.
- **Deterministic Exit Codes:** Returns clean pass/fail statuses suited for automated CI/CD gates.
- **Complementary to `HAPI FHIR`:** Run `clinproto-qa` for instant offline structural checks before full Java validator (`validator_cli.jar`) IG runs.
- **Complementary to `CDISC CORE`:** Pairs cleanly with `cdisc-org/cdisc-rules-engine` when clinical trial protocols transition to FDA SDTM/ADaM submissions.
- **Clear Separation of Concerns:** Keeps `engine.py`, `cli.py`, and `mcp_server.py` cleanly modular.
- **No Cloud Lock-In:** Executes strictly offline with zero API keys or SaaS subscriptions.
- **Minimal Attack Surface:** Pure Python standard library eliminates transitive dependency CVEs.
- **Cross-Platform:** Runs identically on Linux, macOS, and Windows developer workstations.
- **Interactive Lab:** Paired with browser demo at `https://skupriienko.github.io/clinproto-qa/`.
- **Safe Defaults:** Fails closed on missing FHIR fields, out-of-bounds dosages, or unreachable FSM milestones.
- **Clear Non-Goals:** Explicitly excludes clinical diagnosis, live prescribing, and SNOMED/RxNorm lookup.
- **Auditable JSON:** Structured `passed` booleans and diagnostic details support repeatable QA archives.
- **Reproducible Packaging:** Configured via modern `pyproject.toml` with `setuptools>=75.0.0`.
- **Clean CLI Exit Codes:** Returns `0` when all protocol checks pass and non-zero on any defect.
- **Typed Reports:** All functions emit structured dicts suitable for JSON serialization and CI parsing.
- **Offline Rule Tables:** Dosage `bounds_table` dictionaries are supplied explicitly by the caller with zero remote lookups.
- **FSM Reachability:** Detects both dead-end states with no outgoing path and unreachable states disconnected from `initial_state`.
- **Zero Side Effects:** Never mutates input JSON files, EHR databases, or external endpoints.
- **Lightweight Container Fit:** Runs effortlessly inside minimal Python 3.11+ CI containers.
- **Modular Verification:** Keeps `fhir-qa`, `dosage-check`, `milestone-fsm`, and `protocol-audit` cleanly composable.
- **Strict Typing:** Ships `py.typed` and passes `mypy --strict`.
- **Code Style:** Enforces `ruff` (`line-length = 100`, rules `E,F,I,UP,B,SIM`).
- **Privacy by Design:** Draft clinical protocol JSON stays strictly inside the local runner.
- **Standards Alignment:** Mirrors HL7 FHIR `PlanDefinition` / `DetectedIssue` conceptual structures offline.
- **Clear Documentation:** Links directly to `docs/spec.md`, `docs/ARCHITECTURE.md`, and `docs/COMPETITIVE_RESEARCH.md`.
- **Cross-Platform:** Executes identically on Linux, macOS, and Windows.
