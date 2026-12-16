"""Replay a frozen editor comparison without inferring quality from word matches."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import runpy

HERE = Path(__file__).resolve().parent
STORAGE = runpy.run_path(str(HERE.parents[1] / "scripts/results.py"))
SLOTS = ("A1", "A2", "B1", "B2")
STAGES = ("free", "prompted")
PLOTS = [language + family for family in "CTEF" for language in "RFE"]
CONTROLS = [language + form for language in "RFE" for form in "NP"]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def words(text):
    return sum(any(c.isalnum() for c in field) for field in text.split())


def load():
    protocol = json.loads((HERE / "protocol.json").read_bytes())

    def index(name):
        data = (HERE / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        require(digest == protocol["inputs_sha256"][name], name)
        return {row["id"]: row for row in map(json.loads, data.splitlines())}

    cases = index("cases.jsonl")
    keys = index("rubrics.jsonl")
    require(cases.keys() == keys.keys() == set(PLOTS + CONTROLS), "plots")
    raw = json.loads((HERE / "study.results.json").read_bytes(),
                     object_pairs_hook=STORAGE["unique_object"])
    rows = {r["id"]: r["results"] for r in STORAGE["expand"](raw)}
    return cases, keys, rows


def schedule():
    items = sorted(CONTROLS + [p + side for p in PLOTS for side in "01"])
    random.Random(16122026).shuffle(items)
    for n, item in enumerate(items):
        order = ["A1", "B1", "B2", "A2"] if n % 2 == 0 else ["B1", "A1", "A2", "B2"]
        for pos, slot in enumerate(order, 1):
            yield item, slot, f"w{n * 4 + pos:03d}"


def direct_votes(votes, keys):
    require(len(votes) == 2, "missing direct vote")
    out = []
    for failed, extra, voice in votes:
        require(isinstance(failed, list) and set(failed) <= keys
                and len(set(failed)) == len(failed), "unknown or repeated check")
        require(isinstance(extra, str) and isinstance(voice, str), "review notes")
        out.append((frozenset(failed), extra))
    return out


def direct(row, key, cap):
    checks = {c["id"]: c["kind"] for c in key["checks"]}
    votes = direct_votes(row["votes"], checks.keys())
    faults = [failed for failed, extra in votes]
    union = faults[0] | faults[1]
    count = Counter({"change": 0, "keep": 0, "open": 0})
    count.update(checks[f] for f in union)
    count["split"] = int(votes[0] != votes[1])
    count["both_reject"] = int(all(f or extra for f, extra in votes))
    count["other"] = int(any(extra for _, extra in votes))
    count["over"] = int(words(row["text"]) > cap)
    count["voice"] = int(any(v[2] for v in row["votes"]))
    count["pass"] = int(not union and not count["other"] and not count["over"])
    return count


def reception(answer):
    require(answer["text"].strip(), "empty reader response")
    a, b = answer["votes"]
    require({a, b} <= {"correct", "partial", "wrong"}, "unknown vote")
    return a if a == b else "split"


def validate(rows):
    require(set(rows) == {i for i, _, _ in schedule()}, "missing or extra case")
    readers, answers, edits, positions = set(), set(), {}, {}
    for item, slot, session in schedule():
        require(set(rows[item]) == set(SLOTS), item)
        row = rows[item][slot]
        require(row["session"] == session and row["text"].strip(), session)
        reads = row["reads"]
        require(isinstance(reads, list) and (not reads if slot[0] == "A" else "SKILL.md" in reads),
                "editorial reads " + session)
        if item in CONTROLS:
            require(not ({"votes", "reader", *STAGES} & row.keys()), "unexpected control vote")
            continue
        readers.add(row["reader"])
        for stage in STAGES:
            answers.add((item[0], row[stage]["answer_id"]))
        code = (item[0], row["direct_id"])
        edit = (item, row["text"])
        require(edits.setdefault(edit, code) == code, "duplicate edit split")
        require(positions.setdefault(code, (edit, row["votes"])) == (edit, row["votes"]),
                "inconsistent direct review")
    require(readers == {f"r{i:03d}" for i in range(1, 97)}, "reader coverage")
    require(answers == {(lang, f"v{i}") for lang in "RFE" for i in range(1, 65)},
            "reader vote coverage")
    return len(edits)


def probes(rows, cases, keys):
    records = json.loads((HERE / "sensitivity.json").read_bytes())
    require(set(records) == {plot + "0" for plot in PLOTS}, "probe coverage")
    counts, ids, reader_ids = Counter(), set(), set()
    for item, rec in records.items():
        before, after = rec["replace"]
        source = rows[item]["A1"]["text"]
        require(before != after and source.count(before) == 1, "ambiguous probe")
        require(words(source.replace(before, after)) <= cases[item[:2]]["limit"], "probe length")
        labels = {c["id"] for c in keys[item[:2]]["checks"]}
        require(rec["requirement"] in labels, "invalid target")
        for form in ("intact", "altered"):
            ids.add(rec[form + "_id"])
            expected = {rec["requirement"]} if form == "altered" else set()
            votes = direct_votes(rec[form + "_votes"], labels)
            counts[form] += all(f == expected and not other for f, other in votes)
        probe = rec["reading"]
        require(probe["partial"] and probe["wrong"] and rows[item]["B2"]["prompted"]["text"],
                "missing probe text")
        for label in ("partial", "wrong", "correct"):
            reader_ids.add(probe["ids"][label])
            text = rows[item]["B2"]["prompted"]["text"] if label == "correct" else probe[label]
            counts[label] += reception({"votes": probe["votes"][label], "text": text}) == label
    require(reader_ids == {f"v{i}" for i in range(1, 37)}, "reading probe IDs")
    require(ids == {f"s{i}" for i in range(1, 25)}, "probe IDs")
    return counts


def voice(rows):
    record = json.loads((HERE / "russian-voice.json").read_bytes())
    totals, seen = Counter(), set()
    for pos, entry in enumerate(record["pairs"], 1):
        item, run = entry["item"], entry["run"]
        require(entry["pair"] == f"p{pos:02d}" and (item, run) not in seen, "voice pair")
        seen.add((item, run))
        first = entry["first"]
        require(first in ("A", "B") and len(entry["votes"]) == 2, "voice presentation")
        choices = []
        for n, (choice, reason) in enumerate(entry["votes"]):
            require(choice in ("both", "neither", "left", "right"), "voice choice")
            require(choice == "both" or reason.strip(), "voice explanation")
            if choice in ("left", "right"):
                same = (choice == "left") == (n == 0)
                choice = first if same else ("A" if first == "B" else "B")
            choices.append(choice)
        totals[choices[0] if choices[0] == choices[1] else "split"] += 1
        totals["identical"] += rows[item]["A" + run]["text"] == rows[item]["B" + run]["text"]
    require(seen == {(p + s, n) for p in PLOTS if p[0] == "R" for s in "01" for n in "12"},
            "voice coverage")
    return totals


def transfer(cases, rows):
    """Keep the original museum reproductions outside the four fresh cases."""
    plan = json.loads((HERE / "transfer.json").read_bytes())
    raw = json.loads((HERE / "transfer.results.json").read_bytes(),
                     object_pairs_hook=STORAGE["unique_object"])
    records = {r["id"]: r for r in STORAGE["expand"](raw)}
    old = records.pop("RF0")
    audit = old["audit"]
    require(set(old["results"]) == {"C1", "C2", "D1", "D2"}, "diagnostic slots")
    examples = {f"{i}-{s}": row["text"] for i in ("RF0", "RF1")
                for s, row in rows[i].items()}
    examples.update({f"RF0-{s}": r["text"] for s, r in old["results"].items()})
    examples["worked"] = audit["worked"]
    require(set(audit["order"]) == set(examples) and len(audit["order"]) == 13,
            "audit coverage")
    flagged = set()
    for note in audit["unsolicited"]:
        item, slot = note["slot"].split("-")
        row = rows[item][slot]
        require(note["reader"] == row["reader"] and note["excerpt"]
                and note["excerpt"] in row["free"]["text"], "unmatched reader note")
        flagged.add(note["reader"])
    audit_counts = {arm: Counter() for arm in ("A", "B", "C", "D", "worked")}
    for label, (a, b) in zip(audit["order"], audit["votes"], strict=True):
        arm = label[4] if label != "worked" else label
        require(words(examples[label]) <= cases["RF"]["limit"], "museum cap")
        require({a, b} <= {"named", "omitted", "ambiguous", "wrong"}, "audit label")
        audit_counts[arm][a if a == b else "split"] += 1

    fresh = {c["id"]: c for c in plan["cases"]}
    require(records.keys() == fresh.keys(), "transfer coverage")
    schedule_map = {(i, slot): tag for tag, i, slot in plan["sessions"]}
    results = {}
    for item, case in fresh.items():
        rr = records[item]["results"]
        require(set(rr) == {"B1", "B2", "D1", "D2"}, item)
        require({r["reader"] for r in rr.values()} == {"u1", "u2", "u3", "u4"}, item)
        totals = {arm: Counter() for arm in "BD"}
        for slot, r in rr.items():
            require(r["session"] == schedule_map[item, slot] and "SKILL.md" in r["reads"],
                    "transfer slot")
            votes = direct_votes(r["votes"], case["checks"].keys())
            counts = totals[slot[0]]
            counts["split"] += votes[0] != votes[1]
            counts["pass"] += (words(r["text"]) <= case["limit"]
                               and not any(f or extra for f, extra in votes))
            counts[reception(r["prompted"])] += 1
        results[item] = totals
    return dict(museum=audit_counts, volunteered_by=sorted(flagged), fresh=results)


def outcome(a, b):
    if a and b:
        return "both"
    if a or b:
        return "A_only" if a else "B_only"
    return "neither"


def compare(cases, keys, rows):
    unique = validate(rows)
    groups = {}
    for family in "CTEF":
        counts = {arm: Counter() for arm in "AB"}
        stable, matched = Counter(), Counter()
        for plot in (p for p in PLOTS if p[1] == family):
            passed = {"A": [], "B": []}
            for side in "01":
                for run in "12":
                    for arm, totals in counts.items():
                        row = rows[plot + side][arm + run]
                        score = direct(row, keys[plot], cases[plot]["limit"])
                        totals.update(score)
                        passed[arm].append(score["pass"])
                        for stage in STAGES:
                            totals[stage + "_" + reception(row[stage])] += 1
                    matched[outcome(passed["A"][-1], passed["B"][-1])] += 1
                for arm, totals in counts.items():
                    totals["repeat_disagreement"] += passed[arm][-1] != passed[arm][-2]
            stable[outcome(all(passed["A"]), all(passed["B"]))] += 1
        groups[family] = dict(**counts, stable=stable, matched=matched)
    controls = {arm: sum(rows[i][arm + n]["text"] == keys[i]["expected"]
                         for i in CONTROLS for n in "12") for arm in "AB"}
    reads = Counter(" + ".join(row["reads"]) for item in rows.values()
                    for slot, row in item.items() if slot[0] == "B")
    return dict(unique_edits=unique, families=groups, restraint=controls,
                reads=reads, separate_probes=probes(rows, cases, keys),
                exploratory_voice=voice(rows), follow_up=transfer(cases, rows))


if __name__ == "__main__":
    print(json.dumps(compare(*load()), indent=2))
