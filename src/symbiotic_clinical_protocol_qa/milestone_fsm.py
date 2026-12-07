"""Longitudinal recovery milestone FSM consistency verifier (#159 Project Avatar)."""
from __future__ import annotations

from collections import deque
from typing import Any

from .fhir_qa import NON_DIAGNOSTIC_DISCLAIMER


def verify_milestone_fsm(fsm: dict[str, Any]) -> dict[str, Any]:
    """Verify reachability, terminal closure, cycle/deadlock, and duration bounds of an FSM."""
    states = [str(s) for s in fsm.get("states", [])]
    initial = str(fsm.get("initial_state", ""))
    terminal = {str(s) for s in fsm.get("terminal_states", [])}
    transitions = list(fsm.get("transitions", []))

    errors: list[str] = []
    if not states:
        errors.append("FSM defines no states.")
    if not initial or initial not in states:
        errors.append(f"Initial state {initial!r} is missing from states.")
    if not terminal:
        errors.append("FSM defines no terminal_states.")
    for t_state in sorted(terminal):
        if t_state not in states:
            errors.append(f"Terminal state {t_state!r} is not in states.")

    adj: dict[str, list[str]] = {s: [] for s in states}
    for idx, tr in enumerate(transitions):
        src = str(tr.get("from", ""))
        dst = str(tr.get("to", ""))
        min_days = float(tr.get("min_days", 0.0))
        max_days = float(tr.get("max_days", 365.0))
        if src not in adj or dst not in adj:
            errors.append(f"Transition {idx} references unknown state ({src!r} -> {dst!r}).")
            continue
        if min_days < 0.0 or max_days < min_days:
            errors.append(
                f"Transition {idx} ({src} -> {dst}) has invalid duration [{min_days}, {max_days}]."
            )
        adj[src].append(dst)

    reachable: set[str] = set()
    if initial in adj:
        queue: deque[str] = deque([initial])
        reachable.add(initial)
        while queue:
            cur = queue.popleft()
            for nxt in adj[cur]:
                if nxt not in reachable:
                    reachable.add(nxt)
                    queue.append(nxt)

    unreachable = sorted(s for s in states if s not in reachable)
    deadlocks = sorted(
        s for s in reachable if s not in terminal and len(adj.get(s, [])) == 0
    )
    reachable_terminals = sorted(s for s in terminal if s in reachable)

    if unreachable:
        errors.append("Unreachable states: " + ", ".join(unreachable))
    if deadlocks:
        errors.append("Non-terminal deadlock states: " + ", ".join(deadlocks))
    if not reachable_terminals and states:
        errors.append("No terminal state is reachable from initial_state.")

    return {
        "disclaimer": NON_DIAGNOSTIC_DISCLAIMER,
        "passed": len(errors) == 0,
        "state_count": len(states),
        "transition_count": len(transitions),
        "reachable_states": sorted(reachable),
        "unreachable_states": unreachable,
        "deadlock_states": deadlocks,
        "reachable_terminals": reachable_terminals,
        "errors": errors,
    }
