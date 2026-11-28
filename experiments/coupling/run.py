"""Run the fixed-model G1–G4 pilot against the real FBS executor."""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import random
import re
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

from feasibility_scheduler.acceptance import AcceptanceReport, contract_acceptor
from feasibility_scheduler.adapters.coupling_acceptance import make_coupling_acceptor
from feasibility_scheduler.adapters.exploration_acceptance import canonical_json
from feasibility_scheduler.client import ApiResponse, Outcome, RequestStatus
from feasibility_scheduler.events import EventLog
from feasibility_scheduler.executor import Executor
from feasibility_scheduler.models import Constraint, Task
from feasibility_scheduler.phi import ConstraintCheck
from feasibility_scheduler.store import TaskStore

MODULES = ("ingest.py", "payments.py", "refunds.py", "ledger.py", "main.py")
EDGES = (("ingest.py", "payments.py"), ("ingest.py", "refunds.py"),
         ("payments.py", "ledger.py"), ("refunds.py", "ledger.py"), ("ledger.py", "main.py"))
PLAN, FINAL = "initial-plan", "final-review"
ARMS = {"G1": (False, False), "G2": (False, True), "G3": (True, False), "G4": (True, True)}
RUBRIC = {
    "event_selection": "Verify cutoff inclusion and status filtering at the phases specified by the task.",
    "duplicate_identity": "Check exact duplicates and conflicting event IDs are distinguished, and multiple distinct refunds add.",
    "validation_and_money": "Check issue priority, minor-unit integer arithmetic, order states, and over-capture/refund handling.",
    "aggregation_and_output": "Check per-currency isolation, issue completeness, deterministic ordering, and adherence to the CLI interface.",
}
MODEL = "gpt-6.2-sol"
SEED = 20261128


def write(path, value):
    path.write_text(canonical_json(value) + "\n", encoding="utf-8")


class Model:
    def __init__(self, endpoint, api_key, directory):
        self.url = endpoint.rstrip("/") + "/chat/completions"
        self.key = api_key
        self.directory = directory
        self.calls = []

    def json(self, role, prompt, max_tokens):
        payload = {"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                   "reasoning_effort": "high", "max_completion_tokens": max_tokens,
                   "response_format": {"type": "json_object"}}
        request = urllib.request.Request(
            self.url, data=json.dumps(payload).encode(),
            headers={"Authorization": "Bearer " + self.key, "Content-Type": "application/json"})
        for attempt in (1, 2):
            started = time.monotonic()
            row = {"role": role, "attempt": attempt, "max_completion_tokens": max_tokens}
            try:
                with urllib.request.urlopen(request, timeout=180) as response:
                    data = json.load(response)
                usage = data.get("usage") or {}
                row.update(input_tokens=usage.get("prompt_tokens"),
                           output_tokens=usage.get("completion_tokens"),
                           cached_tokens=(usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
                           model_reported=data.get("model"), status="response")
                item = json.loads(data["choices"][0]["message"]["content"])
                if not isinstance(item, dict):
                    raise ValueError("Expected a JSON object")
                return item
            except urllib.error.HTTPError as exc:
                row["status"] = f"HTTP {exc.code}"
                if attempt == 1 and exc.code in (429, 500, 502, 503, 504):
                    time.sleep(2)
                    continue
                raise RuntimeError(row["status"]) from None
            except (ValueError, KeyError, IndexError, TypeError, OSError) as exc:
                row["status"] = type(exc).__name__
                raise RuntimeError(row["status"]) from None
            finally:
                row["seconds"] = round(time.monotonic() - started, 3)
                self.calls.append(row)
                print(f'{self.directory.name} {role} {row["status"]} {row["seconds"]}s', flush=True)


def parse_units(body):
    units = body["units"]
    if type(units) is not list or not 1 <= len(units) <= len(MODULES):
        raise ValueError("Expected one to five work units")
    assigned = {}
    for unit in units:
        if set(unit) != {"id", "files", "depends_on"}:
            raise ValueError("Incorrect unit schema")
        name, files, deps = (unit[k] for k in ("id", "files", "depends_on"))
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9-]{1,48}", name) or name in (PLAN, FINAL):
            raise ValueError("Invalid worker ID")
        if type(files) is not list or not files or type(deps) is not list:
            raise ValueError("Invalid files or dependencies")
        if any(file not in MODULES or file in assigned for file in files) or len(files) != len(set(files)):
            raise ValueError("Invalid or repeated module ownership")
        assigned.update(dict.fromkeys(files, name))
    ids = {unit["id"] for unit in units}
    if len(ids) != len(units) or set(assigned) != set(MODULES):
        raise ValueError("Every module requires one owner")
    graph = {}
    for unit in units:
        name, deps = unit["id"], unit["depends_on"]
        if any(not isinstance(dep, str) or dep not in ids or dep == name for dep in deps) or len(deps) != len(set(deps)):
            raise ValueError("Invalid dependency reference")
        graph[name] = set(deps)
    pending = dict(graph)
    reachable = {}
    while pending:
        ready = [name for name in pending if pending[name] <= reachable.keys()]
        if not ready:
            raise ValueError("Cyclic dependency graph")
        for name in ready:
            deps = pending.pop(name)
            reachable[name] = deps | {ancestor for dep in deps for ancestor in reachable[dep]}
    evidence = []
    for producer, consumer in EDGES:
        left, right = assigned[producer], assigned[consumer]
        ok = left == right or left in reachable[right]
        evidence.append(ConstraintCheck(f"{producer}->{consumer}", "SATISFIED" if ok else "VIOLATED",
                                       f"actual Root plan: {left} -> {right}"))
    return units, evidence


