"""clinproto-qa: Non-diagnostic FHIR & Milestone FSM QA."""

from __future__ import annotations

from .engine import check_license_status, run_protocol_qa_audit
from .fhir_qa import NON_DIAGNOSTIC_DISCLAIMER, check_dosage_boundaries, verify_fhir_plan
from .milestone_fsm import verify_milestone_fsm

__all__ = [
    "NON_DIAGNOSTIC_DISCLAIMER",
    "check_dosage_boundaries",
    "check_license_status",
    "run_protocol_qa_audit",
    "verify_fhir_plan",
    "verify_milestone_fsm",
]

__version__ = "0.1.2"
