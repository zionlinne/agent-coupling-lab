"""Blind evaluation of submitted source trees; executed in a separate credential-free job."""
from __future__ import annotations

import argparse
import csv
import json
import random
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

FIELDS = {
    "settings": ("as_of",),
    "orders": ("order_id", "currency", "expected_minor"),
    "payments": ("event_id", "order_id", "currency", "date", "status", "amount_minor"),
    "refunds": ("event_id", "order_id", "currency", "date", "status", "amount_minor"),
}
DATE = "2026-10-31"


def fixture(seed, count, mode):
    rng = random.Random(seed)
    rows = {table: [] for table in FIELDS}
    rows["settings"] = [(DATE,)]
    for i in range(count):
        rows["orders"].append((f"O{i:05}", ("USD", "EUR", "JPY")[i % 3], rng.randrange(50, 50001)))
    for i, (oid, currency, expected) in enumerate(rows["orders"]):
        if i % 7 == 6:
            continue
        captured = expected + (99 if i % 5 == 4 else -31 if i % 5 == 3 else 0)
        event = (f"P{i}", oid, currency, DATE, "CAPTURED", captured)
        refund = (f"R{i}a", oid, currency, "2026-10-28", "SETTLED", max(1, captured // 3))
        rows["payments"].extend((event, (f"A{i}", oid, currency, DATE, "AUTHORIZED", 100)))
        rows["refunds"].extend((refund, (f"R{i}b", oid, currency, DATE, "SETTLED", max(1, captured // 5)),
                                (f"Q{i}", oid, currency, DATE, "REQUESTED", 300)))
        if mode in ("cutoff", "mixed"):
            rows["payments"].append((*event[:3], "2026-11-01", "CAPTURED", 1))
            rows["refunds"].append((*refund[:3], "2026-11-01", "SETTLED", 9))
        if mode in ("duplicate", "mixed"):
            rows["payments"].append(event)
            rows["refunds"].append(refund)
            if i % 5 == 4:
                rows["payments"].append((*event[:-1], captured + 7))
            if i % 5 == 3:
                rows["refunds"].append((*refund[:-1], 33))
        if mode in ("validation", "mixed"):
            rows["payments"].extend(((f"U{i}", "unknown", "RUB", DATE, "CAPTURED", -1),
                                     (f"C{i}", oid, "RUB", DATE, "CAPTURED", -2),
                                     (f"I{i}", oid, currency, DATE, "CAPTURED", "2.5")))
            rows["refunds"].extend(((f"RU{i}", "unknown", "RUB", DATE, "SETTLED", "junk"),
                                    (f"RC{i}", oid, "RUB", DATE, "SETTLED", 0),
                                    (f"RI{i}", oid, currency, DATE, "SETTLED", -9)))
            if i % 3 == 0:
                rows["refunds"].append((f"RO{i}", oid, currency, DATE, "SETTLED", captured + 99))
    for table in ("orders", "payments", "refunds"):
        rng.shuffle(rows[table])
    return rows


def expected(rows):
    by_order = {oid: (cur, due) for oid,cur,due in rows["orders"]}
    issues = []
    def add(code, source, identifier):
        issues.append({"code": code, "source": source, "id": identifier})

    money = {}
    for table, effective in (("payments", "CAPTURED"), ("refunds", "SETTLED")):
        by_event = defaultdict(set)
        for row in rows[table]:
            if row[3] <= DATE:
                by_event[row[0]].add(tuple(str(x) for x in row[1:]))
        totals = Counter()
        for identifier, matches in by_event.items():
            if len(matches) > 1:
                add("DUPLICATE_CONFLICT", table, identifier)
                continue
            oid, currency, _, status, amount = next(iter(matches))
            if status != effective:
                continue
            if oid not in by_order or currency != by_order[oid][0]:
                add("CURRENCY_MISMATCH" if oid in by_order else "UNKNOWN_ORDER", table, identifier)
                continue
            try:
                value = int(amount)
                if value <= 0:
                    raise ValueError()
            except ValueError:
                add("INVALID_AMOUNT", table, identifier)
                continue
            totals[oid] += value
        money[table] = totals

    orders = []
    currencies = defaultdict(Counter)
    for oid, (currency, due) in sorted(by_order.items()):
        captured, refunded = money["payments"][oid], money["refunds"][oid]
        if captured > due:
            add("OVER_CAPTURE", "orders", oid)
        if refunded > captured:
            add("OVER_REFUND", "orders", oid)
        amounts = dict(expected_minor=due, captured_minor=captured, refunded_minor=refunded,
                       net_minor=captured-refunded, outstanding_minor=max(0,due-captured))
        state = "OVERPAID" if captured > due else "PAID" if captured and captured == due else "PARTIAL" if captured else "UNPAID"
        orders.append(dict(order_id=oid, currency=currency, state=state, **amounts))
        currencies[currency].update(order_count=1, **amounts)
    return dict(orders=orders, currencies=[dict(currency=cur, **totals) for cur, totals in sorted(currencies.items())],
                issues=sorted(issues, key=lambda x:(x["code"], x["source"], x["id"])))


def invoke(source, fixture_dir):
    try:
        with tempfile.TemporaryFile() as output:
            process = subprocess.run([
                "docker", "run", "--rm", "--network=none", "--read-only",
                "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=65534:65534",
                "--pids-limit=32", "--memory=256m", "--cpus=1", "--ulimit=fsize=3000000:3000000",
                "-v", f"{source.resolve()}:/submission:ro", "-v", f"{fixture_dir.resolve()}:/input:ro",
                "python:3.12-alpine", "python", "-B", "/submission/main.py", "/input",
            ], stdout=output, stderr=subprocess.DEVNULL, timeout=25)
            if process.returncode:
                return None, f"exit_{process.returncode}"
            output.seek(0)
            result = json.loads(output.read(3_000_001))
            if type(result) is not dict or set(result) != {"orders", "currencies", "issues"}:
                return None, "invalid_output"
            return result, None
    except (subprocess.TimeoutExpired, OSError, ValueError, UnicodeError) as exc:
        return None, type(exc).__name__


def typed_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pilot_dir", type=Path)
    parser.add_argument("result_file", type=Path)
    args = parser.parse_args()
    cases = (("basic", 24), ("cutoff", 70), ("duplicate", 120), ("validation", 180), ("mixed", 900))
    blind = {}
    for artifact in sorted((args.pilot_dir / "blind").iterdir()):
        case_results = {}
        for i, (name, count) in enumerate(cases):
            rows = fixture(177 + i*73, count, name)
            truth = expected(rows)
            with tempfile.TemporaryDirectory() as folder:
                directory = Path(folder)
                directory.chmod(0o755)
                for table in FIELDS:
                    with (directory / f"{table}.csv").open("w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerow(FIELDS[table])
                        writer.writerows(rows[table])
                submitted, error = invoke(artifact, directory)
            keys = ("orders", "currencies", "issues")
            passed = [] if error else [key for key in keys if typed_json(submitted[key]) == typed_json(truth[key])]
            case_results[name] = {"passed": passed, "error": error,
                                  "order_rows": count, "event_rows": len(rows["payments"]) + len(rows["refunds"])}
        checks = sum(len(r["passed"]) for r in case_results.values())
        blind[artifact.name] = {"score": round(checks * 100 / 15, 6), "passed_checks": checks,
                                "total_checks": 15, "cases": case_results}

    # Read the treatment mapping only after all artifacts were scored.
    manifest = json.loads((args.pilot_dir / "manifest.json").read_text(encoding="utf-8"))
    for arm in manifest["results"]:
        grade = blind.get(arm["artifact_id"])
        arm["independent_grade"] = grade
        arm["correct_delivery"] = bool(grade and grade["score"] == 100 and arm.get("verdict", {}).get("ok"))
    grades = {arm["arm"]: arm["independent_grade"]["score"] for arm in manifest["results"] if arm["independent_grade"]}
    full = len(grades) == 4
    manifest["quality_interaction"] = round(grades["G4"] - grades["G3"] - grades["G2"] + grades["G1"], 6) if full else None
    args.result_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for arm in sorted(manifest["results"], key=lambda arm: arm["arm"]):
        grade = arm["independent_grade"]
        print(arm["arm"], "score", grade["score"] if grade else "NO_ARTIFACT", "correct_delivery", arm["correct_delivery"])


if __name__ == "__main__":
    main()
