"""Check which text the historical comparison covers. Never regrade the prose."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
CORE = HERE.parents[1] / "skills/chtets/SKILL.md"
CANDIDATE = "9c41b11141b510eb6199df39846ca0bd59ebc42adc6bb178040a42ccf2b844f4"

# Freeze the protocol, inputs, criteria, answers, panel order, votes and controls.
# The same totals can survive edits to any of these. Keep new trials separate.
RECORD = {
    "README.md": "168058e69332676020a9dcfa4fdb82cc8b60ffcf32314355bbf01227c1cd5689",
    "study.results.json": "cee772f8357efa890556fef74f7729e6a99952f5dde882da55f6bdaf61ea721e",
    "controls.json": "cc28a38c8ffad03af737d24bf696859e1af9ae722d8f8754af910f73aaa37e02",
    "score.py": "219badf027b189a15e161478de47c0d375c261a74bad80b6dcd4aef5a388f063",
    "../../scripts/results.py": "aab9e6de292602cb0dc5546a6ada7d5e763b17192ce948793d26a45c7abdf799",
}


def digest(path):
    try:
        # Match the builder's newline normalization on Windows checkouts.
        data = path.read_text(encoding="utf-8").encode("utf-8")
    except (OSError, UnicodeError):
        return None
    return hashlib.sha256(data).hexdigest()


def check(core=CORE, study=HERE):
    changed = [name for name, expected in RECORD.items() if digest(study / name) != expected]
    actual = digest(core)
    report = {
        "record": "failed" if changed else "passed",
        "changed_or_missing": changed,
        "tested_core_sha256": CANDIDATE,
        "observed_core_sha256": actual,
        "current_core_gain": "not_checked",
        "installed_behavior": "not_checked",
        "decision": "hold",
    }
    if not changed:
        totals = runpy.run_path(str(study / "score.py"))["totals"]()
        report["historical_totals"] = totals
        if actual == CANDIDATE and totals["first"]["main"] == 12:
            # Main had zero errors in the predeclared 12. Fewer was impossible.
            # The six later probes cannot rescue the original criterion.
            report["current_core_gain"] = "failed"
            report["reason"] = "Main passed all 12 original cases. No reduction in errors."
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, default=CORE, help="SKILL.md to compare")
    result = check(parser.parse_args().core)
    print(json.dumps(result, indent=2))
    # A successful identity check says nothing about readiness for release.
    if result["record"] == "failed":
        raise SystemExit(1)
    if result["current_core_gain"] == "not_checked":
        raise SystemExit(2)
