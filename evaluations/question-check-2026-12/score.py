"""Audit the recorded question experiment. No language model or network required."""

from copy import deepcopy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ("base", "prior", "questions")
MODES = ("draft",) + tuple(a + n for n in "12" for a in ARMS)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def words(s):
    return sum(any(c.isalnum() for c in piece) for piece in s.split())


def votes(rows, direct=False):
    if len(rows) != 2:
        raise ValueError("expected two reviewers")
    for grade in rows:
        if (len(grade) != (4 if direct else 3) or len(grade[0]) != 3 or set(grade[0]) - set("01")
                or grade[1] not in (0, 1) or not isinstance(grade[2], str)
                or (direct and grade[3] not in (0, 1))):
            raise ValueError("invalid review")


def load(folder=HERE):
    cases = []
    for name in ("en", "fr", "ru"):
        path = folder / (name + ".json")
        cases.extend(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique))
    expected = {f"{lang}{n}" for lang in "EFR" for n in range(1, 10)}
    if len(cases) != len(expected) or {c["id"] for c in cases} != expected:
        raise ValueError("missing or duplicate case")
    codes = set()
    for c in cases:
        key, links, messages = c["id"], c["variants"], c["messages"]
        if (c["control"] is not (key[1] in "67") or len(c["qa"]) != 3
                or len(c["source_answers"]) != 3 or any(len(q) != 2 for q in c["qa"])
                or set(links) != set(MODES) or set(links.values()) != set(messages)
                or messages[links["draft"]]["text"] != c["draft"]
                or len({m["text"] for m in messages.values()}) != len(messages)
                or codes.intersection(messages)):
            raise ValueError(f"{key}: incomplete record or duplicated message")
        codes.update(messages)
        seen = {}
        for msg in messages.values():
            if not msg["text"].strip() or len(msg["readings"]) != 2:
                raise ValueError(f"{key}: expected text and two readings")
            votes(msg["direct"], direct=True)
            for reading in msg["readings"]:
                answers = tuple(reading["answers"])
                if len(answers) != 3 or any(not a.strip() for a in answers):
                    raise ValueError(f"{key}: missing answer")
                votes(reading["reviews"])
                if seen.setdefault(answers, reading["reviews"]) != reading["reviews"]:
                    raise ValueError(f"{key}: different grades for identical triplets")
    return cases


def status(c, mode, soft=False):
    msg = c["messages"][c["variants"][mode]]
    accept, reject = (any, all) if soft else (all, any)

    def stage(reviews):
        present = [accept(g[0][i] == "1" for g in reviews) for i in range(3)]
        veto = reject(g[1] for g in reviews)
        return {"coverage": present, "veto": veto, "pass": all(present) and not veto}

    direct = stage(msg["direct"])
    readers = [stage(r["reviews"]) for r in msg["readings"]]
    fit = words(msg["text"]) <= c["limit"]
    complete = direct["pass"] and fit
    return {"direct": direct, "readers": readers, "fits": fit, "complete": complete,
            "pass": complete and all(r["pass"] for r in readers),
            "readable": accept(g[3] for g in msg["direct"]), "changed": msg["text"] != c["draft"]}


def summarize(cases, soft=False):
    trials = {c["id"]: {m: status(c, m, soft) for m in MODES}
              for c in cases if not c["control"]}
    runs = {}
    for mode in MODES:
        column = [t[mode] for t in trials.values()]
        runs[mode] = {k: sum(s[k] for s in column) for k in ("pass", "fits", "complete", "readable")}
        runs[mode]["veto"] = sum(s["direct"]["veto"] for s in column)
        runs[mode]["answers"] = sum(sum(r["coverage"]) for s in column for r in s["readers"])
    arms = {}
    for arm in ARMS:
        modes = (arm + "1", arm + "2")
        consistent = sorted(k for k, t in trials.items() if all(t[m]["pass"] for m in modes))
        direct = sorted(k for k, t in trials.items() if all(t[m]["complete"] for m in modes))
        reader_totals = [sum(all(t[m]["complete"] and t[m]["readers"][i]["pass"] for m in modes)
                             for t in trials.values()) for i in range(2)]
        edits = [c["id"] + "/" + m[-1] for c in cases if c["control"] for m in modes
                 if status(c, m, soft)["changed"]]
        new_veto = [k + "/" + n for k, t in trials.items() for n in "12"
                    if t[arm + n]["direct"]["veto"] and not t["base" + n]["direct"]["veto"]]
        arms[arm] = {"consistent": consistent, "direct_only": direct, "by_reader": reader_totals,
                     "control_edits": edits, "new_veto": new_veto,
                     "readable": sum(runs[m]["readable"] for m in modes)}
    base, prior, questions = [set(arms[a]["consistent"]) for a in ARMS]
    return {"runs": runs, "arms": arms, "net": len(questions) - len(base),
            "gains": sorted(questions - base), "losses": sorted(base - questions),
            "versus_prior": len(questions) - len(prior)}


