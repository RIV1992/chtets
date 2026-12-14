"""Blind paired chat edits and decode optional local author feedback."""

import argparse
import hashlib
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
CHOICES = ("A", "B", "both", "neither", "skip")


def packets(tasks, seed):
    """Keep the key with the facilitator and send only the sheet to a reader."""
    rng = random.Random(seed)
    sheet, key = [], {}
    for task in tasks:
        if task["id"] in ("S9", "S10"):
            continue
        for n in "12":
            sides = ["b", "n"]
            rng.shuffle(sides)
            versions = {side: task["edits"][task["runs"][arm + n]]["text"]
                        for side, arm in zip("AB", sides)}
            row = dict(task=task["id"], brief=task["brief"], **versions)
            raw = json.dumps([row, n], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            code = hashlib.sha256(raw.encode()).hexdigest()[:16]
            if code in key:
                raise ValueError("duplicate comparison")
            sheet.append(dict(id=code, **row))
            key[code] = dict(task=task["id"], run=n, A=sides[0], B=sides[1])
    rng.shuffle(sheet)
    return dict(choices=CHOICES, items=sheet), key


def decode(key, answers):
    """Keep refusal, indecision, unreviewed and double approval distinct."""
    counts = dict.fromkeys(("b", "n", "both", "neither", "skip", "unanswered"), 0)
    decisions = {}
    for answer in answers:
        code = answer["id"]
        if code not in key or code in decisions:
            raise ValueError("wrong or repeated pair ID")
        choice = answer["choice"]
        if choice not in CHOICES:
            raise ValueError("unknown choice")
        ref = key[code]
        verdict = ref[choice] if choice in ("A", "B") else choice
        counts[verdict] += 1
        decisions[code] = dict(task=ref["task"], run=ref["run"], verdict=verdict)
    counts["unanswered"] = len(key) - len(decisions)
    return dict(counts=counts, decisions=decisions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("sheet", "decode"))
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--answers", type=Path)
    args = parser.parse_args()
    tasks = json.loads((HERE / "spoken.json").read_text(encoding="utf-8"))["tasks"]
    sheet, key = packets(tasks, args.seed)
    if args.command == "decode":
        if args.answers is None:
            parser.error("decode requires --answers")
        result = decode(key, json.loads(args.answers.read_text(encoding="utf-8")))
    else:
        result = sheet
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
