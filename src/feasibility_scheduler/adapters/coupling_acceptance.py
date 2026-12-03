"""Frozen acceptance-factor treatments; Host remains the verdict authority."""
from __future__ import annotations

import hashlib
from typing import Iterable, Mapping

from ..acceptance import AcceptanceReport, Acceptor, contract_acceptor, run_acceptance
from ..models import Task
from .exploration_acceptance import RootReview, canonical_json, make_exploration_acceptor

# Generic review receives the original task and artifact, not a hidden domain rubric.
GENERIC_CRITERIA = {
    "completion": "Assess whether the artifact satisfies the supplied task requirements.",
    "correctness": "Check correctness, internal consistency, and whether claimed results are supported.",
    "limits": "Identify material errors, missing information and unresolved uncertainty.",
}


def make_coupling_acceptor(
    *, mode: str, task_ids: Iterable[str],
    reviewer: RootReview | None = None,
    domain_criteria: Mapping[str, Mapping[str, str]] | None = None,
    domain_verifier: Acceptor | None = None,
) -> Acceptor:
    """A0 generic semantic review; A1 frozen domain rubric OR trusted domain verifier.

    Both modes share output-contract checks, report normalization and Host enforcement.
    Select a single A1 implementation per domain before the experiment. External final
    scoring is NOT an argument to this factory.
    """
    ids = tuple(task_ids)
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("task_ids must be nonempty and unique")
    if mode == "generic":
        if reviewer is None or domain_criteria is not None or domain_verifier is not None:
            raise ValueError("generic mode requires reviewer only")
        rubrics = {tid: dict(GENERIC_CRITERIA) for tid in ids}
        accept = make_exploration_acceptor(criteria_by_task=rubrics, root_review=reviewer,
                                            require_report=False)
        treatment = "generic_semantic"
    elif mode == "domain_specific":
        if (domain_criteria is None) == (domain_verifier is None):
            raise ValueError("select exactly one domain-specific acceptance implementation")
        if domain_criteria is not None:
            if reviewer is None or set(domain_criteria) != set(ids):
                raise ValueError("domain rubric must cover all tasks; reviewer required")
            accept = make_exploration_acceptor(criteria_by_task=domain_criteria,
                                                root_review=reviewer, require_report=False)
            treatment = "domain_semantic"
        else:
            if reviewer is not None or not callable(domain_verifier):
                raise ValueError("domain verifier must be a trusted callable; no reviewer in this mode")
            accept = domain_verifier
            treatment = "domain_programmatic"
    else:
        raise ValueError(f"unknown acceptance treatment: {mode!r}")

    def evaluate(task: Task, response) -> AcceptanceReport:
        if task.id not in ids:
            return AcceptanceReport(task.id, False, error="task outside frozen experiment")
        base = run_acceptance(contract_acceptor, task, response)
        if base is None or not base.passed:
            return base or AcceptanceReport(task.id, False, error="missing contract verdict")
        binding = hashlib.sha256(canonical_json({
            "task_id": task.id, "payload": task.payload, "dependencies": task.dependencies,
            "constraints": [{"name": c.name, "value": c.value,
                             "is_declared_empty": c.is_declared_empty} for c in task.constraints],
            "constraints_declared": task.constraints_declared, "output_contract": task.output_contract,
            "artifact": response.parsed_body, "request_id": response.request_id,
            "idempotency_key": response.idempotency_key,
        }).encode("utf-8")).hexdigest()
        result = run_acceptance(accept, task, response)
        marks = (*base.checks, f"acceptance_treatment:{treatment}", f"artifact_binding_sha256:{binding}")
        if result is None:
            return AcceptanceReport(task.id, False, marks, error="missing acceptance verdict")
        return AcceptanceReport(task.id, result.passed, (*marks, *result.checks),
                                result.errors, result.error)

    return evaluate
