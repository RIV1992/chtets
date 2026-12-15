"""Recalculate the voice comparison from saved anonymous model reviews."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ("b", "c")
RUNS = "123"
MODES = tuple(a + n for a in ARMS for n in RUNS)


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("duplicate key")
    return result


def words(s):
    return sum(any(ch.isalnum() for ch in token) for token in s.split())


def validate(row):
    """Check all six submissions, individual reviews and blinded pairs."""
    runs, edits = row["runs"], row["edits"]
    if (set(runs) != set(MODES) or set(runs.values()) != set(edits)
            or len(row["facts"]) != 3 or not row["cue"] or not row["trap"]
            or words(row["example"]) > row["limit"]
            or (row["source"] == row["example"]) != row["id"].endswith("8")
            or len({e["text"] for e in edits.values()}) != len(edits)):
        raise ValueError("inconsistent task or edit")
    for e in edits.values():
        if not e["text"].strip() or len(e["meaning"]) != 2 or len(e["voice"]) != 2:
            raise ValueError("incomplete review")
        for bits, veto, usable, note in e["meaning"]:
            if (len(bits) != 3 or set(bits) - set("01") or veto not in (0, 1)
                    or usable not in (0, 1) or not isinstance(note, str)):
                raise ValueError("invalid meaning review")
        for effect, penalty, note in e["voice"]:
            if effect not in (0, 1) or penalty not in (0, 1) or not note.strip():
                raise ValueError("invalid voice review")
    expected = {tuple(sorted((runs["b" + n], runs["c" + n]))) for n in RUNS
                if runs["b" + n] != runs["c" + n]}
    actual = []
    for p in row["pairs"].values():
        actual.append(tuple(p["ids"]))
        if (p["first"] not in p["ids"] or len(p["votes"]) != 2
                or any(v not in ("A", "B", "=") or not note.strip() for v, note in p["votes"])):
            raise ValueError("invalid preference vote")
    if len(actual) != len(expected) or set(actual) != expected:
        raise ValueError("missing, duplicate or unmatched pair")


def load(folder=HERE):
    def read(name):
        return json.loads((folder / (name + ".json")).read_text(encoding="utf-8"),
                          object_pairs_hook=unique)

    expected = {l + str(i) for l in "EFR" for i in range(1, 9)}
    rows = [r for f in ("en", "fr", "ru") for r in read(f)]
    orders = read("protocol")["orders"]
    if (len(rows) != len(expected) or {r["id"] for r in rows} != expected
            or len(orders) != 3 or any(sorted(o) != sorted(expected) for o in orders)):
        raise ValueError("inconsistent tasks or order")
    seen = set()
    for r in rows:
        validate(r)
        for group in ("edits", "pairs"):
            if seen.intersection(r[group]):
                raise ValueError("duplicate anonymous identifier")
            seen.update(r[group])
    return rows


def mark(row, mode, soft=False):
    edit = row["edits"][row["runs"][mode]]
    m, v = edit["meaning"], edit["voice"]
    accept, reject = (any, all) if soft else (all, any)
    facts = [accept(g[0][i] == "1" for g in m) for i in range(3)]
    veto, usable = reject(g[1] for g in m), accept(g[2] for g in m)
    effect, penalty = accept(g[0] for g in v), reject(g[1] for g in v)
    fits = words(edit["text"]) <= row["limit"]
    safe = all(facts) and not veto and usable and fits
    voice = effect and not penalty
    return dict(facts=facts, veto=veto, usable=usable, fits=fits, effect=effect, penalty=penalty,
                safe=safe, voice=voice, passed=safe and voice, changed=edit["text"] != row["source"])


def preference(row, n):
    """Judge two saw opposite sides. Return votes in baseline/candidate coordinates."""
    ids = {row["runs"][a + n]: a for a in ARMS}
    if len(ids) == 1:
        return ["=", "="]
    p = next(p for p in row["pairs"].values() if set(p["ids"]) == set(ids))
    order = [p["first"], next(k for k in ids if k != p["first"])]
    return ["=" if v == "=" else ids[order[index if v == "A" else 1 - index]]
            for index, (v, _) in enumerate(p["votes"])]


def summarize(rows, soft=False):
    marks = {r["id"]: {m: mark(r, m, soft) for m in MODES} for r in rows}
    keys = sorted(k for k in marks if int(k[1]) <= 5)
    arms = {}
    for a in ARMS:
        successes = {k: sum(marks[k][a + n]["passed"] for n in RUNS) for k in keys}
        pool = [marks[k][a + n] for k in keys for n in RUNS]
        arms[a] = {
            "majority": [k for k in keys if successes[k] >= 2],
            "all_three": [k for k in keys if successes[k] == 3],
            "runs": [sum(marks[k][a + n]["passed"] for k in keys) for n in RUNS],
            "counts": {name: sum(p[name] for p in pool) for name in
                       ("safe", "voice", "passed", "fits", "usable", "veto", "penalty", "effect")},
            "adapt": [sum(v[a + n]["passed"] for k, v in marks.items()
                          if k.endswith(s) for n in RUNS) for s in ("6", "7")],
            "changes": [k + "/" + n for k, v in marks.items() if k.endswith("8")
                        for n in RUNS if v[a + n]["changed"]],
        }
    base, candidate = [set(arms[a]["majority"]) for a in ARMS]
    preference_counts = dict(b=0, c=0, split=0, tied=0, excluded=0)
    for row in rows:
        k = row["id"]
        if k not in keys:
            continue
        for n in RUNS:
            if not all(marks[k][a + n]["safe"] for a in ARMS):
                preference_counts["excluded"] += 1
                continue
            u, v = preference(row, n)
            outcome = "split" if u != v else ("tied" if u == "=" else u)
            preference_counts[outcome] += 1
    penalties = {flag: sorted(k + "/" + n for k, rr in marks.items() for n in RUNS
                              if rr["c" + n][flag] and not rr["b" + n][flag])
                 for flag in ("veto", "penalty")}
    return dict(arms=arms, gains=sorted(candidate - base), losses=sorted(base - candidate),
                net=len(candidate) - len(base), preferences=preference_counts, new=penalties)


def report(rows):
    strict, soft = summarize(rows), summarize(rows, True)
    b, c = [strict["arms"][a] for a in ARMS]
    gates = {
        "primary": strict["net"] >= 2,
        "replication_by_run": sum(y > x for x, y in zip(b["runs"], c["runs"])) >= 2,
        "lenient": soft["net"] > 0,
        "languages": len({k[0] for k in strict["gains"]}) >= 2,
        "meaning": c["counts"]["safe"] >= b["counts"]["safe"],
        "adaptation": all(y >= x for x, y in zip(b["adapt"], c["adapt"])),
        "no_new_penalty": not any(strict["new"].values()),
        "exact": not c["changes"],
        "preference": strict["preferences"]["c"] > strict["preferences"]["b"],
    }
    return dict(strict=strict, lenient=soft, gates=gates, replicate=all(gates.values()),
                edits=sum(len(r["edits"]) for r in rows),
                pairs=sum(len(r["pairs"]) for r in rows))


def read_record(name, folder):
    return json.loads((folder / (name + ".json")).read_text(encoding="utf-8"),
                      object_pairs_hook=unique)


def yes(votes, size):
    if len(votes) != size or any(v not in (0, 1) or not isinstance(t, str) for v, t in votes):
        raise ValueError("invalid ballot")
    return sum(v for v, _ in votes)


def brief_only(rows, folder=HERE):
    """Replace the entire meaning gate, leaving the published grades untouched."""
    reviews = read_record("brief", folder)["reviews"]
    if {u for r in rows for u in r["edits"]} != reviews.keys():
        raise ValueError("incomplete brief review")
    output = {}
    for a in ARMS:
        passed = {}
        for r in rows:
            if int(r["id"][1]) > 5:
                continue
            passed[r["id"]] = []
            for n in RUNS:
                status = mark(r, a + n)
                safe = yes(reviews[r["runs"][a + n]], 2) == 2 and status["fits"]
                passed[r["id"]].append(safe and status["voice"])
        output[a] = dict(majority=sorted(k for k, v in passed.items() if sum(v) >= 2),
                         all_three=sorted(k for k, v in passed.items() if all(v)))
    return dict(arms=output, adequate=sum(yes(v, 2) == 2 for v in reviews.values()))


def followup(folder=HERE, chat=False):
    data = read_record("spoken" if chat else "repair", folder)
    rows = data["tasks" if chat else "rows"]
    arms = "bn" if chat else "bcr"
    expected = ({f"S{i}" for i in range(1, 11)} if chat
                else {l + n for l in "UVW" for n in "123"})
    control = {"S9", "S10"} if chat else {"U3", "V3", "W3"}
    modes = {a + n for a in arms for n in "12"}
    orders = data["plan"]["orders"]
    if (len(rows) != len(expected) or {r["id"] for r in rows} != expected
            or sorted(orders[0]) != sorted(expected) or orders[1] != orders[0][::-1]):
        raise ValueError("invalid follow-up sample")
    hits = {m: set() for m in modes}
    changed, unanimous, seen = [], {m: set() for m in modes}, set()
    for r in rows:
        k = r["id"]
        edits = r["edits"]
        if (set(r["runs"]) != modes or set(r["runs"].values()) != set(edits)
                or len({e["text"] for e in edits.values()}) != len(edits)
                or seen.intersection(edits)):
            raise ValueError("inconsistent follow-up edits")
        seen.update(edits)
        for m, uid in r["runs"].items():
            e = edits[uid]
            ok = words(e["text"]) <= r["limit"]
            if chat:
                votes = yes(e["ear"], 3)
                ok = ok and yes(e["meaning"], 2) == 2 and votes >= 2
            else:
                grades = e["grades"]
                if len(grades) != 2 or any(
                    len(bits) != 3 or set(bits) - set("01") or effect not in (0, 1)
                    or veto not in (0, 1) or not isinstance(note, str)
                    for bits, effect, veto, note in grades
                ):
                    raise ValueError("invalid repair grades")
                ok = ok and all(g[:3] == ["111", 1, 0] for g in grades)
            if k in control:
                if e["text"] != r["source" if chat else "draft"]:
                    changed.append(k + "/" + m)
            elif ok:
                hits[m].add(k)
                if chat and votes == 3:
                    unanimous[m].add(k)
    output = dict(changed=sorted(changed), distinct=len(seen))
    for a in arms:
        output[a] = dict(runs=[len(hits[a + n]) for n in "12"],
                         both=sorted(hits[a + "1"] & hits[a + "2"]))
        if chat:
            output[a]["unanimous"] = sorted(unanimous[a + "1"] & unanimous[a + "2"])
    if chat:
        output["neither"] = sorted(k + "/" + n for k in expected - control for n in "12"
                                   if all(k not in hits[a + n] for a in arms))
        output["checks"] = [yes(c["ear"], 3) for c in data["checks"]]
    return output


def all_results(folder=HERE):
    rows = load(folder)
    return dict(main=report(rows), brief=brief_only(rows, folder),
                repair=followup(folder), spoken=followup(folder, chat=True))


if __name__ == "__main__":
    print(json.dumps(all_results(), ensure_ascii=False, indent=2))
