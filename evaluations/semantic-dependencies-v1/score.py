#!/usr/bin/env python3
"""Replay recorded votes. This never generates, edits or regrades a message."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parent
TOOLS = runpy.run_path(str(ROOT.parents[1] / "scripts/results.py"))
READ = {"supported": "correct", "partial": "partial", "misread": "wrong"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"),
                      object_pairs_hook=TOOLS["unique_object"])


def load():
    protocol, retest = read("protocol.json"), read("reader-retest.json")
    tables = []
    for name in ("cases.jsonl", "rubrics.jsonl"):
        text = (ROOT / name).read_text(encoding="utf-8")
        require(hashlib.sha256(text.encode()).hexdigest() == protocol["inputs_sha256"][name], name)
        rows = [json.loads(line) for line in text.splitlines()]
        require([r["id"] for r in rows] == list(protocol["families"]), "case ID mismatch")
        tables.append({r["id"]: r for r in rows})
    first = TOOLS["expand"](read("study.results.json"))
    require(digest(first) == retest["prior_sha256"], "initial evidence changed")
    second = TOOLS["expand"](read("reader-retest.results.json"))
    require({r["id"] for r in first} == tables[0].keys(), "initial IDs do not match cases")
    require({r["id"] for r in second} == retest["items"].keys()
            and tables[0].keys().isdisjoint(retest["items"]), "retest IDs overlap or differ")
    return protocol, retest, *tables, {r["id"]: r["results"] for r in first + second}


def votes(record, checks=None):
    """Keep splits explicit. Missing votes or unknown check names are data errors."""
    require(isinstance(record["text"], str) and record["text"].strip(), "empty submission")
    require(len(record["votes"]) == 2, "expected two independent votes")
    labels = []
    for label, reason in record["votes"]:
        if checks is None:
            require(label in READ.values(), "unknown reading verdict")
        else:
            require(isinstance(label, list) and len(label) == len(set(label))
                    and set(label) <= checks | {"veto"}, "unknown or repeated check")
            label = tuple(sorted(label))
        require(isinstance(reason, str) and (label in ((), "correct") or reason.strip()),
                "negative vote needs a reason")
        labels.append(label)
    return labels[0] if labels[0] == labels[1] else "split"


def score(protocol, retest, cases, rubrics, records):
    require(set(records) == cases.keys() | retest["items"].keys(), "missing or extra case")
    totals = Counter()
    problems = []
    initial, repeat = {}, {}
    observations = {}
    unresolved = set()
    packets = {"direct": [], "reading": [], "repeat": []}

    for cid, slots in records.items():
        first = cid in cases
        actual = ["current", "near"] if cid == "F" else ["current"]
        direct = {}
        if first:
            refs = {s["id"] for s in cases[cid]["source"]}
            checks = rubrics[cid]["checks"]
            keys = {c["id"] for c in checks}
            require(len(keys) == len(checks) == 4 and all(c["basis"] and
                    set(c["basis"]) <= refs for c in checks), "broken evidence anchors")
            faults = [s for s in slots if s.startswith("miss_")]
            require(len(faults) == 2 and all(s[5:] in keys for s in faults), "invalid fault")
            direct = {"match": (), "paraphrase": (), **{s: (s[5:],) for s in faults}}
            initial[cid] = {"direct": {s: slots[s]["text"] for s in direct}, "reading": {}}
            answers = {f"{s}_{k}" for s in actual for k in ("free", "asked")}
            controls = {"supported", "misread"}
        else:
            actual = []
            answers = {f"{k}_{n}" for n in (1, 2) for k in ("free", "asked")}
            controls = set(READ)
            repeat[cid] = {}
        require(set(slots) == set(direct) | set(actual) | answers | controls, f"invalid slots {cid}")

        for slot, rec in slots.items():
            writing = slot in direct or slot in actual
            panel = "direct" if writing else ("reading" if first else "repeat")
            packets[panel].append((rec["blind_id"], rec["position"]))
            verdict = votes(rec, keys if writing else None)
            label = f"{cid}/{slot}"
            if writing:
                size = sum(any(c.isalnum() for c in w) for w in rec["text"].split())
                limit_ok = size <= cases[cid]["limit"]
                if slot in direct:
                    kind = "fault localized" if direct[slot] else "valid accepted"
                    ok = verdict == direct[slot] and limit_ok
                else:
                    kind = "writer submissions"
                    ok = verdict == () and limit_ok
                    observations[label] = {"failed": verdict, "words": size, "within_limit": limit_ok}
            elif slot in controls:
                kind = panel + " controls"
                ok = verdict == READ[slot]
                (initial[cid]["reading"] if first else repeat[cid])[slot] = rec["text"]
            else:
                kind = panel + (" free" if "free" in slot else " asked")
                observations[label] = verdict
                ok = verdict == "correct"
            totals[kind + " total"] += 1
            totals[kind + " passed"] += int(ok)
            if verdict == "split":
                totals[panel + " splits"] += 1
                if panel == "reading":
                    unresolved.add(cid)
            if not ok:
                problems.append(label)

    for name, entries in packets.items():
        require(len(set(t for t, _ in entries)) == len(entries) and
                sorted(i for _, i in entries) == list(range(1, len(entries) + 1)), name)
    require(digest(initial) == protocol["controls_sha256"], "initial controls changed")
    require(digest(repeat) == retest["controls_sha256"], "retest controls changed")

    def complete(group):
        return totals[group + " passed"] == totals[group + " total"] > 0

    direct_ok = complete("fault localized") and complete("valid accepted") and not totals["direct splits"]
    initial_ok = direct_ok and complete("reading controls") and not totals["reading splits"]
    retest_ok = (complete("repeat controls") and not totals["repeat splits"]
                 and complete("repeat asked") and all(v != "wrong" for k, v in observations.items()
                                                      if k.split("/")[0] in repeat and "free" in k))
    covered = {item["family"] for item in retest["items"].values()}
    ready = direct_ok and complete("reading controls") and retest_ok and unresolved <= covered
    return {"initial_gate": initial_ok, "retest_gate": retest_ok,
            "ready_for_study_design": ready,
            "counts": dict(sorted(totals.items())), "inspect": problems, "observations": observations}


if __name__ == "__main__":
    print(json.dumps(score(*load()), indent=2, ensure_ascii=False))
