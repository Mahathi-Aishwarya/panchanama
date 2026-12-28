"""The harder files: the answer key must follow from what is printed, and the draw must repeat."""
import json
from pathlib import Path

import pytest

from panchnama.checks import run_check
from panchnama.lottery import CLEAN, FAULTS, HARD, ROUNDS, draw_lots
from panchnama.rules import judge
from panchnama.simulate import perfect_reader, run

WORKFLOW = json.loads((Path(__file__).parent.parent / "workflow" / "panchnama.json").read_text(encoding="utf-8"))
FILES = [pytest.param(c, id=c.id) for cases in HARD.values() for c in cases]


@pytest.mark.parametrize("case", FILES)
def test_the_key_follows_from_the_pages(case):
    answer, found = judge(case.papers)
    assert answer == case.outcome
    assert {f.code for f in found} == set(case.codes)


@pytest.mark.parametrize("case", FILES)
def test_the_workflow_gives_the_key_when_every_page_is_read_perfectly(case):
    assert run(WORKFLOW, perfect_reader(case.papers))["c2"]["answer"] == case.outcome


@pytest.mark.parametrize("name", ROUNDS)
def test_the_same_seed_draws_the_same_files(name):
    assert draw_lots(*ROUNDS[name]) == HARD[name]


@pytest.mark.parametrize("name", ROUNDS)
def test_every_fault_and_every_decoy_is_in_the_round(name):
    codes = {code for c in HARD[name] for code in c.codes}
    assert codes == {"N1", "N2", "C1", "I1", "I2", "A1", "S1", "S2", "L1", "L2", "L3", "E1", "X1", "P1"}
    assert sum(c.clean for c in HARD[name]) >= len(CLEAN) and sum(not c.clean for c in HARD[name]) >= len(FAULTS)


def recorded(name):
    path = Path(__file__).parent.parent / "results" / f"round{name}" / "panchnama.json"
    return {r["file"][:3]: r["facts"] for r in json.loads(path.read_text(encoding="utf-8"))}


def test_what_patram_read_in_round_2_leads_to_the_right_answer_now():
    """Nine files failed because the page was titled TEST REPORT. The recorded readings are put through the corrected
    rules. Those files were never read a second time, so the first reading stands in for the second."""
    runs, keys = recorded("2"), {c.id: c for c in HARD["2"]}
    failed = [i for i, f in runs.items() if f["c2"]["answer"] != keys[i].outcome]
    assert len(failed) == 9
    checks = {b["id"]: b for b in WORKFLOW["blocks"] if b["type"] == "check"}
    for i in failed:
        facts = {k: runs[i][k] for k in ("e1", "e2", "e3", "e4")}
        facts |= {"e5": facts["e2"], "e6": facts["e3"], "e7": facts["e4"]}
        facts["c1"] = run_check(checks["c1"], facts)
        assert run_check(checks["c2"], facts)["answer"] == keys[i].outcome, i
