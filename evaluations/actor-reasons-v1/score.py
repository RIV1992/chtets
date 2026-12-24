"""Replay the recorded decisions. This does not rejudge writing quality."""
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
TOOLS = runpy.run_path(str(HERE.parents[1] / "scripts/results.py"))
ARMS = ("base", "main", "rc3", "candidate")


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"),
                      object_pairs_hook=TOOLS["unique_object"])


def require(condition, label):
    if not condition:
        raise ValueError(f"Incomplete or inconsistent record: {label}")


def decode(case):
    outputs = case["results"]
    require(set(outputs) == set(ARMS) and len(case["panels"]) == 2, case["id"])
    votes = {arm: [] for arm in ARMS}
    for panel in case["panels"]:
        order = panel["order"]
        require(sorted(order) == sorted(ARMS), case["id"])
        for arm, accepted, invented in zip(order, panel["accept"], panel["invented"], strict=True):
            require(all(type(x) is int and x in (0, 1) for x in (accepted, invented)), arm)
            require(not (accepted and invented), arm)
            votes[arm].append(accepted)
    return {arm: (all(grades) and len(outputs[arm]["text"].split()) <= case["cap"])
            for arm, grades in votes.items()}


def totals():
    cases = TOOLS["expand"](read("study.results.json"))
    require([c["id"] for c in cases] == [f"E{i:02}" for i in range(1, 19)], "cases")
    accepted = {c["id"]: decode(c) for c in cases}
    control = read("controls.json")
    originals = {c["id"]: c["results"]["candidate"]["text"] for c in cases}
    seen = [[], []]
    correct = [0, 0]
    for cid, row in control.items():
        require(row["edited"] != originals[cid], cid)
        for key, expected in (("original_votes", 1), ("edited_votes", 0)):
            require(len(row[key]) == 2, cid)
            for i, rating in enumerate(row[key]):
                seen[i].append(rating["order"])
                correct[i] += rating["accept"] == expected
    for order in seen:
        require(sorted(order) == list(range(1, 17)), "control order")
    return {"first": {arm: sum(accepted[c["id"]][arm] for c in cases[:12]) for arm in ARMS},
            "additional": {arm: sum(accepted[c["id"]][arm] for c in cases[12:]) for arm in ARMS},
            "control_decisions_correct": correct}


if __name__ == "__main__":
    print(json.dumps(totals(), indent=2))
