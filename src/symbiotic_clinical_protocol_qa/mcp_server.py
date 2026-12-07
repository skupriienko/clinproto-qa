"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28)."""
from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import check_license_status, run_protocol_qa_audit
from .fhir_qa import check_dosage_boundaries, verify_fhir_plan
from .milestone_fsm import verify_milestone_fsm

SERVER_NAME = "symbiotic-clinical-protocol-qa-mcp"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "verify_fhir_plan_qa",
        "description": "Validate synthetic FHIR PlanDefinition/DetectedIssue & contraindications.",
        "inputSchema": {
            "type": "object",
            "required": ["plan"],
            "properties": {
                "plan": {"type": "object"},
                "contraindication_matrix": {"type": "array"},
            },
        },
    },
    {
        "name": "check_dosage_boundaries",
        "description": "Verify numeric dosage range bounds and pairwise interaction rule tables.",
        "inputSchema": {
            "type": "object",
            "required": ["regimen", "bounds_table"],
            "properties": {
                "regimen": {"type": "array"},
                "bounds_table": {"type": "object"},
                "interaction_rules": {"type": "array"},
            },
        },
    },
    {
        "name": "verify_milestone_fsm",
        "description": "Verify milestone FSM reachability, deadlocks, and duration bounds.",
        "inputSchema": {
            "type": "object",
            "required": ["fsm"],
            "properties": {"fsm": {"type": "object"}},
        },
    },
    {
        "name": "run_protocol_qa_audit",
        "description": "Execute integrated FHIR, dosage boundary, and milestone FSM QA audit.",
        "inputSchema": {
            "type": "object",
            "required": ["bundle"],
            "properties": {"bundle": {"type": "object"}},
        },
    },
    {
        "name": "check_license_status",
        "description": "Return OSS Apache-2.0 license metadata and non-diagnostic disclaimer.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "verify_fhir_plan_qa":
        return verify_fhir_plan(
            dict(args["plan"]),
            contraindication_matrix=list(args.get("contraindication_matrix", [])),
        )
    if name == "check_dosage_boundaries":
        return check_dosage_boundaries(
            list(args["regimen"]),
            dict(args["bounds_table"]),
            interaction_rules=list(args.get("interaction_rules", [])),
        )
    if name == "verify_milestone_fsm":
        return verify_milestone_fsm(dict(args["fsm"]))
    if name == "run_protocol_qa_audit":
        return run_protocol_qa_audit(dict(args["bundle"]))
    if name == "check_license_status":
        return check_license_status()
    raise ValueError(f"Unknown tool: {name}")


def handle_request(request: dict[str, Any]) -> dict[str, Any] | None:
    """Dispatch a single JSON-RPC 2.0 request."""
    req_id = request.get("id")
    method = request.get("method")
    params = request.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        tool_args = dict(params.get("arguments") or {})
        try:
            payload = _call_tool(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Tool error: {exc}"}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
    """Run blocking stdio JSON-RPC 2.0 loop with 4 MiB line guard."""
    in_stream = stdin if stdin is not None else sys.stdin
    out_stream = stdout if stdout is not None else sys.stdout

    while True:
        raw_line = in_stream.readline(MAX_STDIN_LINE_BYTES + 1)
        if not raw_line:
            break
        if len(raw_line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            while raw_line and not raw_line.endswith("\n"):
                raw_line = in_stream.readline(MAX_STDIN_LINE_BYTES)
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request exceeds 4 MiB line limit"},
            }
            out_stream.write(json.dumps(err_resp) + "\n")
            out_stream.flush()
            continue

        stripped = raw_line.strip()
        if not stripped:
            continue

        try:
            req = json.loads(stripped)
        except json.JSONDecodeError as exc:
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            out_stream.write(json.dumps(err_resp) + "\n")
            out_stream.flush()
            continue

        if not isinstance(req, dict):
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Invalid Request: expected JSON object"},
            }
            out_stream.write(json.dumps(err_resp) + "\n")
            out_stream.flush()
            continue

        resp = handle_request(req)
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()

    return 0


def main() -> int:
    """Entrypoint for symbiotic-clinical-protocol-qa-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
