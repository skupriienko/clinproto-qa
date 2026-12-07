"""Integration tests for CLI subcommands and MCP 2026-07-28 stdio server."""
from __future__ import annotations

import io
import json
from pathlib import Path

from symbiotic_clinical_protocol_qa.cli import main as cli_main
from symbiotic_clinical_protocol_qa.mcp_server import (
    MAX_STDIN_LINE_BYTES,
    PROTOCOL_VERSION,
    serve_stdio,
)


def test_cli_all_subcommands(tmp_path: Path) -> None:
    plan_file = tmp_path / "plan.json"
    plan_file.write_text(
        json.dumps({"resourceType": "PlanDefinition", "id": "p1", "status": "active"}),
        encoding="utf-8",
    )
    assert cli_main(["fhir-qa", "--input", str(plan_file)]) == 0

    dose_file = tmp_path / "dose.json"
    dose_file.write_text(
        json.dumps(
            {
                "regimen": [{"agent": "alpha", "dose_mg": 20.0}],
                "bounds_table": {"alpha": {"min_mg": 10.0, "max_mg": 50.0}},
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["dosage-check", "--input", str(dose_file)]) == 0

    fsm_file = tmp_path / "fsm.json"
    fsm_file.write_text(
        json.dumps(
            {
                "states": ["s0", "s1"],
                "initial_state": "s0",
                "terminal_states": ["s1"],
                "transitions": [{"from": "s0", "to": "s1", "min_days": 1, "max_days": 7}],
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["milestone-fsm", "--input", str(fsm_file)]) == 0

    bundle_file = tmp_path / "bundle.json"
    bundle_file.write_text(
        json.dumps(
            {
                "plan": {"resourceType": "PlanDefinition", "id": "p1", "status": "active"},
                "regimen": [{"agent": "alpha", "dose_mg": 20.0}],
                "bounds_table": {"alpha": {"min_mg": 10.0, "max_mg": 50.0}},
                "fsm": {
                    "states": ["s0", "s1"],
                    "initial_state": "s0",
                    "terminal_states": ["s1"],
                    "transitions": [{"from": "s0", "to": "s1"}],
                },
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["protocol-audit", "--input", str(bundle_file)]) == 0


def test_mcp_protocol_and_all_tools() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "verify_fhir_plan_qa",
                "arguments": {"plan": {"resourceType": "PlanDefinition", "id": "p1"}},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "check_dosage_boundaries",
                "arguments": {
                    "regimen": [{"agent": "alpha", "dose_mg": 20.0}],
                    "bounds_table": {"alpha": {"min_mg": 10.0, "max_mg": 50.0}},
                },
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "verify_milestone_fsm",
                "arguments": {
                    "fsm": {
                        "states": ["a", "b"],
                        "initial_state": "a",
                        "terminal_states": ["b"],
                        "transitions": [{"from": "a", "to": "b"}],
                    }
                },
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {
                "name": "run_protocol_qa_audit",
                "arguments": {"bundle": {"plan": {"resourceType": "PlanDefinition", "id": "p1"}}},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {"name": "check_license_status", "arguments": {}},
        },
    ]
    stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout_buf = io.StringIO()
    assert serve_stdio(stdin=stdin_buf, stdout=stdout_buf) == 0
    responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
    assert len(responses) == 7
    assert responses[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(responses[1]["result"]["tools"]) == 5
    for idx in range(2, 7):
        assert responses[idx]["result"]["isError"] is False


def test_mcp_4mib_line_guard() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin_buf = io.StringIO(oversized)
    stdout_buf = io.StringIO()
    assert serve_stdio(stdin=stdin_buf, stdout=stdout_buf) == 0
    resp = json.loads(stdout_buf.getvalue().strip())
    assert resp["error"]["code"] == -32600
