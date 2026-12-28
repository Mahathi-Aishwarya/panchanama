"""The harder files: the answer key must follow from what is printed, and the draw must repeat."""
import json
from pathlib import Path

import pytest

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
