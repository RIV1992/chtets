"""Recount source and recipient votes without grading prose by keywords."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
STORAGE = runpy.run_path(str(PROJECT / "scripts/results.py"))


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=STORAGE["unique_object"])


def require(ok, label):
    if not ok:
        raise ValueError(label)


def converge(a, b):
    return a if a == b else "split"


def grade(row, case):
    links, verdicts = [], []
    for link, failed, other, reason in row["direct"]:
        require(link in {"clear", "missing", "false"}, "unknown link grade")
        require(isinstance(failed, list) and set(failed) <= case["checks"].keys(), "rubric")
        ok = link == "clear" and not failed and not other
        require(ok or reason.strip(), "missing rationale")
        links.append(link)
        verdicts.append("pass" if ok else "fail")
    require(len(links) == 2, "source panel")
    words = sum(any(c.isalnum() for c in part) for part in row["text"].split())
    require(words and row["answer"].strip() and "SKILL.md" in row["reads"], "evidence")
    (a, _), (b, _) = row["recovery"]
    require({a, b} <= {"correct", "partial", "wrong"}, "reader grade")
    return (converge(*links), converge(*verdicts) if words <= case["limit"] else "over",
            converge(a, b))


def preference(r, x, votes, arms):
    require({r["side"], x["side"]} == {"L", "R"} and len(votes) == 2, "pair")
    choices = []
    for (choice, reason), left in zip(votes, (r["side"], x["side"])):
        require(choice in {"L", "R", "tie"} and reason.strip(), "voice vote")
        choices.append("tie" if choice == "tie" else arms[0] if choice == left else arms[1])
    return converge(*choices)


def inputs(plan, followup=None):
    source = PROJECT / plan["previous_plan"]
    require(sha256(source.read_bytes()).hexdigest() == plan["previous_sha256"], "control source")
    prev = read(source)
    controls = {c["id"]: c for c in prev["fresh"] if c["id"] in plan["anchors"]}
    controls.update({i: prev["museum"] for i in ("RF0", "RF1")})
    for spec in (plan, followup):
        if spec:
            controls.update({c["id"] + k: c for c in spec["families"] for k in c["variants"]})
    return controls


def recount(plan, records, followup=None):
    cases = inputs(plan, followup)
    spec = followup or plan
    arms = "XY" if followup else "RX"
    fresh = {c["id"] + k for c in spec["families"] for k in c["variants"]}
    order_by_id = defaultdict(list)
    for writer, (arm, order) in spec["sessions"].items():
        for tid in order:
            order_by_id[tid, arm].append(writer)
    require(records.keys() == {t for t, _ in order_by_id}, "task coverage")
    groups = {g: {a: Counter() for a in (*arms, "voice")}
              for g in ("supported", "unstated", "control")}
    writers, readers = defaultdict(list), defaultdict(list)
    editors, paired, answers = set(), set(), set()
    good = Counter()
    for tid, rec in records.items():
        name = "control" if tid not in fresh else "unstated" if tid.endswith("U") else "supported"
        totals = groups[name]
        rows = rec["results"]
        runs = [str(n + 1) for n in range(len(order_by_id[tid, arms[0]]))]
        require(rows.keys() == {a + n for a in arms for n in runs}, "run coverage")
        require(set(rec["voice"]) == {row["pair"] for row in rows.values()}, "voice coverage")
        for slot, out in rows.items():
            arm, order = spec["sessions"][out["writer"]]
            require(arm == slot[0] and order.index(tid) + 1 == out["position"], "assignment")
            require(out["writer"] == order_by_id[tid, arm][int(slot[1:]) - 1], "repetition")
            writers[out["writer"]].append(tid)
            readers[out["reader"]].append((tid if tid in ("RU1", "RU2", "FR1") else tid[:2], arm))
            editors.add(out["editor"])
            answers.add(out["recipient"])
            link, direct, answer = grade(out, cases[tid])
            totals[arm]["link_" + link] += 1
            totals[arm]["direct_" + direct] += 1
            totals[arm]["reader_" + answer] += 1
            if name != "control" and direct == "pass" and answer == "correct":
                good[tid[:2], slot] += 1
        for n in runs:
            r, x = (rows[a + n] for a in arms)
            key = r["pair"]
            require(key == x["pair"] and key not in paired, "pair assignment")
            require(spec["sessions"][r["writer"]][1] == spec["sessions"][x["writer"]][1],
                    "batch order")
            paired.add(key)
            totals["voice"][preference(r, x, rec["voice"][key], arms)] += 1
    batch = 6 if followup else 5
    require(len(editors) == len(answers) == batch * len(readers)
            and len(readers) == len(spec["sessions"]), "panel coverage")
    for session, (_, order) in spec["sessions"].items():
        require(sorted(writers[session]) == sorted(order), "writer coverage")
    for seen in readers.values():
        require(len(seen) == len({t for t, _ in seen}) == batch and
                batch // 2 <= sum(a == arms[0] for _, a in seen) <= 3, "reader coverage")
    size = 2 if followup else 3
    groups["complete_sets"] = {a: sum(count == size for (_, slot), count in good.items()
                                     if slot[0] == a) for a in arms}
    return groups


def load(stem):
    raw = STORAGE["expand"](read(HERE / (stem + ".results.json")))
    return {r["id"]: r for r in raw}


def audit(plan, records, sources):
    """Keep the editor's decision separate from the fidelity of the returned text."""
    tasks = {}
    for family in plan["fresh"]:
        for variant in family["pivots"]:
            tasks[family["id"] + variant] = (
                family["draft"], family["limit"], "keep" if variant == "yes" else "repair")
    original = inputs(read(HERE / "plan.json"), read(HERE / "confirmation.json"))
    for tid, (stem, slot, decision, _) in plan["reused"].items():
        tasks[tid] = (sources[stem][tid]["results"][slot]["text"], original[tid]["limit"], decision)
    require(records.keys() == tasks.keys(), "review tasks")
    groups = {k: {arm: Counter() for arm in "AB"} for k in ("fresh", "reused")}
    assigned, masked = defaultdict(list), set()
    for tid, (draft, limit, expected) in tasks.items():
        rows = records[tid]["results"]
        require(rows.keys() == {"A1", "A2", "B1", "B2"}, "review coverage")
        family = groups["reused" if tid in plan["reused"] else "fresh"]
        for slot, out in rows.items():
            arm, order = plan["sessions"][out["session"]]
            assigned[out["session"]].append(tid)
            require(slot[0] == arm and tid in order and out["mask"] not in masked, "review id")
            masked.add(out["mask"])
            choice = out["decision"]
            require(choice in {"keep", "repair"} and out["text"].strip(), "review decision")
            require((choice == "keep") == (out["text"] == draft), "decision and text differ")
            (a, _), (b, _) = out["votes"]
            require(type(a) is bool and type(b) is bool, "review votes")
            counts = family[arm]
            counts["decision_ok" if choice == expected else "decision_miss"] += 1
            counts["extra_edit"] += expected == "keep" and choice == "repair"
            words = sum(any(c.isalnum() for c in part) for part in out["text"].split())
            quality = "sound" if a and b else "split" if a != b else "defect"
            counts[quality if words <= limit else "over"] += 1
    for session, (_, order) in plan["sessions"].items():
        require(sorted(assigned[session]) == sorted(order), "review assignments")
    return groups


def replay():
    plan = read(HERE / "plan.json")
    sources = {n: load(n) for n in ("study", "confirmation")}
    return {"first": recount(plan, sources["study"]),
            "confirmation": recount(plan, sources["confirmation"], read(HERE / "confirmation.json")),
            "review": audit(read(HERE / "review.json"), load("review"), sources)}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