def task(name, deps, key, key_type, checks=()):
    return Task(name, dependencies=tuple(deps),
                constraints=tuple(Constraint(c.name, True) for c in checks), constraints_declared=True,
                output_contract={"type": "object", "required": [key],
                                 "properties": {key: {"type": key_type}}})


class Client:
    model, provider = MODEL, "openai-compatible"

    def __init__(self, model, brief, plan, units, work):
        self.service, self.brief, self.plan, self.work = model, brief, plan, work
        self.units = {unit["id"]: unit for unit in units}
        self.sent = {}

    def request_status(self, key):
        return RequestStatus.SENT if key in self.sent else RequestStatus.NOT_SENT

    def call(self, request):
        return asyncio.run(self.acall(request))

    async def acall(self, request):
        started = datetime.now(timezone.utc)
        name = request.task_id
        try:
            if name == PLAN:
                body = self.plan
            elif name == FINAL:
                body = {"files": {file: (self.work / file).read_text(encoding="utf-8") for file in MODULES}}
            else:
                unit = self.units[name]
                inputs = {}
                for dep in unit["depends_on"]:
                    for file in self.units[dep]["files"]:
                        inputs[file] = (self.work / file).read_text(encoding="utf-8")
                prompt = (self.brief + "\nImplement only the Python files assigned below. "
                          "Respect the shared interfaces. Return a JSON object with files mapping "
                          "exact assigned filenames to complete source text. Do not use Markdown.\n"
                          + canonical_json({"assigned": unit["files"], "accepted_dependencies": inputs}))
                body = await asyncio.to_thread(self.service.json, "worker:" + name, prompt, 8500)
            verdict, status = Outcome.SUCCESS, None
        except (OSError, RuntimeError) as exc:
            body, verdict, status = None, Outcome.INVALID_JSON, type(exc).__name__
        self.sent[request.idempotency_key] = ApiResponse(
            request_id=request.idempotency_key, idempotency_key=request.idempotency_key,
            task_id=name, provider=self.provider, model=self.model, outcome=verdict,
            status_code=200 if verdict is Outcome.SUCCESS else 0,
            raw_body=canonical_json(body) if body is not None else None, parsed_body=body,
            usage={}, error_type=status, retry_after_seconds=None, is_duplicate=False,
            duplicate_of=None, attempt=1, started_at=started, finished_at=datetime.now(timezone.utc),
            input_artifact_hash=request.input_artifact_hash)
        return self.sent[request.idempotency_key]


