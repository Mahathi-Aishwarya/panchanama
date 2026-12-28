"""Score the runs of a lottery round.

    python score_lottery.py 2             read results/round2/*.json, write results/ROUND2.md
    python score_lottery.py all           score every round that was run and write the overview in README.md
    python score_lottery.py 2 --dry-run   use the answer key as a perfect reader: this tests the rules, not Patram

The rules for counting are those of score.py. Added here: how each layout and each kind of damage was read,
and what the second reading changed.
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict

import score
from panchnama.cases import CASES
from panchnama.formula import to_date, to_number
from panchnama.fssai import NUTRIENTS
from panchnama.lottery import HARD
from panchnama.record import points
from panchnama.rules import BACK, LAB, LICENCE
from panchnama.simulate import perfect_reader, run

TEXTS = {"e2": (BACK, ("batch", "licence_number")), "e3": (LAB, ("batch",)), "e4": (LICENCE, ("licence_number",))}
RAN_WITH = {"1": "panchnama_v1.json", "2": "panchnama_v1.json", "3": "panchnama.json"}  # the version that was frozen when the round was run
DATES = {"e2": (BACK, ("made_on", "best_before")), "e3": (LAB, ("analysed_on",)), "e4": (LICENCE, ("valid_until",))}


def same_date(got, printed) -> bool:
    try:
        return to_date(got) == to_date(printed)
    except (TypeError, ValueError):
        return False


def values(case, facts):
    """Every figure, number and date of the first reading: page, name, printed, read, right."""
    for block, paper in (("e2", BACK), ("e3", LAB)):
        for n in NUTRIENTS if paper in case.papers else ():
            got = (facts.get(block) or {}).get(n)
            yield paper, n, case.papers[paper][n], got, to_number(got) == case.papers[paper][n]
    for table, same in ((TEXTS, lambda a, b: re.sub(r"\W", "", str(a)).upper() == b), (DATES, same_date)):
        for block, (paper, names) in table.items():
            for n in names if paper in case.papers else ():
                got = (facts.get(block) or {}).get(n)
                yield paper, n, case.papers[paper][n], got, got is not None and same(got, case.papers[paper][n])


def share(pairs) -> str:
    return f"{sum(pairs)} of {len(pairs)}"


def reading_tables(cases, runs) -> tuple[list[str], list[str], str]:
    layout, damage, everything, slips = defaultdict(list), defaultdict(list), [], []
    for c in cases:
        for paper, name, printed, got, right in values(c, runs[c.id]) if c.id in runs else ():
            layout[paper, c.scan[paper]["layout"]].append(right)
            damage[c.scan[paper]["damage"]].append(right)
            everything.append(right)
            if not right:
                slips.append(f"{c.id}, {paper} ({c.scan[paper]['layout']}, {c.scan[paper]['damage']}), {name}: printed {printed}, read {got}")
    lines = ["| Damage | Values read right |", "|---|---|", *(f"| {k} | {share(v)} |" for k, v in sorted(damage.items())), "",
             "| Page and layout | Values read right |", "|---|---|", *(f"| {p}, {n} | {share(v)} |" for (p, n), v in sorted(layout.items()))]
    return lines, slips, share(everything)


def accusations(cases, runs) -> list[tuple[str, str]]:
    """Points stated as a mismatch that the answer key does not have."""
    return [(c.id, p["code"]) for c in cases if c.id in runs for p in points(runs[c.id], score.WORKFLOW)
            if p["state"] == "mismatch" and p["code"] not in c.codes]


def likely(k: int, n: int) -> str:
    """The 95 per cent Wilson range of a share, in per cent."""
    z, p = 1.96, k / n
    middle, half = p + z * z / (2 * n), z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    low, high = (100 * (middle + s * half) / (1 + z * z / n) for s in (-1, 1))
    return f"{low:.0f} to {high:.0f}"


def overview() -> str:
    """One row for each round and each way of asking."""
    lines = ["| Round | What answered | Right answer | 95% range | Faulty files stopped | Clean files flagged |", "|---|---|---|---|---|---|"]
    for name in ("1", *HARD):
        score.CASES = CASES if name == "1" else HARD[name]
        score.RAW = score.ROOT / "results" / ("raw" if name == "1" else f"round{name}")
        if not score.RAW.exists():
            continue
        score.use_workflow(RAN_WITH[name])
        runs, baseline, checklist, _ = score.load()
        version = "corrected" if RAN_WITH[name] == "panchnama.json" else "first"
        for who, got in ((f"**Panchnama, {version} version**", {k: score.answer(v) for k, v in runs.items()}),
                         ("Patram, one question with every check", checklist), ("Patram, one plain question", baseline)):
            if got:
                right, stopped, flagged = score.tally(got)
                lines.append(f"| {name} | {who} | {right} | {likely(*map(int, right.split(' of ')))}% | {stopped} | {flagged} |")
    return "\n".join(lines)


def main() -> None:
    if sys.argv[1] == "all":
        text = score.README.read_text(encoding="utf-8")
        text = re.sub(r"(<!-- rounds -->\n).*?(\n<!-- /rounds -->)", lambda m: m[1] + overview() + m[2], text, flags=re.S)
        score.README.write_text(text, encoding="utf-8", newline="\n")
        print(overview())
        return
    name = sys.argv[1]
    cases = score.CASES = HARD[name]
    score.use_workflow(RAN_WITH[name])
    if "--dry-run" in sys.argv:
        print(score.report({c.id: run(score.WORKFLOW, perfect_reader(c.papers)) for c in cases}, {}, {}, [])[0])
        return
    score.RAW = score.ROOT / "results" / f"round{name}"
    runs, baseline, checklist, notes = score.load()
    full, _ = score.report(runs, baseline, checklist, notes)
    lines, slips, total = reading_tables(cases, runs)
    once = accusations(cases, {k: score.one_reading(v) for k, v in runs.items()})
    twice = accusations(cases, runs)
    full = full.replace("# Results", f"# Results of round {name}", 1).split("\n## Figures that were misread")[0].split("\n## Notes")[0]
    second = (f"With one reading, {len(once)} points were stated as a mismatch that the pages do not have; with two readings, {len(twice)}.")
    full += "\n".join(["", "## How the pages were read", "", f"{total} figures, numbers and dates were read right in the first reading.", "", *lines,
                       "", "## What the second reading changed", "", second, "", "| Reading | False mismatches |", "|---|---|",
                       f"| One | {', '.join(f'{a} {b}' for a, b in once) or 'none'} |", f"| Two | {', '.join(f'{a} {b}' for a, b in twice) or 'none'} |"])
    if slips:
        full += "\n".join(["", "", "## Every value that was misread", "", *(f"- {s}" for s in slips)])
    if notes:
        full += "\n".join(["", "", "## Notes", "", *(f"- {n}" for n in notes)])
    (score.ROOT / "results" / f"ROUND{name}.md").write_text(full.rstrip() + "\n", encoding="utf-8", newline="\n")
    print(full)


if __name__ == "__main__":
    main()
