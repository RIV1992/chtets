#!/usr/bin/env python3
"""Share identical messages and assessments without collapsing experimental runs."""

import argparse
import json
from pathlib import Path
import sys


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def pack(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError("expected a nonempty array of cases")
    messages, ratings, runs, inputs = {}, {}, {}, {}
    message_ids, rating_ids = {}, {}
    for case in cases:
        cid = case["id"]
        if not isinstance(cid, str) or not cid or cid in inputs:
            raise ValueError(f"invalid or repeated case ID {cid!r}")
        if not isinstance(case["results"], dict) or not case["results"]:
            raise ValueError(f"{cid} must contain named results")
        inputs[cid] = {k: v for k, v in case.items() if k not in ("id", "results")}
        runs[cid] = {}
        for slot, result in case["results"].items():
            if not slot or not isinstance(result, dict) or not isinstance(result.get("text"), str):
                raise ValueError(f"expected a named result with text in {cid}")
            text = result["text"]
            mid = message_ids.setdefault(text, f"m{len(messages) + 1}")
            messages[mid] = text
            # Keep all fields, including reviewer IDs, handovers and provenance.
            rating = {**result, "text": mid}
            key = json.dumps(rating, sort_keys=True, allow_nan=False)
            rid = rating_ids.setdefault(key, f"r{len(ratings) + 1}")
            ratings[rid] = rating
            runs[cid][slot] = rid
    return {"cases": inputs, "messages": messages, "assessments": ratings, "runs": runs}


def expand(data):
    cases = []
    used_messages, used_ratings = set(), set()
    if set(data) != {"cases", "messages", "assessments", "runs"} or not all(
            isinstance(table, dict) for table in data.values()):
        raise ValueError("expected cases, messages, assessments and runs")
    if data["cases"].keys() != data["runs"].keys():
        raise ValueError("case and run IDs differ")
    for cid, source in data["cases"].items():
        if not isinstance(source, dict) or {"id", "results"} & source.keys():
            raise ValueError(f"invalid input for {cid}")
        results = {}
        slots = data["runs"][cid]
        if not isinstance(slots, dict):
            raise ValueError(f"invalid runs for {cid}")
        for slot, rid in slots.items():
            rating = data["assessments"][rid]
            mid = rating["text"]
            results[slot] = {**rating, "text": data["messages"][mid]}
            used_messages.add(mid)
            used_ratings.add(rid)
        cases.append({"id": cid, **source, "results": results})
    if used_messages != data["messages"].keys() or used_ratings != data["assessments"].keys():
        raise ValueError("unreferenced message or assessment")
    pack(cases)  # Apply the same case, slot and text checks in both directions.
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("pack", "expand", "check"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        output = pack(data) if args.operation == "pack" else expand(data)
        if args.operation != "check":
            text = json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False)
            sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(f"{args.path}: invalid result data ({exc})")


if __name__ == "__main__":
    main()
