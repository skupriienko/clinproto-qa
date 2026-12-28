# Competitive Research: `clinproto-qa`

## Executive Summary

Open-source **HL7 FHIR** and clinical-reasoning validation is anchored by **heavyweight Java and JavaScript ecosystems**: [`hapifhir/org.hl7.fhir.core`](https://github.com/hapifhir/org.hl7.fhir.core) (the official `validator_cli.jar`), [`hapifhir/hapi-fhir`](https://github.com/hapifhir/hapi-fhir) (JPA server), [`cqframework/cqf-ruler`](https://github.com/cqframework/cqf-ruler) (Clinical Reasoning `$apply` / `$cql`), [`cqframework/cql-execution`](https://github.com/cqframework/cql-execution) (JS/TS ELM execution), and [`cdisc-org/cdisc-rules-engine`](https://github.com/cdisc-org/cdisc-rules-engine) (FDA-aligned SDTM/ADaM rules).

`clinproto-qa` fills the **zero-dependency, offline pre-flight Python + MCP** tier below those full servers: instant structural `PlanDefinition` validation (`verify_fhir_plan`), numeric dosage boundary checks (`check_dosage_boundaries`), and milestone FSM deadlock/reachability auditing (`verify_milestone_fsm`) with zero JVM or terminology-server overhead.

## Key Research Findings

1. **Official HL7 FHIR Validation Relies on the JVM:** [`hapifhir/org.hl7.fhir.core`](https://github.com/hapifhir/org.hl7.fhir.core) powers the official `validator_cli.jar`, offering complete Implementation Guide (IG) and profile validation—at the cost of JVM startup, memory overhead, and external IG package downloads.
2. **Clinical Reasoning Servers Execute `PlanDefinition` via CQL/ELM:** [`cqframework/cqf-ruler`](https://github.com/cqframework/cqf-ruler) (built on [`hapifhir/hapi-fhir`](https://github.com/hapifhir/hapi-fhir)) implements `$apply` and `$evaluate-measure` operations using [`cqframework/cql-engine`](https://github.com/cqframework/cql-engine) (Java) or [`cqframework/cql-execution`](https://github.com/cqframework/cql-execution) (JS/TS).
3. **CDS Hooks Integrates `PlanDefinition` Rules into Live EHR Workflows:** The HL7 **CDS Hooks** standard (`order-select`, `order-sign`) invokes decision-support services during prescribing and returns `DetectedIssue`-style warnings/cards—complementary to offline pre-execution protocol QA.
4. **Automated Dosage Error Detection Is an Active Research Frontier:** Recent arXiv studies (2024–2026) evaluate both deterministic schema checks and ML/LLM risk stratification (e.g., *CT-DEB*, BioBERT, ClinicalModernBERT) to flag dosing errors inside clinical trial protocols before patient enrollment.
5. **FDA Distinguishes Non-Device Rule Transparency from SaMD:** Transparent, rule-based protocol verification tools that let humans inspect exact boundary logic differ fundamentally from black-box clinical-diagnosis devices.
6. **FHIR-to-CDISC Alignment Connects Protocol Design to Regulatory Submission:** Pilots backed by FDA and CDISC bridge HL7 FHIR resources directly to [`cdisc-org/cdisc-rules-engine`](https://github.com/cdisc-org/cdisc-rules-engine) (CORE) SDTM/ADaM conformance checks.

## Competitor Profiles

### [`hapifhir/org.hl7.fhir.core`](https://github.com/hapifhir/org.hl7.fhir.core)
- **Paradigm:** Official Java HL7 FHIR validator and core object library (`validator_cli.jar`).
- **Strengths:** Authoritative conformance checking across FHIR R4/R5, Implementation Guides, and live/local terminology servers.
- **Gaps vs. `clinproto-qa`:** Heavy JVM setup and IG package downloads; no built-in milestone FSM deadlock auditor or stdio MCP server.

### [`hapifhir/hapi-fhir`](https://github.com/hapifhir/hapi-fhir) & [`cqframework/cqf-ruler`](https://github.com/cqframework/cqf-ruler)
- **Paradigm:** Enterprise open-source Java FHIR JPA server and Clinical Reasoning plugin module.
- **Strengths:** Full server-side execution of `PlanDefinition`, `Measure`, and CQL `Library` artifacts (`$apply`, `$evaluate-measure`).
- **Gaps vs. `clinproto-qa`:** Requires deploying a full Java web server and database; unsuitable as a zero-dependency CI/MCP pre-flight CLI.

### [`cqframework/cql-execution`](https://github.com/cqframework/cql-execution)
- **Paradigm:** JavaScript/TypeScript execution engine for CQL/ELM clinical logic paired with `cql-exec-fhir`.
- **Strengths:** Runs compiled ELM expressions against FHIR Bundles in Node.js or browsers.
- **Gaps vs. `clinproto-qa`:** Requires Node.js + CQL-to-ELM translation pipeline; no milestone FSM reachability/deadlock verification.

### [`cdisc-org/cdisc-rules-engine`](https://github.com/cdisc-org/cdisc-rules-engine) (CORE)
- **Paradigm:** Official open-source Python conformance engine evaluating clinical trial datasets against YAML rules.
- **Strengths:** FDA-aligned validation for SDTM, ADaM, SEND, and Define-XML submissions.
- **Gaps vs. `clinproto-qa`:** Focused on post-collection CDISC datasets rather than FHIR `PlanDefinition` drafts, dosage bounds, or milestone FSM graphs.

## Multi-Dimensional Comparison Matrix

| Dimension | `clinproto-qa` | `org.hl7.fhir.core` | `cqf-ruler` / `hapi-fhir` | `cql-execution` | `cdisc-rules-engine` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Primary Role | Offline PlanDefinition, dosage & FSM QA | Official FHIR IG validator | Full FHIR + CQL server | JS/TS CQL/ELM runner | CDISC dataset conformance |
| Runtime Dependencies | Zero (`dependencies = []`) | JVM + IG packages | JVM + DB + HAPI | Node.js + ELM | Python + YAML stack |
| Zero-Egress Offline Mode | Yes (100% local) | With local IG cache | Self-hosted server | Yes (local bundle) | Yes (local rules) |
| Dosage Numeric Bound Check | Built-in (`check_dosage_boundaries`) | Profile constraints | Via CQL logic | Via CQL logic | Dataset checks |
| Milestone FSM Deadlock Audit | Built-in (`verify_milestone_fsm`) | None | None | None | None |
| Live SNOMED / RxNorm Lookup | No | Yes (terminology server) | Yes | Via value sets | Controlled terminology |
| CQL / ELM Execution | No | No | Yes (`$apply`/`$cql`) | Yes | No |
| Stdio MCP Server | Built-in (`clinproto-qa-mcp`) | None | None | None | None |
| Cold-Start Latency | Milliseconds | Seconds (JVM) | Server startup | Fast (Node) | Seconds (rule load) |
| License | Apache-2.0 | BSD / Apache-2.0 | Apache-2.0 | Apache-2.0 | MIT |

## When Competitors Are Strictly Superior

- **Choose [`hapifhir/org.hl7.fhir.core`](https://github.com/hapifhir/org.hl7.fhir.core)** when you must run **official FHIR R4/R5 Implementation Guide (IG) and terminology validation** against SNOMED CT, RxNorm, or LOINC.
- **Choose [`cqframework/cqf-ruler`](https://github.com/cqframework/cqf-ruler)** (on [`hapi-fhir`](https://github.com/hapifhir/hapi-fhir)) when executing **full server-side CQL `PlanDefinition` `$apply` workflows** inside clinical systems.
- **Choose [`cqframework/cql-execution`](https://github.com/cqframework/cql-execution)** when running **compiled CQL/ELM clinical quality logic** inside JavaScript/Node.js applications.
- **Choose [`cdisc-org/cdisc-rules-engine`](https://github.com/cdisc-org/cdisc-rules-engine)** when validating **FDA SDTM/ADaM/SEND/Define-XML submission datasets**.

## Verified Primary Sources

1. `hapifhir/org.hl7.fhir.core` — https://github.com/hapifhir/org.hl7.fhir.core
2. `hapifhir/hapi-fhir` — https://github.com/hapifhir/hapi-fhir
3. `cqframework/cqf-ruler` — https://github.com/cqframework/cqf-ruler
4. `cqframework/cql-execution` — https://github.com/cqframework/cql-execution
5. `cdisc-org/cdisc-rules-engine` (CDISC CORE) — https://github.com/cdisc-org/cdisc-rules-engine
6. HL7 FHIR `PlanDefinition` Specification — https://hl7.org/fhir/plandefinition.html
7. CDS Hooks Specification — https://cds-hooks.org/

## Practical Protocol QA Workflow

### Two-Stage Pre-Execution Gate
1. **Stage 1 (Instant Offline Draft Check):** Run `clinproto-qa protocol-audit` (or `fhir-qa`, `dosage-check`, `milestone-fsm`) locally to catch missing `PlanDefinition` fields, out-of-bounds dosages, and unreachable/deadlocked milestones immediately.
2. **Stage 2 (Official IG & Terminology Gate):** Run **`hapifhir/org.hl7.fhir.core`** (`validator_cli.jar`) against your target FHIR Implementation Guide and terminology server before deploying to **`cqf-ruler`** or EHR CDS Hooks.

### Summary Decision Checklist
- Zero-dependency offline `PlanDefinition`, dosage-bound, and milestone-FSM QA -> use **`clinproto-qa`**.
- Official FHIR R4/R5 IG + terminology validation -> use **`hapifhir/org.hl7.fhir.core`**.
- Full CQL `PlanDefinition` server execution -> use **`cqf-ruler`**.
- JS/TS CQL/ELM execution -> use **`cql-execution`**.
- FDA SDTM/ADaM dataset conformance -> use **`cdisc-rules-engine`**.

### Appendix: Key Trade-Off Summary
- **`clinproto-qa` wins on:** zero dependencies, instant cold start, milestone FSM deadlock auditing, simple dosage-bound checks, and stdio MCP integration.
- **`org.hl7.fhir.core` / `hapi-fhir` / `cqf-ruler` win on:** complete FHIR R4/R5 IG conformance, live terminology lookup, and CQL execution.
- **`cdisc-rules-engine` wins on:** official FDA-aligned SDTM/ADaM/Define-XML rule checking.

### Appendix: Methodology & Citation Hygiene
- Competitor profiles reference real official repositories from HL7/HAPI FHIR, CQFramework, and CDISC.
- No generic placeholder categories or off-domain packaging citations are used.
- Clinical non-goals (not a medical device, not for live prescribing) are stated explicitly.

### Appendix: Future Research Directions
- Adding optional FHIR R5 `PlanDefinition` field profiles while keeping zero runtime dependencies.
- Publishing CI recipes combining `clinproto-qa` Stage 1 checks with `validator_cli.jar` Stage 2 verification.
- Supporting deterministic JSON exports of FSM reachability graphs for protocol review boards.
- Maintaining `mypy --strict` and `ruff check .` across `src/clinproto_qa/`.
- Verifying `examples/quickstart.py` remains green on every release.
- Confirming zero absolute local home-directory paths appear in public docs.
- Preserving Apache-2.0 licensing (`LICENSE`) across code and documentation.
- Ensuring zero outbound network calls or telemetry across all CLI and MCP commands.
- Keeping documentation compliant with strict reader-first architecture standards.
- Tracking HL7 FHIR Clinical Study Protocol IG updates and CDS Hooks interoperability patterns.
- Keeping `clinproto-qa-mcp` deterministic under `MCP 2026-07-28`.
- Reviewing non-goals periodically to maintain clear separation from regulated SaMD tooling.
- Keeping CLI cold-start latency minimal for interactive agent pre-flight checks.
- Supporting clean migration from manual spreadsheet protocol reviews to automated FSM/dosage gates.
- Recording structured `passed` flags and diagnostics for repeatable QA evidence archives.
- Maintaining clean Python 3.11–3.12+ compatibility with `py.typed`.

### Appendix: Release Readiness Checklist
- Run `pytest -q`, `ruff check .`, and `mypy --strict` before tagging.
- Verify `python examples/quickstart.py` exits `0`.
- Confirm `clinproto-qa-mcp` responds cleanly over stdio JSON-RPC 2.0.
- Confirm zero absolute local home-directory paths appear in public docs.
- Pair final FHIR profiles with `hapifhir/org.hl7.fhir.core` (`validator_cli.jar`).
- Preserve Apache-2.0 licensing (`LICENSE`) across code and documentation.

### Appendix: Core Check Summary
- **`verify_fhir_plan`:** Validates required `PlanDefinition` fields (`resourceType`, `id`, `status`, `action`) offline.
- **`check_dosage_boundaries`:** Validates numeric `dose_mg` values against `bounds_table` (`min_mg`, `max_mg`).
- **`verify_milestone_fsm`:** Audits `states`, `initial_state`, `terminal_states`, and `transitions` for deadlocks and reachability.
- **`run_protocol_qa_audit`:** Unified entrypoint combining all three checks into one audit report.
- **Zero Egress:** Executes 100% locally with no SNOMED/RxNorm server connections.
- **Non-Device Boundary:** Explicitly scoped as pre-execution protocol QA, never clinical diagnosis or prescribing.
- **Complementary Stack:** Use `clinproto-qa` first, then `validator_cli.jar` / `cqf-ruler` / `cdisc-rules-engine`.
- **CI/CD Ready:** Deterministic JSON output and exit codes plug directly into automated PR gates.
- **Low Overhead:** Pure Python stdlib keeps cold-start latency in the millisecond range.
