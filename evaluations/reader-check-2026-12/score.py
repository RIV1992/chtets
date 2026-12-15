"""Recompute the December trial from stored judgments, without model calls."""

from copy import deepcopy
import json
from pathlib import Path

MODES = ("draft", "base1", "test1", "base2", "test2")
HERE = Path(__file__).resolve().parent


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def load(path=HERE / "cases.json", *, followup=False):
    rows = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    languages, last = ("UVW", 4) if followup else ("EFR", 5)
    expected = {f"{lang}{n}" for lang in languages for n in range(1, last + 1)}
    if len(rows) != len(expected) or {r["id"] for r in rows} != expected:
        raise ValueError("missing or duplicate case")
    codes = set()
    for row in rows:
        key, outputs = row["id"], row["results"]
        if (row["control"] is not key.endswith("4") or len(row["checks"]) != 4
                or set(outputs) != set(MODES) or outputs["draft"]["text"] != row["draft"]):
            raise ValueError(f"{key}: incomplete case")
        seen = {}
        for msg in outputs.values():
            if not msg["text"].strip() or not msg["handover"].strip():
                raise ValueError(f"{key}: missing text")
            if seen.setdefault(msg["text"], msg) != msg:
                raise ValueError(f"{key}: inconsistent treatment of identical messages")
            for stage in ("direct", "read"):
                if len(msg[stage]) != 2:
                    raise ValueError(f"{key}: expected two reviews per stage")
                for grade in msg[stage]:
                    if (len(grade) != (4 if stage == "direct" else 3)
                            or len(grade[0]) != 4 or set(grade[0]) - set("01")
                            or grade[1] not in (0, 1) or not isinstance(grade[2], str)
                            or (stage == "direct" and grade[3] not in (0, 1))):
                        raise ValueError(f"{key}: invalid grade")
        for v in seen.values():
            if v["code"] in codes:
                raise ValueError(f"{key}: reused message ID")
            codes.add(v["code"])
    return rows


def status(row, mode, soft=False):
    positive, reject = (any, all) if soft else (all, any)
    msg = row["results"][mode]
    words = sum(any(c.isalnum() for c in w) for w in msg["text"].split())
    result = {"words": words, "fits": words <= row["limit"],
              "readable": positive(g[3] for g in msg["direct"])}
    for stage in ("direct", "read"):
        a, b = msg[stage]
        bits = [positive((x == "1", y == "1")) for x, y in zip(a[0], b[0])]
        veto = reject((a[1], b[1]))
        result[stage] = all(bits) and not veto
        result[stage + "_bits"] = bits
        result[stage + "_veto"] = veto
        result[stage + "_veto_disputes"] = a[1] != b[1]
        result[stage + "_disputes"] = sum(x != y for x, y in zip(a[0], b[0]))
    result["direct"] &= result["fits"]
    result["pass"] = result["direct"] and result["read"]
    return result


def summarize(rows, soft=False):
    trials = {r["id"]: {m: status(r, m, soft) for m in MODES}
              for r in rows if not r["control"]}
    fields = ("direct", "read", "pass", "readable", "fits", "direct_veto", "read_veto",
              "direct_disputes", "read_disputes", "direct_veto_disputes", "read_veto_disputes")
    totals = {m: {f: sum(t[m][f] for t in trials.values()) for f in fields} for m in MODES}
    consistent = {}
    changed = {}
    for arm in ("base", "test"):
        consistent[arm] = sorted(k for k, t in trials.items()
                                 if all(t[arm + n]["pass"] for n in "12"))
        changed[arm] = [r["id"] + "/" + n for r in rows if r["control"] for n in "12"
                        if r["results"][arm + n]["text"] != r["draft"]]
    new_veto = [k + "/" + n for k, t in trials.items() for n in "12"
                if t["test" + n]["direct_veto"] and not t["base" + n]["direct_veto"]]
    base, test = map(set, (consistent["base"], consistent["test"]))
    return {"runs": totals, "consistent": consistent, "net": len(test) - len(base),
            "gains": sorted(test - base), "losses": sorted(base - test),
            "changed_controls": changed, "new_message_veto": new_veto}


def report(rows, *, followup=False):
    strict, soft = summarize(rows), summarize(rows, soft=True)
    runs = strict["runs"]
    gates = {
        "at_least_two_more_cases": strict["net"] >= 2,
        "both_runs_positive": all(runs["test" + n]["pass"] > runs["base" + n]["pass"] for n in "12"),
        "permissive_positive": soft["net"] > 0,
        "no_new_message_veto": not strict["new_message_veto"],
        "no_readability_loss": sum(runs["test" + n]["readable"] - runs["base" + n]["readable"]
                                   for n in "12") >= 0,
        "controls_unchanged": not strict["changed_controls"]["test"],
    }
    if followup:
        gates["gain_beyond_english"] = any(k[0] in "UV" for k in strict["gains"])
    return {"unique_messages": len({v["code"] for r in rows for v in r["results"].values()}),
            "strict": strict, "permissive": soft, "gates": gates, "advance": all(gates.values())}


def with_new_readers(first, second, path=HERE / "reread.json"):
    """Swap only the handovers of challenge edits. Preserve both original series."""
    replacements = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)["messages"]
    copies = deepcopy((first, second))
    seen = set()
    for rows in copies:
        for row in rows:
            if row["control"]:
                continue
            for mode in MODES[1:]:
                msg = row["results"][mode]
                code = msg["code"]
                entry = replacements[code]
                if (set(entry) != {"read", "handover"} or not entry["handover"].strip()
                        or len(entry["read"]) != 2 or any(len(g) != 3 or len(g[0]) != 4
                        or set(g[0]) - set("01") or g[1] not in (0, 1) for g in entry["read"])):
                    raise ValueError(f"{code}: invalid second reading")
                msg.update(entry)
                seen.add(code)
    if seen != set(replacements):
        raise ValueError("unmatched handover")
    return copies


if __name__ == "__main__":
    first = load()
    second = load(HERE / "followup.json", followup=True)
    again_a, again_b = with_new_readers(first, second)
    print(json.dumps({"first": report(first), "followup": report(second, followup=True),
                      "sensitivity_only": [report(again_a), report(again_b, followup=True)]}, indent=2))
