"""The workflow file, run here from end to end."""
import copy
import json
import random
from pathlib import Path

import pytest

from panchnama import fssai
from panchnama.cases import CASES, base
from panchnama.formula import Formula
from panchnama.rules import BACK, LAB, LICENCE, NO_MISMATCH, OFFICER, PAPER, judge
from panchnama.simulate import model_steps, perfect_reader, run
from workflow.build_workflow import build, build_baseline

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = build()
CLEAN = next(c for c in CASES if c.id == "C01")


def answer(papers, reader=None):
    return run(WORKFLOW, reader or perfect_reader(papers))


def test_saved_files_are_up_to_date():
    for name, made in (("panchnama", WORKFLOW), ("baseline", build_baseline())):
        assert json.loads((ROOT / "workflow" / f"{name}.json").read_text(encoding="utf-8")) == made


def test_every_formula_can_be_parsed_and_ids_are_unique():
    rules = [r for b in WORKFLOW["blocks"] for r in b.get("rules", [])]
    for rule in rules:
        Formula(rule["calc"])
    assert len({r["id"] for r in rules}) == len(rules)


def test_every_path_points_to_something_that_is_read():
    import re
    known = {b["id"]: {x["key"] for x in b.get("fields", []) + b.get("tables", []) + b.get("rules", [])}
             for b in WORKFLOW["blocks"]}
    for block in WORKFLOW["blocks"]:
        for rule in block.get("rules", []):
            for name, key in re.findall(r"\b([ec]\d)\.([a-z_0-9]+)", rule["calc"]):
                assert key in known[name], f"{rule['id']}: {name}.{key}"


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_each_file_gets_the_answer_written_down(case):
    assert answer(case.papers)["c2"]["answer"] == case.outcome


def test_clean_files_need_four_readings_only():
    assert all(model_steps(answer(c.papers)) == 4 for c in CASES if c.clean)


def random_file(rng):
    papers = copy.deepcopy(base(rng.choice(["biscuits", "bar", "chips", "bites", "granola", "soup", "cookies", "chana"]),
                                rng.randrange(1, 200)))
    for n in rng.sample(fssai.NUTRIENTS, rng.randrange(0, 3)):
        papers[LAB][n] = round(papers[LAB][n] * rng.uniform(0.5, 2.2), 1)
    if rng.random() < 0.2:
        papers[BACK]["energy"] = round(papers[BACK]["energy"] * rng.uniform(0.7, 1.3))
    if rng.random() < 0.2:
        papers[BACK]["ingredients"].append(rng.choice(["Egg powder", "Honey", "Fish oil", "Coconut milk", "Eggplant", "Prawn powder"]))
    if rng.random() < 0.1:
        papers[LAB]["batch"] = "ZZ00000"
    if rng.random() < 0.1:
        papers[LAB]["analysed_on"] = "12/03/2027"
    if rng.random() < 0.15:
        papers[LICENCE]["valid_until"] = rng.choice(["11/08/2026", "12/08/2026", "13/08/2026"])
    if rng.random() < 0.1:
        papers[LICENCE]["holder_short"] = "Someone Else"
    return papers


def test_formulas_and_python_rules_agree_on_a_thousand_random_files():
    rng, seen = random.Random(2026), set()
    for number in range(1000):
        papers = random_file(rng)
        wanted, found = judge(papers)
        got = answer(papers)["c2"]
        assert got["answer"] == wanted, (number, found, got)
        seen.add(wanted)
    assert seen == {NO_MISMATCH, OFFICER, PAPER}


def misread(papers, blocks, **values):
    read = perfect_reader(papers)
    return lambda block, facts: {**read(block, facts), **(values if block["id"] in blocks else {})}


@pytest.mark.parametrize("nutrient", ["protein", "sugars", "fat", "saturated_fat", "sodium"])
def test_a_slip_in_one_reading_never_becomes_a_mismatch(nutrient):
    """A lost decimal point in the laboratory report must not accuse the maker."""
    value = CLEAN.papers[LAB][nutrient]
    wrong = value / 10 if nutrient == "protein" else value * 10
    got = answer(CLEAN.papers, misread(CLEAN.papers, ["e3"], **{nutrient: wrong}))["c2"]
    assert got["answer"] == OFFICER
    assert "mismatch" not in got.values()
    assert "read by eye" in got.values()


def test_a_misread_batch_is_looked_at_again():
    got = answer(CLEAN.papers, misread(CLEAN.papers, ["e3"], batch="TA26O37"))["c2"]
    assert got["batch"] == "read by eye" and got["answer"] == OFFICER


@pytest.mark.parametrize("block, key", [("e2", "protein"), ("e3", "sodium"), ("e3", "analysed_on"), ("e2", "licence_number"),
                                        ("e4", "valid_until"), ("e2", "ingredients")])
def test_a_value_that_was_not_read_is_never_passed(block, key):
    got = answer(CLEAN.papers, misread(CLEAN.papers, [block], **{key: None}))["c2"]
    assert got["answer"] == OFFICER


def test_nothing_read_at_all_is_not_a_pass():
    assert answer({}, lambda block, facts: {})["c2"]["answer"] == PAPER