def report(cases):
    strict, soft = summarize(cases), summarize(cases, soft=True)
    runs, arms = strict["runs"], strict["arms"]
    candidate = arms["questions"]
    gates = {
        "two_more_than_base": strict["net"] >= 2,
        "both_runs_positive": all(runs["questions" + n]["pass"] > runs["base" + n]["pass"] for n in "12"),
        "permissive_positive": soft["net"] > 0,
        "gain_beyond_english": any(k[0] in "RF" for k in strict["gains"]),
        "at_least_prior": strict["versus_prior"] >= 0,
        "no_new_veto": not candidate["new_veto"],
        "readability": candidate["readable"] >= arms["base"]["readable"],
        "controls": not candidate["control_edits"],
    }
    messages = [m for c in cases for m in c["messages"].values()]
    reviews = [g for m in messages for g in [m["direct"], *(r["reviews"] for r in m["readings"])]]
    reader_changes = 0
    for c in cases:
        for code in c["messages"]:
            mode = next(m for m, link in c["variants"].items() if code == link)
            a, b = status(c, mode)["readers"]
            reader_changes += a["pass"] != b["pass"]
    return {"strict": strict, "permissive": soft, "gates": gates, "replicate": all(gates.values()),
            "unique_messages": len(messages), "reader_pass_disagreements": reader_changes,
            "disputed_meanings": sum(x != y for p, q in reviews for x, y in zip(p[0], q[0])),
            "disputed_vetoes": sum(p[1] != q[1] for p, q in reviews)}


def with_context(cases, path=HERE / "audit.json"):
    """Apply the secondary reviews to a copy. All texts, answers and direct scores stay fixed."""
    other = deepcopy(cases)
    changes = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)["reviews"]
    for case in other:
        seen = {}
        for code, msg in case["messages"].items():
            pair = changes.pop(code)
            if len(pair) != 2:
                raise ValueError(f"{code}: incomplete audit")
            for reading, grades in zip(msg["readings"], pair):
                votes(grades)
                key = tuple(reading["answers"])
                if seen.setdefault(key, grades) != grades:
                    raise ValueError(f"{code}: inconsistent audit grades")
                reading["reviews"] = grades
    if changes:
        raise ValueError("unmatched audit messages")
    return other


def paired(cases, soft=False, comparison=False):
    """Diagnostic on nine reused tasks. Score the fresh readings separately."""
    path = HERE / ("ordinary.json" if comparison else "paired.json")
    subset = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)["cases"]
    if set(subset) != {c["id"] for c in cases if c["id"][1] in "169"}:
        raise ValueError("unexpected diagnostic IDs")
    sides = ["before", "after"] + (["ordinary"] if comparison else [])
    result = {side: [] for side in sides}
    result["changed_controls"] = []
    for c in cases:
        key = c["id"]
        if key not in subset:
            continue
        msgs = subset[key]["versions"]
        arms = {side: "both" if "both" in msgs else side for side in ("before", "after")}
        if comparison:
            arms["ordinary"] = subset[key]["ordinary"]
        if set(arms.values()) != set(msgs):
            raise ValueError(f"{key}: unmatched diagnostic messages")
        if msgs[arms["before"]]["text"] != c["messages"][c["variants"]["questions2"]]["text"]:
            raise ValueError(f"{key}: wrong starting point")
        for msg in msgs.values():
            votes(msg["direct"], direct=True)
            if len(msg["readings"]) != 2:
                raise ValueError(f"{key}: missing reading")
            for r in msg["readings"]:
                votes(r["reviews"])
                if len(r["answers"]) != 3:
                    raise ValueError(f"{key}: missing answer")
        if c["control"]:
            for side in sides:
                if msgs[arms[side]]["text"] != c["draft"]:
                    result["changed_controls"].append(key + "/" + side)
            continue
        for side in arms:
            if status(dict(c, variants=arms, messages=msgs), side, soft)["pass"]:
                result[side].append(key)
    return result


if __name__ == "__main__":
    original = load()
    print(json.dumps({"primary": report(original), "sensitivity": report(with_context(original)),
                      "diagnostic": {"strict": paired(original), "permissive": paired(original, soft=True)},
                      "second_pass": {"strict": paired(original, comparison=True),
                                      "permissive": paired(original, soft=True, comparison=True)}},
                     indent=2))
