"""Score exported Playground runs against the answer key.

    python score.py             read results/raw/*.json, write results/RESULTS.md and the table in README.md
    python score.py --dry-run   use the answer key as a perfect reader: this tests the rules, not Patram

Export the raw results of each run from the Playground into results/raw/. Runs of
workflow/panchnama.json and of workflow/baseline.json are told apart by their content.
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

from panchnama.cases import CASES
from panchnama.checks import run_check
from panchnama.formula import to_number
from panchnama.fssai import NUTRIENTS
from panchnama.record import points
from panchnama.rules import BACK, LAB, LICENCE, NO_MISMATCH, OFFICER, PAPER
from panchnama.simulate import perfect_reader, run

ROOT = Path(__file__).resolve().parent
RAW, REPORT, README = ROOT / "results" / "raw", ROOT / "results" / "RESULTS.md", ROOT / "README.md"
WORKFLOW, CHECKS = {}, {}
NO_ANSWER = "NO CLEAR ANSWER"


def use_workflow(name: str) -> None:
    """Runs are scored with the version of the workflow that made them."""
    global WORKFLOW, CHECKS
    WORKFLOW = json.loads((ROOT / "workflow" / name).read_text(encoding="utf-8"))
    CHECKS = {b["id"]: b for b in WORKFLOW["blocks"] if b["type"] == "check"}


use_workflow("panchnama_v1.json")


def which_case(record: dict):
    """By file name; if the export does not carry one, by the licence number that was read."""
    name = re.search(r"\b([A-Z]\d\d)\b", json.dumps([record.get("file"), record.get("run")]))
    if name:
        return next((c for c in CASES if c.id == name[1]), None)
    facts = record.get("facts") or {}
    read = {re.sub(r"\D", "", str((facts.get(b) or {}).get("licence_number"))) for b in ("e2", "e4")} - {""}
    return next((c for c in CASES if {c.papers[p]["licence_number"] for p in (BACK, LICENCE)} & read), None)


def is_checklist(record: dict) -> bool:
    return any("checklist" in (e.get("title") or "").lower() for e in (record.get("log") or {}).get("entries", []))


def baseline_answer(record: dict) -> str | None:
    entries = (record.get("log") or {}).get("entries", [])
    said = next((e.get("answer") or "" for e in entries if e.get("type") == "ask"), None)
    if said is None:
        return None
    found = {said.upper().find(a): a for a in (NO_MISMATCH, OFFICER, PAPER) if a in said.upper()}
    return found[min(found)] if found else NO_ANSWER


def load() -> tuple[dict, dict, dict, list[str]]:
    """The first run of each file counts. Later runs of the same file are named, not used."""
    main, baseline, checklist, notes = {}, {}, {}, []
    for path in sorted(RAW.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for record in data if isinstance(data, list) else [data]:
            case, said = which_case(record), baseline_answer(record)
            if case is None:
                notes.append(f"{path.name}: a run that belongs to no file of the test set was left out")
                continue
            if record.get("error"):
                notes.append(f"{path.name}: {case.id} ended without an answer ({record['error']}) and is not counted")
                continue
            table, value = (main, record.get("facts") or {}) if said is None else (
                checklist if is_checklist(record) else baseline, said)
            if case.id in table:
                notes.append(f"{path.name}: {case.id} was run again; the first run counts")
            else:
                table[case.id] = value
    return main, baseline, checklist, notes


def answer(facts: dict) -> str:
    return (facts.get("c2") or {}).get("answer") or NO_ANSWER


def one_reading(facts: dict) -> dict:
    """The same rules on the same first reading, without the second look."""
    facts = {k: copy.deepcopy(v) for k, v in facts.items() if k in ("e1", "e2", "e3", "e4")}
    if len(facts) == 4:
        facts["c1"] = dict(run_check(CHECKS["c1"], facts), look_again="no")
        # The name rule has no single-reading form of its own, so the first reading stands in for the second.
        copies = dict(facts, e5=facts["e2"], e7=facts["e4"])
        facts["c2"] = run_check(CHECKS["c2"], copies)
    return facts


def wrongly_stated(runs: dict[str, dict]) -> int:
    """Points stated as a mismatch that the answer key does not have. This is what would accuse a maker wrongly."""
    return sum(p["state"] == "mismatch" and p["code"] not in c.codes
               for c in CASES if c.id in runs for p in points(runs[c.id], WORKFLOW))


def tally(answers: dict[str, str]) -> list[str]:
    ran = [c for c in CASES if c.id in answers]
    clean, faulty = [c for c in ran if c.clean], [c for c in ran if not c.clean]
    right = sum(answers[c.id] == c.outcome for c in ran)
    stopped = sum(answers[c.id] in (OFFICER, PAPER) for c in faulty)
    flagged = sum(answers[c.id] != NO_MISMATCH for c in clean)
    return [f"{right} of {len(ran)}", f"{stopped} of {len(faulty)}", f"{flagged} of {len(clean)}"]


def right_reason(main: dict) -> tuple[int, int]:
    faulty = [c for c in CASES if not c.clean and c.id in main]
    named = sum(set(c.codes) <= {p["code"] for p in points(main[c.id], WORKFLOW) if p["state"] != "read by eye"} for c in faulty)
    return named, len(faulty)


def reading(main: dict) -> tuple[int, int, list[str]]:
    """How many printed figures the first reading copied exactly. Unreadable and missing pages are left out."""
    good = total = 0
    slips = []
    for case in CASES:
        for block, paper in (("e2", BACK), ("e3", LAB)):
            page = case.papers.get(paper)
            if case.id not in main or not page or not page.get("readable", True):
                continue
            for n in NUTRIENTS:
                got = to_number((main[case.id].get(block) or {}).get(n))
                total += 1
                if got == page[n]:
                    good += 1
                else:
                    slips.append(f"{case.id}, {paper}, {n}: printed {page[n]}, read {got}")
    return good, total, slips


def report(main: dict, baseline: dict, checklist: dict, notes: list[str]) -> tuple[str, str]:
    answers, single = {k: answer(v) for k, v in main.items()}, {k: one_reading(v) for k, v in main.items()}
    rows = [("Panchnama", answers, wrongly_stated(main)),
            ("The same without the second reading", {k: answer(v) for k, v in single.items()}, wrongly_stated(single)),
            ("Patram, one question with every check spelled out", checklist, "not stated"),
            ("Patram, one plain question", baseline, "not stated")]
    table = ["| | Right answer | Faulty files stopped | Clean files flagged | Points wrongly stated as a mismatch |",
             "|---|---|---|---|---|"]
    table += [f"| {name} | " + " | ".join(tally(a)) + f" | {wrong} |" for name, a, wrong in rows if a]
    named, faulty = right_reason(main)
    good, total, slips = reading(main)
    again = sum("e5" in f for f in main.values())
    facts = [f"The right reason was named in {named} of {faulty} faulty files.",
             f"{good} of {total} printed figures were copied exactly in the first reading.",
             f"The second reading was used in {again} of {len(main)} files."]
    detail = ["| File | What is in it | Expected | Panchnama | Checklist question | Plain question |", "|---|---|---|---|---|---|"]
    for c in CASES:
        got = answers.get(c.id, "not run")
        detail.append(f"| {c.id} | {c.title} | {c.outcome} | {got}{'' if got in (c.outcome, 'not run') else ' (wrong)'} | "
                      f"{checklist.get(c.id, 'not run')} | {baseline.get(c.id, 'not run')} |")
    full = ["# Results", "", *table, "", *facts, "", "## Every file", "", *detail]
    if slips:
        full += ["", "## Figures that were misread", "", *(f"- {s}" for s in slips)]
    if notes:
        full += ["", "## Notes", "", *(f"- {n}" for n in notes)]
    return "\n".join(full) + "\n", "\n".join([*table, "", " ".join(facts), "", "Every file: [results/RESULTS.md](results/RESULTS.md)."])


def main() -> None:
    if "--dry-run" in sys.argv:
        simulated = {c.id: run(WORKFLOW, perfect_reader(c.papers)) for c in CASES}
        print("Dry run with a perfect reader. This tests the rules and says nothing about Patram.\n")
        print(report(simulated, {}, {}, [])[0])
        return
    runs, baseline, checklist, notes = load()
    if not runs and not baseline and not checklist:
        sys.exit("results/raw/ holds no exported runs yet. Try: python score.py --dry-run")
    full, short = report(runs, baseline, checklist, notes)
    REPORT.write_text(full, encoding="utf-8", newline="\n")
    text = README.read_text(encoding="utf-8")
    text = re.sub(r"(<!-- results -->\n).*?(\n<!-- /results -->)", lambda m: m[1] + short + m[2], text, flags=re.S)
    README.write_text(text, encoding="utf-8", newline="\n")
    print(full)


if __name__ == "__main__":
    main()
