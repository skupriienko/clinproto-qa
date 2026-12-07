"""CLI entrypoint for symbiotic-clinical-protocol-qa."""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .engine import run_protocol_qa_audit
from .fhir_qa import check_dosage_boundaries, verify_fhir_plan
from .milestone_fsm import verify_milestone_fsm


def _read_json(path: str) -> Any:
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    return json.loads(text)


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="symbiotic-clinical-protocol-qa",
        description="Non-diagnostic HL7 FHIR rule-table & recovery milestone FSM QA verifier.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_fhir = sub.add_parser("fhir-qa", help="Verify FHIR PlanDefinition/DetectedIssue QA.")
    p_fhir.add_argument("--input", required=True, help="JSON file or '-' for stdin.")

    p_dose = sub.add_parser("dosage-check", help="Check dosage range bounds & interactions.")
    p_dose.add_argument("--input", required=True, help="JSON file or '-' for stdin.")

    p_fsm = sub.add_parser("milestone-fsm", help="Verify milestone FSM consistency.")
    p_fsm.add_argument("--input", required=True, help="JSON file or '-' for stdin.")

    p_audit = sub.add_parser("protocol-audit", help="Run full integrated protocol QA audit.")
    p_audit.add_argument("--input", required=True, help="JSON bundle or '-' for stdin.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning exit status code."""
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "fhir-qa":
        data = dict(_read_json(args.input))
        plan = dict(data.get("plan", data))
        matrix = list(data.get("contraindication_matrix", []))
        res = verify_fhir_plan(plan, contraindication_matrix=matrix)
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "dosage-check":
        data = dict(_read_json(args.input))
        res = check_dosage_boundaries(
            list(data.get("regimen", [])),
            dict(data.get("bounds_table", {})),
            interaction_rules=list(data.get("interaction_rules", [])),
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "milestone-fsm":
        fsm = dict(_read_json(args.input))
        print(json.dumps(verify_milestone_fsm(fsm), indent=2))
        return 0

    if args.command == "protocol-audit":
        bundle = dict(_read_json(args.input))
        print(json.dumps(run_protocol_qa_audit(bundle), indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
