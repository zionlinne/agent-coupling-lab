"""Treatment isolation and verdict plumbing; scripted callbacks are not LLM evidence."""
import pytest

from feasibility_scheduler.acceptance import AcceptanceReport
from feasibility_scheduler.adapters.coupling_acceptance import make_coupling_acceptor, GENERIC_CRITERIA
from feasibility_scheduler.client import ApiRequest
from feasibility_scheduler.fake_client import FakeClient, Step
from feasibility_scheduler.models import Task


def task():
    return Task("a", constraints_declared=True, output_contract={"type":"object","required":["code"]},
                payload={"question":"Implement the specified program."})


def response():
    return FakeClient([Step.success('{"code":"print(1)"}')]).call(
        ApiRequest(task_id="a", idempotency_key="attempt-1", prompt="work"))


@pytest.mark.parametrize("mode,expected", [("generic", set(GENERIC_CRITERIA)), ("domain_specific", {"specific"})])
def test_rubric_treatment_isolated(mode, expected):
    seen = []
    def review(packet):
        p = packet.to_dict()
        seen.append(set(p["criteria"]))
        assert p["payload"] == task().payload
        return {"task_id": p["task_id"], "packet_sha256": packet.sha256,
                "criteria": {c: {"status":"pass","reason":"scripted test"} for c in p["criteria"]}}
    kwargs = {"domain_criteria":{"a":{"specific":"Check the specified behavior."}}} if mode == "domain_specific" else {}
    report = make_coupling_acceptor(mode=mode, task_ids=["a"], reviewer=review, **kwargs)(task(), response())
    assert report.passed
    assert seen == [expected]
    assert any(x.startswith("artifact_binding_sha256:") for x in report.checks)


@pytest.mark.parametrize("outcome", [True, False, None])
def test_programmatic_verifier_has_no_silent_fallback(outcome):
    def verify(t, r):
        if outcome is None:
            return None
        return AcceptanceReport(t.id, outcome, errors=() if outcome else ("failed test",))
    report = make_coupling_acceptor(mode="domain_specific", task_ids=["a"], domain_verifier=verify)(task(), response())
    assert report.passed is (outcome is True)
    if outcome is None:
        assert report.error


def test_missing_or_mixed_treatment_rejected():
    with pytest.raises(ValueError):
        make_coupling_acceptor(mode="domain_specific", task_ids=["a"])
    with pytest.raises(ValueError):
        make_coupling_acceptor(mode="generic", task_ids=["a"], reviewer=lambda p: None,
                               domain_criteria={"a":{"specific":"test"}})