def run_arm(arm, run_root, blind_root, brief, endpoint, api_key):
    enforce, specific = ARMS[arm]
    directory = run_root / arm
    work = directory / "solution"
    work.mkdir(parents=True)
    assert not any(work.iterdir())
    service = Model(endpoint, api_key, directory)
    result = {"arm": arm, "model": MODEL, "enforce": enforce, "domain_rubric": specific,
              "initial_solution_files": [], "artifact_id": None}
    started = time.monotonic()
    try:
        plan = service.json("root", brief + '\nReturn only JSON {"units":[{"id":"worker-id",'
                            '"files":["name.py"],"depends_on":["other-worker-id"]}]}. '
                            "Design the actual initial task decomposition. Assign all five files. "
                            "Choose useful distinct responsibilities and preserve the required dependencies.", 4000)
        write(directory / "root-plan.json", plan)
        units, evidence = parse_units(plan)
        result["initial_plan_violations"] = [check.name for check in evidence if check.verdict == "VIOLATED"]
        indexed = {unit["id"]: unit for unit in units}
        tasks = [task(PLAN, (), "units", "array", evidence)]
        tasks.extend(task(unit["id"], [PLAN, *unit["depends_on"]], "files", "object") for unit in units)
        tasks.append(task(FINAL, indexed, "files", "object"))

        def review(packet):
            write(directory / "review-packet.json", packet.to_dict())
            response = service.json("acceptance", "Review the final code against the supplied task and "
                                    "the stated criteria. Do not modify it. Return JSON with task_id, "
                                    "packet_sha256 and criteria mapping each criterion ID to an object "
                                    'with status ("pass", "revise" or "unknown") and reason.\n'
                                    + canonical_json({"task": brief, "packet": packet.to_dict(),
                                                      "packet_sha256": packet.sha256}), 6000)
            write(directory / "review-response.json", response)
            return response

        options = {"domain_criteria": {FINAL: RUBRIC}} if specific else {}
        final_accept = make_coupling_acceptor(mode="domain_specific" if specific else "generic",
                                              task_ids=[FINAL], reviewer=review, **options)

        def accept(current, response):
            structural = contract_acceptor(current, response)
            if not structural.passed or current.id == PLAN:
                return structural
            if current.id == FINAL:
                artifact_id = uuid.uuid4().hex
                archive = blind_root / artifact_id
                archive.mkdir()
                for name, contents in response.parsed_body["files"].items():
                    (archive / name).write_text(contents, encoding="utf-8")
                result["artifact_id"] = artifact_id
                return final_accept(current, response)
            files = response.parsed_body["files"]
            if (set(files) != set(indexed[current.id]["files"])
                    or any(not isinstance(s, str) or not s.strip() for s in files.values())):
                return AcceptanceReport(current.id, False, errors=("missing or extra owned source",))
            for name, contents in files.items():
                (work / name).write_text(contents, encoding="utf-8")
            return structural

        with TaskStore(directory / "state.sqlite3") as store:
            log = EventLog(directory / "events.jsonl", run_id=arm)
            outcome = Executor(tasks, store=store, log=log, max_concurrency=2, max_attempts=1,
                               client=Client(service, brief, plan, units, work), acceptor=accept,
                               checks={PLAN: evidence}, observed_constraints={} if enforce else {
                                   PLAN: [check.name for check in evidence]}).run()
        result.update(states={name: state.value for name, state in outcome.states.items()},
                      verdict=outcome.verdict.to_dict())
    except (KeyError, ValueError, RuntimeError, TypeError) as exc:
        result["runner_error"] = str(exc)[:240]
    result.update(seconds=round(time.monotonic() - started, 3), model_calls=service.calls)
    write(directory / "result.json", result)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    base = Path(__file__).with_name("order_close.md")
    brief = base.read_text(encoding="utf-8")
    args.directory.mkdir()
    blind = args.directory / "blind"
    blind.mkdir()
    runs = args.directory / "runs"
    runs.mkdir()
    order = list(ARMS)
    random.Random(SEED).shuffle(order)
    results = []
    for arm in order:
        result = run_arm(arm, runs, blind, brief, os.environ["MODEL_BASE_URL"], os.environ["MODEL_API_KEY"])
        results.append(result)
        print(f'{arm} completed. Final candidate: {bool(result["artifact_id"])}.', flush=True)
    write(args.directory / "manifest.json", {"single_pilot": True, "model": MODEL, "seed": SEED,
          "source_commit": os.environ.get("GITHUB_SHA"), "task_sha256": hashlib.sha256(base.read_bytes()).hexdigest(),
          "order": order, "results": results})


if __name__ == "__main__":
    main()
