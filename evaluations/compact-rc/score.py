"""Recount masked judgments. No model calls or keyword grading."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parent
STORAGE = runpy.run_path(str(ROOT.parents[1] / "scripts/results.py"))


def read(name):
    return json.loads((ROOT / name).read_bytes(), object_pairs_hook=STORAGE["unique_object"])


def check(valid, error):
    if not valid:
        raise ValueError(error)


def length(text):
    return sum(any(c.isalnum() for c in part) for part in text.split())


def direct(row, case):
    check(len(row["direct"]) == 2, "editor panel")
    decisions = []
    for failed, extra, reason in row["direct"]:
        check(set(failed) <= case["checks"].keys(), "unknown criterion")
        check(not failed or reason, "missing reason")
        decisions.append(bool(failed or extra))
    if length(row["text"]) > case["limit"]:
        return "over"
    if decisions[0] != decisions[1]:
        return "split"
    return "failed" if decisions[0] else "pass"


def reception(votes):
    (a, _), (b, _) = votes
    check({a, b} <= {"correct", "partial", "wrong"}, "reader grade")
    return a if a == b else "split"


def voice(pair, votes, totals):
    check(len(votes) == 2 and {o["side"] for o in pair.values()} == {"L", "R"}, "pair")
    left = next(k for k in pair if pair[k]["side"] == "L")
    sides = [left, next(k for k in pair if k != left)]
    choices = []
    flagged = Counter()
    for vote, reason, l_quote, r_quote in votes:
        check(vote in {"L", "R", "tie"} and reason, "voice vote")
        choices.append("tie" if vote == "tie" else sides["LR".index(vote)])
        for k, fragment in zip(sides, [l_quote, r_quote]):
            check(fragment in pair[k]["text"], "unmatched excerpt")
            flagged[k] += bool(fragment)
        sides.reverse()
    for k in pair:
        totals[k]["flagged_by_both"] += flagged[k] == 2
    return choices[0] if choices[0] == choices[1] else "split"


def compare(plan, cases, records, arms="BC"):
    followup = arms == "CD"
    groups = {}
    ids, pair_ids, answer_ids = set(), set(), set()
    readers, writers = defaultdict(list), defaultdict(list)
    families = {tid[:-1] for tid in cases}
    check(records.keys() == cases.keys(), "task coverage")
    for tid, record in records.items():
        name = "museum" if tid.startswith("RF") else "fresh"
        if followup and tid[:-1] not in {"H", "RF"}:
            name = "reused"
        group = groups.setdefault(name, {k: Counter() for k in (*arms, "voice")})
        rows = record["results"]
        check(rows.keys() == {a + n for a in arms for n in "12"}, "missing run")
        check({r["pair"] for r in rows.values()} == record["voice"].keys(), "missing pair")
        for slot, out in rows.items():
            arm = slot[0]
            a, order = plan["sessions"][out["writer"]]
            check(a == arm and order.index(tid) + 1 == out["position"], "assignment")
            check("SKILL.md" in out["reads"] and out["reply"].strip()
                  and out["text"].strip() and (followup or out["free"].strip()), "evidence")
            ids.add(out["direct_id"])
            answer_ids.add(out["reading_id"])
            readers[out["reader"]].append((tid[:-1], arm))
            writers[out["writer"]].append(tid)
            group[arm][direct(out, cases[tid])] += 1
            group[arm]["reader_" + reception(out["recovery"])] += 1
        for n in "12":
            pair = {a: rows[a + n] for a in arms}
            first, second = pair.values()
            pid = first["pair"]
            check(pid == second["pair"] and pid not in pair_ids, "unmatched pair")
            check(first["position"] == second["position"], "position")
            pair_ids.add(pid)
            group["voice"][voice(pair, record["voice"][pid], group)] += 1
    check(len(ids) == len(answer_ids) == 4 * len(cases) and len(readers) == 8, "coverage")
    for session, (_, order) in plan["sessions"].items():
        check(sorted(writers[session]) == sorted(order), "writer coverage")
    for tasks in readers.values():
        check({f for f, _ in tasks} == families and len(tasks) == len(families)
              and 2 <= sum(a == arms[0] for _, a in tasks) <= len(tasks) - 2, "reader assignment")
    return groups


def diagnostics(cases, records, data):
    notes = data["isolated"]["notes"]
    check(notes.keys() == {"B0", "B1", "C0", "C1"}, "isolated runs")
    repeats = {a: Counter(direct(notes[a + i], cases["RF" + i]) for i in "01") for a in "BC"}
    study = data["wording"]
    counts = {}
    seen = defaultdict(dict)
    for tid, (slot, changes) in study["edits"].items():
        text = records[tid]["results"][slot]["text"]
        for before, after in changes:
            check(before != after and text.count(before) == 1, "invalid substitution")
            text = text.replace(before, after)
        check(0 < length(text) <= cases[tid]["limit"], "edit length")
        counts[tid] = {k: Counter() for k in ("intact", "edit")}
    for row in study["readings"].values():
        tid, arm = row["case"], row["arm"]
        views = seen[row["reader"]]
        check(tid not in views and row["response"].strip(), "repeated or blank answer")
        views[tid] = arm
        counts[tid][arm][reception(row["ratings"])] += 1
    check(len(seen) == 8 and all(sorted(v.values()) == ["edit"] * 2 + ["intact"] * 2
                                 for v in seen.values()), "probe readers")
    check(all(sum(c.values()) == 4 for g in counts.values() for c in g.values()), "probe arms")
    check(data["manual"].keys() == {"compact", "extended"}, "manual formats")
    for sample in data["manual"].values():
        check(sample.keys() == {"RF0", "RU2", "EN2"}, "manual sample")
        check(all(0 < length(t) <= cases[k]["limit"] for k, t in sample.items()), "manual cap")
    return {"isolated": repeats, "wording": counts}


def recheck(record, case):
    """Report one late writer correction without introducing a second run."""
    late = record["late"]
    before = record["results"][late["slot"]]
    check(before["text"] != late["text"] and length(late["text"]) <= case["limit"],
          "late revision")
    pair = {"C": {**before, "text": late["text"]}, "D": record["results"]["D2"]}
    check(pair["C"]["pair"] == pair["D"]["pair"], "late pair")
    return {"direct": direct(late, case), "reception": reception(late["recovery"]),
            "voice": voice(pair, late["voice"], defaultdict(Counter))}


def load(name):
    return {r["id"]: r for r in STORAGE["expand"](read(name + ".results.json"))}


def replay():
    plan = read("plan.json")
    cases = {c["id"]: c for c in plan["fresh"]}
    cases.update({k: plan["museum"] for k in ("RF0", "RF1")})
    records = load("study")
    again = read("followup.json")
    extended = {**cases, **{c["id"]: c for c in again["fresh"]}}
    second = load("followup")
    return {"first": compare(plan, cases, records),
            **diagnostics(cases, records, read("diagnostics.json")),
            "followup": compare(again, extended, second, "CD"),
            "late_revision": recheck(second["RF1"], plan["museum"])}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
