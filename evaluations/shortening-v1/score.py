"""Replay saved human-readable evidence. No model calls or keyword scoring."""

from collections import Counter
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
STORAGE = runpy.run_path(str(HERE.parents[1] / "scripts/results.py"))
SLOTS = {"S1", "S2", "X1", "X2"}
STAGES = ("free", "prompted")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(name):
    return json.loads((HERE / name).read_bytes(), object_pairs_hook=STORAGE["unique_object"])


def load(plan, archive):
    records = STORAGE["expand"](read(archive))
    return read(plan), {r["id"]: r["results"] for r in records}


def words(text):
    return sum(any(c.isalnum() for c in w) for w in text.split())


def direct(row, case):
    require(len(row["direct"]) == 2, "missing editor vote")
    votes = []
    for failed, extra, reason, style in row["direct"]:
        require(isinstance(failed, list) and set(failed) <= case["required"].keys(),
                "invalid requirement")
        require(all(isinstance(x, str) for x in (extra, reason, style)), "invalid note")
        votes.append((frozenset(failed), extra))
    if words(row["text"]) > case["limit"]:
        return "over"
    if votes[0] != votes[1]:
        return "split"
    return "failed" if any(votes[0]) else "pass"


def reading(record):
    require(record["text"].strip() and len(record["votes"]) == 2, "missing response")
    (a, note_a), (b, note_b) = record["votes"]
    require({a, b} <= {"correct", "partial", "wrong"}, "unknown rating")
    require(note_a in record["text"] and note_b in record["text"], "unmatched excerpt")
    return (a if a == b else "split"), bool(note_a or note_b)


def compare(plan, rows):
    fresh = {c["id"]: c for c in plan["fresh"]}
    expected = {"RF0", "RF1"} | fresh.keys()
    require(set(rows) == expected and len(fresh) == 6, "missing plot")
    readers = {f"rr{i}": {} for i in range(1, 9)}
    answers, edits, authors = set(), set(), set()
    groups = {name: {s: Counter() for s in "SX"} for name in ("museum", "required", "boundary")}
    for item, attempts in rows.items():
        case = fresh.get(item, plan["museum"])
        group = "museum" if item not in fresh else "required" if item.endswith("1") else "boundary"
        require(attempts.keys() == SLOTS, "run coverage")
        for arm in "SX":
            counts = groups[group][arm]
            stable = True
            for n in "12":
                slot = arm + n
                row = attempts[slot]
                require(row["text"].strip() and "SKILL.md" in row["reads"], "writer evidence")
                authors.add(row["session"])
                if item in fresh:
                    require(row["session"] == plan["sessions"][item][slot], "assignment")
                edits.add(row["review_id"])
                state = direct(row, case)
                counts[state] += 1
                stable &= state == "pass"
                reader = readers[row["reader"]]
                require(row["position"] not in reader, "repeated reading slot")
                reader[row["position"]] = item
                for stage in STAGES:
                    rec = row[stage]
                    answers.add(rec["id"])
                    vote, concern = reading(rec)
                    counts[stage + "_" + vote] += 1
                    counts[stage + "_notes"] += concern
            counts["stable_orders" if group == "museum" else "stable_plots"] += stable
    require(len(authors) == len(edits) == 32 and len(answers) == 64, "reused ID")
    for reader in readers.values():
        require(reader.keys() == {1, 2, 3, 4}
                and {i[:2] for i in reader.values()} == {"RU", "FR", "EN", "RF"},
                "reading assignments")
    return groups


def screen(plan, rows):
    """Reuse the confirmation's eight museum edits with separate screening votes."""
    result = {arm: Counter() for arm in "SXY"}
    case = plan["museum"]
    requirements = {**case["required"], "usable": {}}
    ids = set()
    require(set(rows["screen"]) == {f"Y{i}" for i in range(1, 5)}, "screen runs")
    for item in ("RF0", "RF1", "screen"):
        for slot, row in rows[item].items():
            ids.add(row["screen_id"])
            state = direct({**row, "direct": row["screen_votes"]},
                           {**case, "required": requirements})
            result[slot[0]][state] += 1
    require(ids == {f"M{n}" for n in range(1, 13)}, "screen coverage")
    return result


def probe(record, rows):
    """Report a separate reading probe, with no reassignment of the original votes."""
    text = rows["RF0"]["X2"]["text"]
    before, after = record["before"], record["after"]
    require(before != after and text.count(before) == 1, "probe edit")
    require(words(text) == words(text.replace(before, after)) == 70, "probe cap")
    require(Counter(record["order"]) == {"intact": 4, "variant": 4}, "probe arms")
    totals = {arm: Counter() for arm in record["order"]}
    first, second = record["votes"]
    for n, arm in enumerate(record["order"], 1):
        key = str(n)
        answer = record["responses"][key]
        a, b = first[key], second[key]
        require(answer.strip() and a[2] in answer and b[2] in answer, "probe evidence")
        require(all(type(flag) is bool for flag in a[:2] + b[:2]), "probe vote")
        totals[arm]["both_items"] += a[0] and b[0]
        totals[arm]["permission_concern"] += a[1] or b[1]
        totals[arm]["split"] += a[:2] != b[:2]
    return totals


def replay():
    pilot, first = load("plan.json", "study.results.json")
    plan, second = load("confirmation.json", "confirmation.results.json")
    check = screen(plan, second)
    record = read("confirmation.results.json")["cases"]["RF0"]
    smoke = record["packaging_smoke"]
    require(smoke.keys() == {"native", "compact", "extended"}, "packaging formats")
    require(all(0 < words(text) <= plan["museum"]["limit"] for text in smoke.values()),
            "packaging word limit")
    return {
        "first": compare(pilot, first),
        "development": check,
        "separate_probe": probe(record["probe"], second),
        "confirmation": compare(plan, {k: v for k, v in second.items() if k != "screen"}),
    }


if __name__ == "__main__":
    print(json.dumps(replay(), ensure_ascii=False, indent=2))
