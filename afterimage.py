"""Local synthetic dispatch experiment. No network, payment or shipment."""

import json, sqlite3, tempfile
from pathlib import Path
from itertools import permutations


def reconcile(baseline, observations):
    # Ignore wall time and duplicate reads. Independent branches can arrive in either order.
    keys = {r["key"] for r in baseline}
    grouped = {k: set() for k in keys}
    observed = set()
    for row in observations:
        if row["key"] in keys and row["receipt"]:
            grouped[row["key"]].add(row["receipt"])
            observed.add(row["key"])
    findings = []
    for step in baseline:
        key = step["key"]
        actual = grouped[key]
        if len(actual) > 1:
            reason = "DUPLICATE"
        elif key not in observed:
            reason = "UNKNOWN"
        elif actual != {step["receipt"]}:
            reason = "MISMATCH"
        else:
            continue
        findings.append(dict(step=key, reason=reason))
    return findings


def simulate(case):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "receipts.sqlite"
        db = sqlite3.connect(path)
        db.execute("create table ledger (id text primary key, operation text)")
        base = [
            dict(key="PO42/pack", receipt="P-001"),
            dict(key="PO42/check", receipt="C-001"),
            dict(key="PO42/ship", receipt="S-001"),
        ]
        db.executemany(
            "insert into ledger values (?,?)", [(r["receipt"], r["key"]) for r in base]
        )
        db.commit()
        db.close()  # Response lost. The caller must re-open the store.
        db = sqlite3.connect(path)
        if case == "duplicate":
            db.execute("insert into ledger values ('S-002','PO42/ship')")
        elif case == "mismatch":
            db.execute("update ledger set id='S-099' where operation='PO42/ship'")
        db.commit()
        rows = [dict(key=k, receipt=i) for i, k in db.execute("select * from ledger")]
        db.close()
        if case == "unknown":
            rows = rows[:2]
        if case == "repeat":
            rows.append(rows[-1])
        return base, rows


def run():
    report = []
    trial = 0
    for case, want in [
        ("repeat", "CLEAR"),
        ("duplicate", "DUPLICATE"),
        ("unknown", "UNKNOWN"),
        ("mismatch", "MISMATCH"),
    ]:
        base, rows = simulate(case)
        n = 0
        for order in permutations(range(len(rows))):
            diffs = reconcile(base, [rows[i] for i in order])
            got = diffs[0]["reason"] if diffs else "CLEAR"
            assert got == want and (not diffs or diffs[0]["step"] == "PO42/ship")
            n += 1
        report.append(dict(case=case, rows=rows, classification=got, orders=n))
        trial += n
    foreign = dict(key="PO99/ship", receipt="S-002")
    assert not reconcile(base, base + [foreign])
    assert reconcile(base, base[1:])[0]["step"] == "PO42/pack"
    print(trial, "permutations + 2 isolation checks")
    Path("cases.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
